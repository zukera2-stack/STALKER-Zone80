using System.Security.Cryptography;
using System.Text.Json;
using CoordinateSharp;
using GameRealisticMap;
using GameRealisticMap.Configuration;
using GameRealisticMap.ElevationModel;
using GameRealisticMap.Geometries;
using GameRealisticMap.Osm;
using Pmad.HugeImages.Storage;
using Pmad.ProgressTracking;
using Zone80.GmBridge;
static string Hash(byte[] b)=>Convert.ToHexString(SHA256.HashData(b)).ToLowerInvariant();
static void Need(bool b,string msg){if(!b)throw new InvalidDataException(msg);}
const double W=702737.1794401305,S=5698543.728932744;
const string AscHash="86f00551cd1f5031cf607ffe6c956260e1c223b713c8088290be11b8549d3b07",PrjHash="01029ffcf46478751712b19489c4bcc2146fc51449c2ededc9199e638c329cda";
Need(args.Length==2,"input folder and fresh output folder");
var input=Path.GetFullPath(args[0]);var output=Path.GetFullPath(args[1]);
Need(Path.GetFileName(input)=="Height_4c13134616284ca18e0ee25d07aae0c1"&&!Directory.Exists(output),"fixed production input/output");
var asc=File.ReadAllBytes(Path.Combine(input,"height_grm.asc"));var prj=File.ReadAllBytes(Path.Combine(input,"height_grm.prj"));
Need(Hash(asc)==AscHash&&Hash(prj)==PrjHash,"source identity");
Need(Hash(File.ReadAllBytes(typeof(ElevationData).Assembly.Location))=="f67cfc494ceb636294e93246471518ab2cdceb8effd46322c0065c574d70bd4e","native DLL identity");
var nc=new NodeContract(512,20,702737.179m,5698543.729m,"EPSG:32635","EGM2008","m",AscHash,PrjHash,"S04_03 owner-approved production height");
var parsed=NodeInput.Parse(asc,prj,nc);var grid=parsed.CopyGrid();
var area=new TerrainAreaUTM(new UniversalTransverseMercator("U",35,W,S),20,512);
var catalog=new ContoursOnly();
var ctx=new BuildContext(catalog,new NoProgress(),area,new NoneOsmDataSource(),new MapProcessingOptions(),new MemoryHugeImageStorage());
try{
 var data=new ElevationData(grid);ctx.SetData(data);
 var got=await ctx.GetDataAsync<ElevationData>();Need(ReferenceEquals(got,data)&&ReferenceEquals(ctx.GetData<ElevationData>(),data),"native cache identity");
 using var mem=new MemoryStream();using(var writer=new BinaryWriter(mem,System.Text.Encoding.UTF8,true)){for(int y=0;y<512;y++)for(int x=0;x<512;x++){float v=got.Elevation[x,y];Need(float.IsFinite(v)&&v==got.Elevation.ElevationAt(new TerrainPoint(x*20,y*20)),"node readback");writer.Write(v);}}
 var vals=mem.ToArray();Need(Hash(vals)==parsed.Fingerprint,"native grid fingerprint");
 var native=await ctx.GetDataAsync<ElevationContourData>();
 Need(native.Contours.Count>0&&native.Contours.Count<100000,"contour count");
 var features=native.Contours.Select(p=>new{type="Feature",properties=new{type="contour",interval_m=5,sector="S04_03"},geometry=new{type="LineString",coordinates=p.Points.Select(pt=>{Need(float.IsFinite(pt.X)&&float.IsFinite(pt.Y)&&pt.X>=0&&pt.Y>=0&&pt.X<=10240&&pt.Y<=10240,"contour bounds");var g=area.TerrainPointToLatLng(pt);return new[]{g.X,g.Y};}).ToArray()}}).ToArray();
 Need(features.All(f=>f.geometry.coordinates.Length>=2),"degenerate contour");
 Need(catalog.Calls==1&&NodeInput.GridHash(grid)==parsed.Fingerprint,"builder count / mutation");
 Need(Hash(File.ReadAllBytes(Path.Combine(input,"height_grm.asc")))==AscHash&&Hash(File.ReadAllBytes(Path.Combine(input,"height_grm.prj")))==PrjHash,"source changed");
 Directory.CreateDirectory(output);
 File.WriteAllBytes(Path.Combine(output,"height_grm_native.f32"),vals);
 File.WriteAllText(Path.Combine(output,"contours.geojson"),JsonSerializer.Serialize(new{type="FeatureCollection",features}));
 var result=new{status="PASS_NATIVE_HEIGHT_AND_CONTOUR",sector="S04_03",nodes=512*512,grid_sha256=parsed.Fingerprint,origin=new[]{W,S},cell_m=20,contour_lines=features.Length,contour_vertices=features.Sum(f=>f.geometry.coordinates.Length),contour_sha256=Hash(File.ReadAllBytes(Path.Combine(output,"contours.geojson"))),catalog_calls=catalog.Calls,raw_builder_calls=0};
 File.WriteAllText(Path.Combine(output,"result.json"),JsonSerializer.Serialize(result));Console.WriteLine(JsonSerializer.Serialize(result));
}finally{ctx.DisposeHugeImages();}
sealed class ContoursOnly:IBuidersCatalog{
 public int Calls;
 public IDataBuilder<T> Get<T>() where T:class{
  if(typeof(T)!=typeof(ElevationContourData))throw new InvalidOperationException("unapproved native builder");
  Calls++;
  var t=typeof(ElevationData).Assembly.GetType("GameRealisticMap.ElevationModel.ElevationContourBuilder",true)!;
  return (IDataBuilder<T>)Activator.CreateInstance(t,true)!;
 }
 public void Register<T>(IDataBuilder<T> builder) where T:class=>throw new NotSupportedException();
 public IEnumerable<TResult> VisitAll<TResult>(IDataBuilderVisitor<TResult> visitor)=>throw new NotSupportedException();
 public IEnumerable<T> GetOfType<T>(IContext ctx,Func<Type,bool>? filter=null) where T:class=>throw new NotSupportedException();
 public IEnumerable<object> GetAll(IContext ctx)=>throw new NotSupportedException();
}