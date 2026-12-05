using System.Security.Cryptography;
using System.Text.Json;
using System.Diagnostics.CodeAnalysis;
using System.Collections.Concurrent;
using System.Xml.Linq;
using System.Globalization;
using GameRealisticMap;
using GameRealisticMap.Configuration;
using GameRealisticMap.ElevationModel;
using GameRealisticMap.Geometries;
using GameRealisticMap.Osm;
using GameRealisticMap.Satellite;
using GameRealisticMap.Arma3;
using GameRealisticMap.Arma3.Assets;
using GameRealisticMap.Arma3.TerrainBuilder;
using CoordinateSharp;
using OsmSharp;
using OsmSharp.Tags;
using Pmad.ProgressTracking;
using Pmad.HugeImages;
using Pmad.HugeImages.Storage;
using SixLabors.ImageSharp;
using SixLabors.ImageSharp.PixelFormats;
static void Check(bool ok,string message) { if(!ok) throw new InvalidDataException(message); }
static string Hash(byte[] b)=>Convert.ToHexString(SHA256.HashData(b)).ToLowerInvariant();
static IEnumerable<string> Paths(JsonElement e) {
 if(e.ValueKind==JsonValueKind.String && e.GetString()!.EndsWith(".p3d",StringComparison.OrdinalIgnoreCase)) yield return e.GetString()!;
 else if(e.ValueKind==JsonValueKind.Array) { foreach(var a in e.EnumerateArray()) foreach(var p in Paths(a)) yield return p; }
 else if(e.ValueKind==JsonValueKind.Object) { foreach(var a in e.EnumerateObject()) foreach(var p in Paths(a.Value)) yield return p; }
}
try {
 bool reviewV04=args.Length==7&&args[0]=="--prepare-v04-inputs";
 bool renderV04=args.Length==7&&args[0]=="--render-v04-natural";
 if(reviewV04||renderV04)args=args.Skip(1).ToArray();
 Check(args.Length==6,"config/modelinfo/PBF/height/satellite/output or --prepare-v04-inputs");
 var config=File.ReadAllBytes(args[0]); var cache=File.ReadAllBytes(args[1]);
 Check(Hash(config)==((reviewV04||renderV04)?"227bc137747c6bd233e2e70b37d11f2c01e4a9ba93364bce7978fee3b5b0a179":"418a6b1db5493c8b9f89f288024a769522f568483a5e614383d934506e7a941e"),"config hash");
 Check(Hash(cache)=="1177ec6d4618f198bd40f79880d3434ecbd7e0b8414881e23159c3e2a4cd9e94","cache hash");
 using var json=JsonDocument.Parse(cache); using var cfg=JsonDocument.Parse(config);
 var names=new HashSet<string>(StringComparer.OrdinalIgnoreCase);var paths=new HashSet<string>(StringComparer.OrdinalIgnoreCase);
 foreach(var e in json.RootElement.EnumerateArray()) {
  Check(e.EnumerateObject().Select(p=>p.Name).OrderBy(s=>s,StringComparer.Ordinal).SequenceEqual(new[]{"BoundingCenter","Name","Path"}),"record shape");
  var name=e.GetProperty("Name").GetString();var path=e.GetProperty("Path").GetString();
  Check(!string.IsNullOrWhiteSpace(name)&&names.Add(name),"duplicate/blank name");
  Check(!string.IsNullOrWhiteSpace(path)&&paths.Add(path)&&path.EndsWith(".p3d",StringComparison.OrdinalIgnoreCase)&&!path.Contains('/')&&!path.Contains(':')&&path.Split('\\').All(s=>s.Length>0&&s!=".."&&s!="."),"invalid/duplicate path");
  var v=e.GetProperty("BoundingCenter");Check(v.GetArrayLength()==3&&v.EnumerateArray().All(n=>n.TryGetSingle(out float f)&&float.IsFinite(f)),"invalid vector");
 }
 var modelRecords=JsonSerializer.Deserialize<List<ModelInfo>>(cache)??throw new InvalidDataException("null cache");
 Check(modelRecords.Count==491&&paths.Count==491&&names.Count==491,"cache count");
 var requested=Paths(cfg.RootElement).ToHashSet(StringComparer.OrdinalIgnoreCase);
 Check(requested.Count==163&&requested.All(p=>p.StartsWith("a3\\",StringComparison.OrdinalIgnoreCase)),"config path scope");
 var selected=modelRecords.Where(m=>requested.Contains(m.Path)).ToArray();Check(selected.Length==163,"coverage");
 var resolver=new ReviewModels(selected);
 var assets=JsonSerializer.Deserialize<Arma3Assets>(config,Arma3Assets.CreateJsonSerializerOptions(resolver,false))??throw new InvalidDataException("null assets");
 Check(resolver.Seen.SetEquals(requested),"native parser lookup coverage");
 Check(assets.Materials.Definitions.Count==11&&assets.Roads.Count==9,"config parse shape");


 Check(Hash(File.ReadAllBytes(typeof(Arma3Assets).Assembly.Location))=="2d1ba0763c13ce2cae50aaa329858045cb01dfd62efe3db49d97541eeb178329","Arma3 assembly pin");
 var lib=assets.Materials;
 var defs=lib.Definitions.SelectMany(d=>d.Usages.Select(u=>(u,d.Material))).ToDictionary(x=>x.u,x=>x.Material);
 Check(defs.Count==16&&lib.Definitions.Select(d=>d.Material.Id).Distinct().Count()==11,"material identity");
 foreach(var (usage,mat) in defs)Check(ReferenceEquals(lib.GetMaterialByUsage(usage),mat)&&ReferenceEquals(lib.GetMaterialById(mat.Id),mat),"native material mapping");

 void Need(bool b,string msg)=>Check(b,msg);
 var raw=File.ReadAllBytes(args[2]);Check(Hash(raw)=="9a2dadfff721dc236d48ded1a88a569aeec1e69ae8775f29a6def3ccd0221db3","source hash");
 var src=OsmDataSource.CreateFromFile(args[2]);

var all=src.All.ToArray();
Need(all.Length>0&&all.Length<300000&&all.All(x=>x.Id.HasValue&&x.Id.Value>0),"native source size/IDs");
var byId=all.ToDictionary(x=>(x.Type,x.Id!.Value));
var area=new TerrainAreaUTM(new UniversalTransverseMercator("U",35,702737.1794401305,5698543.728932744),20,512);
var allowed=new Dictionary<string,string>(StringComparer.Ordinal){
 ["natural=wood"]="forest",["landuse=forest"]="forest",["natural=scrub"]="scrub",
 ["natural=grassland"]="grass",["landuse=grass"]="grass",["landuse=meadow"]="meadow",
 ["landuse=farmland"]="farmland",["landuse=orchard"]="orchard",["landuse=vineyard"]="vineyard",
 ["natural=heath"]="heath",["natural=sand"]="sand",["natural=beach"]="sand",
 ["natural=bare_rock"]="rock",["natural=scree"]="scree",["natural=wetland"]="wetland"};
// Conservative natural-cover preview only; no road, building, utility, industrial or security features.
// No POI names, addresses, access attributes, or user metadata in derived geometry.
var permittedKeys=new HashSet<string>(StringComparer.Ordinal){"natural","landuse","area","type","name","name:uk","name:ru","name:en","source","source:date","note","fixme","leaf_type","leaf_cycle","species","genus","surface","wetland","crop","meadow","landcover"};
bool TagsOk(OsmGeo o)=>o.Tags==null||o.Tags.All(t=>permittedKeys.Contains(t.Key));
string? Category(OsmGeo o){
 if(o.Tags==null||!TagsOk(o))return null;
 var matches=o.Tags.Select(t=>t.Key+"="+t.Value).Where(allowed.ContainsKey).Select(k=>allowed[k]).Distinct().ToArray();
 return matches.Length==1?matches[0]:null;
}
bool WayOk(Way w,bool requireClosed){
 if(!TagsOk(w)||w.Nodes==null||w.Nodes.Length<(requireClosed?4:2)||(requireClosed&&w.Nodes[0]!=w.Nodes[^1]))return false;
 foreach(var id in w.Nodes){
  if(!byId.TryGetValue((OsmGeoType.Node,id),out var n)||n is not Node node||!node.Latitude.HasValue||!node.Longitude.HasValue||!double.IsFinite(node.Latitude.Value)||!double.IsFinite(node.Longitude.Value)||Math.Abs(node.Latitude.Value)>90||Math.Abs(node.Longitude.Value)>180||node.Tags?.Count>0)return false;
 }
 return true;
}
bool Closure(OsmGeo o,string category){
 if(o is Way w)return WayOk(w,true);
 if(o is not Relation r||r.Tags?.GetValue("type")!="multipolygon"||r.Members==null||r.Members.Length==0)return false;
 foreach(var m in r.Members){
  if(m.Type!=OsmGeoType.Way||m.Role is not ("outer" or "inner")||!byId.TryGetValue((m.Type,m.Id),out var member)||member is not Way mw||!WayOk(mw,false))return false;
  if(mw.Tags?.Count>0&&Category(mw)!=category&&mw.Tags.Any(t=>t.Key is "landuse" or "natural"))return false;
 }
 return true;
}

 // Reuse the already reviewed natural-only admission filter. No custom material classification.
 // Preserve topology and original natural/landuse tags; omit other tags and metadata.
 var roots=all.Where(x=>x is Way||x is Relation).Where(x=>Category(x) is string k&&Closure(x,k)).ToArray();
 var rootSet=roots.Select(x=>(x.Type,x.Id!.Value)).ToHashSet();
 var ways=roots.OfType<Way>().Concat(roots.OfType<Relation>().SelectMany(r=>r.Members.Select(m=>(Way)byId[(m.Type,m.Id)]))).DistinctBy(w=>w.Id).OrderBy(w=>w.Id).ToArray();
 var nodes=ways.SelectMany(w=>w.Nodes).Distinct().OrderBy(id=>id).Select(id=>(Node)byId[(OsmGeoType.Node,id)]).ToArray();
 XElement Elem(OsmGeo g){
  var e=new XElement(g.Type.ToString().ToLowerInvariant(),new XAttribute("id",g.Id!.Value),new XAttribute("version",1));
  if(g is Node n){e.Add(new XAttribute("lat",n.Latitude!.Value.ToString("R",CultureInfo.InvariantCulture)),new XAttribute("lon",n.Longitude!.Value.ToString("R",CultureInfo.InvariantCulture)));}
  if(g is Way w)foreach(var id in w.Nodes)e.Add(new XElement("nd",new XAttribute("ref",id)));
  if(g is Relation r)foreach(var m in r.Members)e.Add(new XElement("member",new XAttribute("type","way"),new XAttribute("ref",m.Id),new XAttribute("role",m.Role)));
  if(rootSet.Contains((g.Type,g.Id.Value))&&g.Tags!=null)foreach(var t in g.Tags.Where(t=>allowed.ContainsKey(t.Key+"="+t.Value)||t.Key=="type"&&t.Value=="multipolygon"))e.Add(new XElement("tag",new XAttribute("k",t.Key),new XAttribute("v",t.Value)));
  return e;
 }
 var xml=new XElement("osm",new XAttribute("version","0.6"),nodes.Select(Elem),ways.Select(Elem),roots.OfType<Relation>().OrderBy(r=>r.Id).Select(Elem)).ToString(SaveOptions.DisableFormatting);
 var filtered=OsmDataSource.CreateFromInlineXml(xml);
 Check(filtered.Nodes.Count()==nodes.Length&&filtered.Ways.Count()==ways.Length&&filtered.Relations.Count()==roots.OfType<Relation>().Count(),"filtered topology");
 Check(filtered.All.All(x=>x.Tags==null||x.Tags.All(t=>allowed.ContainsKey(t.Key+"="+t.Value)||t.Key=="type"&&t.Value=="multipolygon")),"filtered tag scope");
 var h=File.ReadAllBytes(args[3]);var sat=File.ReadAllBytes(args[4]);
 Check(h.Length==1048576&&Hash(h)=="e3e237f8a02ad5c8b805f3882dcbec03224ded333ed016daddd634a6dc3053b8","height hash");
 Check(sat.Length==4194304&&Hash(sat)=="ff926e676f0302a5b255b4323c4c47c15084eb68556d5d66108068e27924afa1","sat hash");
 Check(!Directory.Exists(args[5]),"fresh output");
 var grid=new ElevationGrid(512,20);
 for(int y=0;y<512;y++)for(int x=0;x<512;x++)grid[x,y]=BitConverter.ToSingle(h,(y*512+x)*4);
 string GridHash(){using var mem=new MemoryStream();using(var writer=new BinaryWriter(mem,System.Text.Encoding.UTF8,true)){for(int y=0;y<512;y++)for(int x=0;x<512;x++)writer.Write(grid[x,y]);}return Hash(mem.ToArray());}
 Check(GridHash()==Hash(h),"grid load");
 if(reviewV04||renderV04){
  Check(assets.BaseWorldName=="CAWorld"&&assets.Dependencies.Count==0,"exact vanilla target base");
  var ice=lib.GetMaterialByUsage(TerrainMaterialUsage.IceSurface);
  Check(ice.ColorTexture==@"{PboPrefix}\data\gdt\zone80_ice_co.paa"&&ice.NormalTexture==@"{PboPrefix}\data\gdt\zone80_ice_nopx.paa","owned ice binding");
  Check(roots.Length==323&&nodes.Length==7355&&ways.Length==332&&filtered.Relations.Count()==2,"same admitted natural scope");
  Check(Hash(File.ReadAllBytes(args[0]))==Hash(config)&&Hash(File.ReadAllBytes(args[1]))==Hash(cache)&&Hash(File.ReadAllBytes(args[2]))==Hash(raw)&&Hash(File.ReadAllBytes(args[3]))==Hash(h)&&Hash(File.ReadAllBytes(args[4]))==Hash(sat),"inputs unchanged");
  if(reviewV04){
  var result=new{status="V04_NATIVE_INPUTS_READY_REVIEW_ONLY",approved_for_generation=false,sector="S04_03",profile_sha256=Hash(config),modelinfo_sha256=Hash(cache),osm_sha256=Hash(raw),height_sha256=GridHash(),satmap_sha256=Hash(sat),native_models=selected.Length,material_definitions=lib.Definitions.Count,material_usages=defs.Count,road_profiles=assets.Roads.Count,roots=roots.Length,filtered_nodes=nodes.Length,filtered_ways=ways.Length,filtered_relations=filtered.Relations.Count(),native_height_cells=512*512,satellite_pixels=1024*1024,placement=false,rendered=false,full_geography=false};
  Directory.CreateDirectory(args[5]);
  using(var f=new FileStream(Path.Combine(args[5],"result.json"),FileMode.CreateNew))f.Write(JsonSerializer.SerializeToUtf8Bytes(result));
  Console.WriteLine(JsonSerializer.Serialize(result));return 0;
  }
 }
 var progress=new NoProgress();var guard=new LocalCatalog(new BuildersCatalog(assets,new DenySources()));
 var ctx=new BuildContext(guard,progress,area,filtered,new MapProcessingOptions(10),new MemoryHugeImageStorage());
 try{
  ctx.SetData(new RawElevationData(grid));ctx.SetData(new ElevationData(grid));
  using var huge=new HugeImage<Rgba32>(ctx.HugeImageStorage,"accepted-gm-satellite",new Size(1024,1024));
  foreach(var part in huge.Parts){using var token=await part.AcquireAsync();var img=token.GetImageReadWrite();for(int y=0;y<part.RealRectangle.Height;y++)for(int x=0;x<part.RealRectangle.Width;x++){int i=4*((part.RealRectangle.Y+y)*1024+part.RealRectangle.X+x);img[x,y]=new Rgba32(sat[i],sat[i+1],sat[i+2],sat[i+3]);}}
  ctx.SetData(new RawSatelliteImageData(huge));
  var map=new LocalMap();
  Check(map.GetIdMapSize().Width==1024&&map.GetIdMapSize().Height==1024,"native map size");
  // Invoke the existing internal native renderer through its public Render API.
  // No changes to upstream binaries or rendering algorithms.
  var t=typeof(Arma3Assets).Assembly.GetType("GameRealisticMap.Arma3.Imagery.IdMapRender",true)!;
  var renderer=Activator.CreateInstance(t,lib,progress)!;
  using var idmap=await (Task<HugeImage<Rgba32>>)t.GetMethod("Render")!.Invoke(renderer,new object[]{map,ctx})!;
  var rgba=await Read(idmap);
  var palette=lib.Definitions.Select(d=>d.Material.Id).ToHashSet();
  var counts=new SortedDictionary<string,int>();
  for(int i=0;i<rgba.Length;i+=4){var c=new Rgb24(rgba[i],rgba[i+1],rgba[i+2]);Check(rgba[i+3]==255&&palette.Contains(c),"native palette");var key=$"{c.R},{c.G},{c.B}";counts[key]=counts.GetValueOrDefault(key)+1;}
  Check(counts.Count>1&&GridHash()==Hash(h),"nontrivial native mask and unchanged GM grid");
  var ice=lib.GetMaterialByUsage(TerrainMaterialUsage.IceSurface).Id;Check(!counts.ContainsKey($"{ice.R},{ice.G},{ice.B}"),"unavailable ice used");
  Check(guard.Calls.ContainsKey("ElevationWithLakesData"),"native lake intermediate actually built");
  // SatMapRender in this exact pinned version uses supplied imagery when FakeSatBlend=0.
  var st=typeof(Arma3Assets).Assembly.GetType("GameRealisticMap.Arma3.Imagery.SatMapRender",true)!;
  var sr=Activator.CreateInstance(st,new object?[]{lib,progress,null})!;
  var satmap=await (Task<HugeImage<Rgba32>>)st.GetMethod("Render")!.Invoke(sr,new object[]{map,ctx})!;
  var renderedSat=await Read(satmap);Check(renderedSat.SequenceEqual(sat),"native satellite parity");
  Check(GridHash()==Hash(h)&&Hash(File.ReadAllBytes(args[2]))==Hash(raw)&&Hash(File.ReadAllBytes(args[3]))==Hash(h)&&Hash(File.ReadAllBytes(args[4]))==Hash(sat),"input mutation");
  Directory.CreateDirectory(args[5]);
  File.WriteAllBytes(Path.Combine(args[5],"idmap.rgba"),rgba);
  using(var img=Image.LoadPixelData<Rgba32>(rgba,1024,1024))img.SaveAsPng(Path.Combine(args[5],"idmap.png"));
  // Satellite output is identical to accepted input: store receipt, not duplicate.
  var result=new{status=renderV04?"PASS_V04_NATIVE_NATURAL_CANDIDATE":"PASS_STOCK_RENDERER_NATURAL_SCOPE",width=1024,height=1024,pixel_m=10,filtered_nodes=nodes.Length,filtered_ways=ways.Length,filtered_relations=filtered.Relations.Count(),roots=roots.Length,builder_calls=guard.Calls.OrderBy(x=>x.Key).ToDictionary(x=>x.Key,x=>x.Value),colors=counts,idmap_sha256=Hash(rgba),satmap_sha256=Hash(renderedSat),height_sha256=GridHash(),ice_pixels=0,full_geography=false,placement=false};
  File.WriteAllText(Path.Combine(args[5],"result.json"),JsonSerializer.Serialize(result));Console.WriteLine(JsonSerializer.Serialize(result));
 }finally{ctx.DisposeHugeImages();}
 return 0;
} catch(Exception ex){Console.Error.WriteLine(ex.ToString());return 2;}
static async Task<byte[]> Read(HugeImage<Rgba32> img){
 var bytes=new byte[1024*1024*4];int n=0;
 foreach(var part in img.Parts){using var token=await part.AcquireAsync();var p=token.GetImageReadWrite();for(int y=0;y<part.RealRectangle.Height;y++)for(int x=0;x<part.RealRectangle.Width;x++){int i=4*((part.RealRectangle.Y+y)*1024+part.RealRectangle.X+x);var v=p[x,y];bytes[i]=v.R;bytes[i+1]=v.G;bytes[i+2]=v.B;bytes[i+3]=v.A;n++;}}
 if(n!=1024*1024)throw new InvalidDataException("native raster count");return bytes;
}
sealed class LocalMap:IArma3MapConfig{
 public float SizeInMeters=>10240;public int TileSize=>512;public double Resolution=>10;public int IdMapMultiplier=>1;public string PboPrefix=>"zone80";public float FakeSatBlend=>0;public string WorldName=>"zone80";public bool UseColorCorrection=>false;
}
sealed class DenySources:ISourceLocations{
 static Uri Denied()=>throw new InvalidOperationException("network source denied");
 public Uri MapToolkitSRTM15Plus=>Denied();public Uri MapToolkitSRTM1=>Denied();public Uri MapToolkitAW3D30=>Denied();public Uri WeatherStats=>Denied();public Uri OverpassApiInterpreter=>Denied();public Uri SatelliteImageProvider=>Denied();
}
sealed class LocalCatalog(IBuidersCatalog inner):IBuidersCatalog{
 static readonly HashSet<string> Allowed=new(){"CategoryAreaData","OceanData","CoastlineData","OrchardData","VineyardData","ForestData","MeadowsData","FarmlandsData","IceSurfaceData","SandSurfacesData","GrassData","WatercoursesData","ElevationWithLakesData","ScreeData","RocksData","AsphaltData","RoadsData","RailwaysData","BuildingsData","LakesData","AerowaysData","AirportData","CutlinesData","ScrubData"};
 public ConcurrentDictionary<string,int> Calls{get;}=new();
 public IDataBuilder<T> Get<T>() where T:class{if(typeof(T).Assembly!=typeof(BuildContext).Assembly||!Allowed.Contains(typeof(T).Name))throw new InvalidOperationException("unapproved native builder "+typeof(T).FullName);Calls.AddOrUpdate(typeof(T).Name,1,(_,v)=>v+1);return inner.Get<T>();}
 public void Register<T>(IDataBuilder<T> b) where T:class=>throw new NotSupportedException();
 public IEnumerable<TResult> VisitAll<TResult>(IDataBuilderVisitor<TResult> visitor)=>throw new NotSupportedException();
 public IEnumerable<T> GetOfType<T>(IContext ctx,Func<Type,bool>? filter=null) where T:class=>throw new NotSupportedException();
 public IEnumerable<object> GetAll(IContext ctx)=>throw new NotSupportedException();
}
sealed class ReviewModels:IModelInfoLibrary {
 readonly Dictionary<string,ModelInfo> byPath,byName;
 public HashSet<string> Seen {get;}=new(StringComparer.OrdinalIgnoreCase);
 public ReviewModels(IEnumerable<ModelInfo> models){byPath=models.ToDictionary(m=>m.Path,StringComparer.OrdinalIgnoreCase);byName=byPath.Values.ToDictionary(m=>m.Name,StringComparer.OrdinalIgnoreCase);}
 public bool TryResolveByPath(string path,[MaybeNullWhen(false)] out ModelInfo model){if(byPath.TryGetValue(path,out model)){Seen.Add(path);return true;}return false;}
 public bool TryResolveByName(string name,[MaybeNullWhen(false)] out ModelInfo model)=>byName.TryGetValue(name,out model);
 public ModelInfo ResolveByPath(string path)=>TryResolveByPath(path,out var m)?m:throw new InvalidOperationException("unreviewed path");
 public ModelInfo ResolveByName(string name)=>TryResolveByName(name,out var m)?m:throw new InvalidOperationException("unreviewed name");
 public bool TryRegister(string name,string path)=>false;
 public bool? IsSlopeLandContact(string path)=>null;
 public string? TryGetNoLandContact(string path)=>null;
}
