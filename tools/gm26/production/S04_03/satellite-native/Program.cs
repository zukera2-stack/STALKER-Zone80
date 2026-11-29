using System.Security.Cryptography;
using GameRealisticMap;
using GameRealisticMap.Configuration;
using GameRealisticMap.Osm;
using GameRealisticMap.Satellite;
using Pmad.HugeImages;
using Pmad.HugeImages.Storage;
using SixLabors.ImageSharp;
using SixLabors.ImageSharp.PixelFormats;
using Pmad.ProgressTracking;

static class ProductionSatellite
{
 const int N=1024, H=1028;
 const string Sha="CC197E6ADF5D659335E7CF365C9849FBCF617B39BBAB440E3663AF1D58948A64";
 static void Need(bool b,string msg){if(!b)throw new InvalidDataException(msg);}
 static Rgba32 Sample(Image<Rgba32> img,int x,int row)
 {
  // Core NW cell center is +5m east/-5m north of outer corner.
  // GRM node x*10,(1023-row)*10 is 5m west and 5m south of that center.
  int a=x+1,b=row+2;
  var p=img[a,b];var q=img[a+1,b];var r=img[a,b+1];var s=img[a+1,b+1];
  Need(p.A==255&&q.A==255&&r.A==255&&s.A==255,"alpha");
  return new((byte)((p.R+q.R+r.R+s.R+2)/4),(byte)((p.G+q.G+r.G+s.G+2)/4),(byte)((p.B+q.B+r.B+s.B+2)/4),255);
 }
 static async Task Main(string[] args)
 {
  Need(args.Length==2&&!Directory.Exists(args[1]),"fresh output");
  var bytes=File.ReadAllBytes(args[0]);Need(bytes.Length==4235842&&Convert.ToHexString(SHA256.HashData(bytes))==Sha,"halo identity");
  using var src=Image.Load<Rgba32>(bytes);Need(src.Width==H&&src.Height==H,"halo dimensions");
  using var storage=new MemoryHugeImageStorage();
  var area=new TerrainAreaUTM(new CoordinateSharp.UniversalTransverseMercator("U",35,702737.1794401305,5698543.728932744),20,512);
  var catalog=new DenyCatalog();
  var options=new MapProcessingOptions(10);
  var ctx=new BuildContext(catalog,new NoProgress(),area,new NoneOsmDataSource(),options,storage);
  using var huge=new HugeImage<Rgba32>(storage,"S04_03-2021-10m",new Size(N,N));
  foreach(var part in huge.Parts)
  {
   using var token=await part.AcquireAsync();var img=token.GetImageReadWrite();
   for(int y=0;y<part.RealRectangle.Height;y++)for(int x=0;x<part.RealRectangle.Width;x++)
    img[x,y]=Sample(src,part.RealRectangle.X+x,part.RealRectangle.Y+y);
  }
  var data=new RawSatelliteImageData(huge);ctx.SetData(data);
  var got=await ctx.GetDataAsync<RawSatelliteImageData>();Need(ReferenceEquals(data,got)&&ReferenceEquals(ctx.GetData<RawSatelliteImageData>(),data),"native cache");
  var rgba=new byte[N*N*4];int count=0;
  foreach(var part in got.Image.Parts)
  {
   using var token=await part.AcquireAsync();var img=token.GetImageReadWrite();
   for(int y=0;y<part.RealRectangle.Height;y++)for(int x=0;x<part.RealRectangle.Width;x++)
   {int i=4*((part.RealRectangle.Y+y)*N+part.RealRectangle.X+x);var p=img[x,y];rgba[i]=p.R;rgba[i+1]=p.G;rgba[i+2]=p.B;rgba[i+3]=p.A;count++;}
  }
  Need(count==N*N&&catalog.Calls==0,"coverage/fallback");
  Directory.CreateDirectory(args[1]);
  File.WriteAllBytes(Path.Combine(args[1],"satellite_grm.rgba"),rgba);
  using var png=Image.LoadPixelData<Rgba32>(rgba,N,N);png.SaveAsPng(Path.Combine(args[1],"satellite_grm.png"));
  Need(Convert.ToHexString(SHA256.HashData(File.ReadAllBytes(args[0])))==Sha,"source changed");
  Console.WriteLine($"PASS native RawSatelliteImageData; nodes={count}; resolution=10; catalog_calls={catalog.Calls}; sha256={Convert.ToHexString(SHA256.HashData(rgba))}");
 }
 sealed class DenyCatalog:IBuidersCatalog
 {
  public int Calls;
  public void Register<T>(IDataBuilder<T> builder) where T:class=>throw new NotSupportedException();
  public IDataBuilder<T> Get<T>() where T:class{Calls++;throw new NotSupportedException("no unreviewed builders");}
  public IEnumerable<TResult> VisitAll<TResult>(IDataBuilderVisitor<TResult> visitor)=>throw new NotSupportedException();
  public IEnumerable<T> GetOfType<T>(IContext ctx,Func<Type,bool>? filter=null) where T:class=>throw new NotSupportedException();
  public IEnumerable<object> GetAll(IContext ctx)=>throw new NotSupportedException();
 }
}