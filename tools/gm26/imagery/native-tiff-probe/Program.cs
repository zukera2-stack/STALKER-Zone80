using System.Security.Cryptography;
using GameRealisticMap;
using GameRealisticMap.Configuration;
using GameRealisticMap.Osm;
using GameRealisticMap.Satellite;
using Pmad.HugeImages;
using Pmad.HugeImages.Storage;
using SixLabors.ImageSharp;
using SixLabors.ImageSharp.PixelFormats;

static class Probe
{
    const int N=64, Tile=32, Step=20, Source=480, Offset=330;
    const double West=294373.084, South=5698122.108;
    const string Hash="7992049DCC8EE919F1E01BCB15595679AB0C9AC31DF10068183B7D43938AE7A4";
    static void Check(bool yes,string msg){if(!yes)throw new InvalidOperationException(msg);}
    static Rgba32 Sample(Image<Rgba32> img,int x,int y)
    {
        Check(x>=0&&y>=0&&x<N&&y<N,"outside diagnostic crop");
        int left=80+5*x, top=Source-85-5*y;
        Check(left>=0&&top>=0&&left+5<=Source&&top+5<=Source,"outside source support");
        int r=0,g=0,b=0;
        for(int dy=0;dy<5;dy++)for(int dx=0;dx<5;dx++)
        {var v=img[left+dx,top+dy];Check(v.A==255,"source alpha gap");r+=v.R;g+=v.G;b+=v.B;}
        return new((byte)((r+12)/25),(byte)((g+12)/25),(byte)((b+12)/25),255);
    }
    static async Task<Rgba32[]> Run(Image<Rgba32> src,int x0,int y0,int size)
    {
        using var storage=new MemoryHugeImageStorage();
        var catalog=new DenyCatalog();
        var area=new TerrainAreaUTM(new CoordinateSharp.UniversalTransverseMercator("U",36,West+Offset+x0*Step,South+Offset+y0*Step),Step,size);
        var context=new BuildContext(catalog,null!,area,new NoneOsmDataSource(),new MapProcessingOptions(),storage);
        using var huge=new HugeImage<Rgba32>(storage,"diagnostic-local-tiff",new Size(size,size));
        foreach(var part in huge.Parts)
        {
            using var token=await part.AcquireAsync();
            var img=token.GetImageReadWrite();
            for(int r=0;r<part.RealRectangle.Height;r++)
                for(int c=0;c<part.RealRectangle.Width;c++)
                    img[c,r]=Sample(src,x0+part.RealRectangle.X+c,y0+size-1-part.RealRectangle.Y-r);
        }
        var injected=new RawSatelliteImageData(huge);
        context.SetData(injected);
        var got=await context.GetDataAsync<RawSatelliteImageData>();
        Check(ReferenceEquals(got,injected)&&ReferenceEquals(context.GetData<RawSatelliteImageData>(),injected),"native context mismatch");
        Check(catalog.Calls==0,"unexpected builder lookup");
        var arr=new Rgba32[size*size];
        foreach(var part in got.Image.Parts)
        {
            using var token=await part.AcquireAsync();
            var img=token.GetImageReadWrite();
            for(int r=0;r<part.RealRectangle.Height;r++)
                for(int c=0;c<part.RealRectangle.Width;c++)
                {int col=part.RealRectangle.X+c,row=part.RealRectangle.Y+r;arr[row*size+col]=img[c,r];}
        }
        var p=area.TerrainPointToLatLng(new GameRealisticMap.Geometries.TerrainPoint(0,0));
        Console.WriteLine(FormattableString.Invariant($"ORIGIN tile={x0},{y0} lat={p.Y:R} lon={p.X:R}"));
        return arr;
    }
    static async Task Main(string[] args)
    {
        Check(args.Length==2,"usage: input TIFF, new RGBA evidence file");
        Check(!File.Exists(args[1]),"output already exists");
        var info=new FileInfo(args[0]);Check(info.Length==925922&&(info.Attributes&FileAttributes.ReparsePoint)==0,"input identity");
        var raw=File.ReadAllBytes(args[0]);Check(Convert.ToHexString(SHA256.HashData(raw))==Hash,"input hash mismatch");
        using var src=Image.Load<Rgba32>(raw);
        Check(src.Width==Source&&src.Height==Source,"source size");
        int opaque=0;for(int y=0;y<Source;y++)for(int x=0;x<Source;x++){Check(src[x,y].A==255,"alpha");opaque++;}
        var whole=await Run(src,0,0,N);
        int matched=0;
        for(int sy=0;sy<2;sy++)for(int sx=0;sx<2;sx++)
        {
            var tile=await Run(src,sx*Tile,sy*Tile,Tile);
            for(int row=0;row<Tile;row++)for(int col=0;col<Tile;col++)
            { int gr=(1-sy)*Tile+row,gc=sx*Tile+col;Check(tile[row*Tile+col].Equals(whole[gr*N+gc]),"tile seam mismatch");matched++; }
        }
        Check(matched==N*N,"coverage mismatch");
        using(var file=new FileStream(args[1],FileMode.CreateNew,FileAccess.Write))
            foreach(var v in whole){file.WriteByte(v.R);file.WriteByte(v.G);file.WriteByte(v.B);file.WriteByte(v.A);}
        Check(Convert.ToHexString(SHA256.HashData(File.ReadAllBytes(args[0])))==Hash,"source changed");
        Console.WriteLine($"PASS local diagnostic TIFF native injection; input_opaque={opaque}; output_nodes={matched}; output_step={Step}m; contexts=5; catalog_calls=0");
    }
    sealed class DenyCatalog:IBuidersCatalog
    {
        public int Calls;
        public void Register<T>(IDataBuilder<T> builder) where T:class => throw new NotSupportedException();
        public IDataBuilder<T> Get<T>() where T:class {Calls++;throw new NotSupportedException("no builders allowed");}
        public IEnumerable<TResult> VisitAll<TResult>(IDataBuilderVisitor<TResult> visitor)=>throw new NotSupportedException();
        public IEnumerable<T> GetOfType<T>(IContext ctx,Func<Type,bool>? filter=null) where T:class=>throw new NotSupportedException();
        public IEnumerable<object> GetAll(IContext ctx)=>throw new NotSupportedException();
    }
}