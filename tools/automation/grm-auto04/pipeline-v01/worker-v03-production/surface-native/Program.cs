using System.Security.Cryptography;
using System.Text.Json;
using System.Diagnostics.CodeAnalysis;
using GameRealisticMap;
using GameRealisticMap.Arma3;
using GameRealisticMap.Arma3.Assets;
using GameRealisticMap.Arma3.TerrainBuilder;
using GameRealisticMap.Geometries;
using SixLabors.ImageSharp;
using SixLabors.ImageSharp.PixelFormats;
using SixLabors.ImageSharp.Drawing.Processing;
using SixLabors.ImageSharp.Processing;
static void Check(bool ok,string message) { if(!ok) throw new InvalidDataException(message); }
static string Hash(byte[] b)=>Convert.ToHexString(SHA256.HashData(b)).ToLowerInvariant();
static IEnumerable<string> Paths(JsonElement e) {
 if(e.ValueKind==JsonValueKind.String && e.GetString()!.EndsWith(".p3d",StringComparison.OrdinalIgnoreCase)) yield return e.GetString()!;
 else if(e.ValueKind==JsonValueKind.Array) { foreach(var a in e.EnumerateArray()) foreach(var p in Paths(a)) yield return p; }
 else if(e.ValueKind==JsonValueKind.Object) { foreach(var a in e.EnumerateObject()) foreach(var p in Paths(a.Value)) yield return p; }
}
try {
 Check(args.Length==4,"Expected config, modelinfo, candidate, new output");
 var config=File.ReadAllBytes(args[0]); var cache=File.ReadAllBytes(args[1]);
 Check(Hash(config)=="418a6b1db5493c8b9f89f288024a769522f568483a5e614383d934506e7a941e","config hash");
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
 var all=JsonSerializer.Deserialize<List<ModelInfo>>(cache)??throw new InvalidDataException("null cache");
 Check(all.Count==491&&paths.Count==491&&names.Count==491,"cache count");
 var requested=Paths(cfg.RootElement).ToHashSet(StringComparer.OrdinalIgnoreCase);
 Check(requested.Count==163&&requested.All(p=>p.StartsWith("a3\\",StringComparison.OrdinalIgnoreCase)),"config path scope");
 var selected=all.Where(m=>requested.Contains(m.Path)).ToArray();Check(selected.Length==163,"coverage");
 var resolver=new ReviewModels(selected);
 var assets=JsonSerializer.Deserialize<Arma3Assets>(config,Arma3Assets.CreateJsonSerializerOptions(resolver,false))??throw new InvalidDataException("null assets");
 Check(resolver.Seen.SetEquals(requested),"native parser lookup coverage");
 Check(assets.Materials.Definitions.Count==11&&assets.Roads.Count==9,"config parse shape");


 Check(Hash(File.ReadAllBytes(typeof(Arma3Assets).Assembly.Location))=="2d1ba0763c13ce2cae50aaa329858045cb01dfd62efe3db49d97541eeb178329","Arma3 assembly pin");
 var lib=assets.Materials;
 var defs=lib.Definitions.SelectMany(d=>d.Usages.Select(u=>(u,d.Material))).ToDictionary(x=>x.u,x=>x.Material);
 Check(defs.Count==16&&lib.Definitions.Select(d=>d.Material.Id).Distinct().Count()==11,"material identity");
 foreach(var (usage,mat) in defs)Check(ReferenceEquals(lib.GetMaterialByUsage(usage),mat)&&ReferenceEquals(lib.GetMaterialById(mat.Id),mat),"native material mapping");

 const int N=1024;
 var input=File.ReadAllBytes(args[2]);
 Check(Hash(input)=="4200a6cc0153140d298f2c1a012e38634e00ba2f617b480be23b8fbb41ca83aa","natural candidate pin");
 Check(!Directory.Exists(args[3]),"fresh output");
 using var doc=JsonDocument.Parse(input);
 var root=doc.RootElement;
 Check(root.GetProperty("sector").GetString()=="S04_03"&&root.GetProperty("status").GetString()=="CANDIDATE_PRE_PRIORITY","candidate contract");
 // Limited natural-only policy. No other category inferred; wetland stays explicitly held.
 // Grass for scrub/heath is a proposed gameplay material, not a source classification.
 var order=new (string cat,byte id,TerrainMaterialUsage? usage,byte veg)[]{
  ("farmland",1,TerrainMaterialUsage.FarmLand,0),
  ("grass",2,TerrainMaterialUsage.Grass,3),
  ("heath",3,TerrainMaterialUsage.Grass,3),
  ("scrub",4,TerrainMaterialUsage.Grass,2),
  ("forest",5,TerrainMaterialUsage.ForestGround,1),
  ("sand",6,TerrainMaterialUsage.Sand,0),
  ("wetland",7,null,0)};
 var groups=order.ToDictionary(x=>x.cat,x=>new List<TerrainPolygon>());
 List<TerrainPoint> Ring(JsonElement r)=>r.EnumerateArray().Select(p=>new TerrainPoint(p[0].GetSingle(),p[1].GetSingle())).ToList();
 foreach(var f in root.GetProperty("features").EnumerateArray()){
  var category=f.GetProperty("category").GetString()!;
  Check(groups.ContainsKey(category),"unexpected class");
  var polygon=new TerrainPolygon(Ring(f.GetProperty("shell")),f.GetProperty("holes").EnumerateArray().Select(Ring).ToList());
  Check(polygon.AsPolygon.IsValid&&double.IsFinite(polygon.Area)&&polygon.Area>0,"invalid input polygon");
  groups[category].Add(polygon);
 }
 Check(groups.Values.Sum(g=>g.Count)==197,"feature count");
 var bits=new byte[N*N];var sem=new byte[N*N];var veg=new byte[N*N];var rgba=new byte[N*N*4];
 var options=new DrawingOptions();options.GraphicsOptions.Antialias=false;
 // Native GRM polygon helper, identical north-first cell-edge formula to TerrainToIdMapPixel for 10m.
 IEnumerable<PointF> Pixels(IEnumerable<TerrainPoint> pts)=>pts.Select(p=>new PointF(p.X/10f,(10240f-p.Y)/10f));
 var counts=new Dictionary<string,int>();
 foreach(var k in order){
  using var m=new Image<Rgba32>(N,N,new Rgba32(0,0,0,255));
  m.Mutate(d=>{foreach(var p in groups[k.cat])PolygonDrawHelper.DrawPolygon(d,p,new SolidBrush(Color.White),options,Pixels);});
  int count=0;var col=k.usage.HasValue?lib.GetMaterialByUsage(k.usage.Value).Id:new Rgb24(0,0,0);
  for(int y=0;y<N;y++)for(int x=0;x<N;x++){
   var v=m[x,y];Check(v.A==255&&v.R==v.G&&v.G==v.B&&(v.R==0||v.R==255),"binary native raster");
   if(v.R==0)continue;
   int i=y*N+x;count++;bits[i]|=(byte)(1<<(k.id-1));sem[i]=k.id;veg[i]=k.veg;
   rgba[4*i]=col.R;rgba[4*i+1]=col.G;rgba[4*i+2]=col.B;rgba[4*i+3]=k.usage.HasValue?(byte)255:(byte)0;
  }
  counts[k.cat]=count;
 }
 Check(sem.Any(x=>x==5)&&sem.Any(x=>x==7),"missing expected forest/wetland");
 Directory.CreateDirectory(args[3]);
 void Write(string name,byte[] data)=>File.WriteAllBytes(Path.Combine(args[3],name),data);
 Write("category-bits.u8",bits);Write("semantic.u8",sem);Write("vegetation-eligibility.u8",veg);Write("material.rgba",rgba);
 using(var img=Image.LoadPixelData<Rgba32>(rgba,N,N)){img.SaveAsPng(Path.Combine(args[3],"material-candidate.png"));}
 var finals=order.ToDictionary(k=>k.cat,k=>sem.Count(v=>v==k.id));
 var report=new{status="NATURAL_MASK_CANDIDATE",width=N,height=N,pixel_m=10,row_order="north-first",source_sha256=Hash(input),policy=order.Select(k=>new{category=k.cat,id=k.id,usage=k.usage?.ToString(),vegetation=k.veg}),input_polygons=groups.ToDictionary(x=>x.Key,x=>x.Value.Count),raw_pixels=counts,final_pixels=finals,unknown=sem.Count(x=>x==0),overlap=bits.Count(x=>(x&(x-1))!=0),material_pixels=Enumerable.Range(0,N*N).Count(i=>rgba[4*i+3]==255),held_wetland=sem.Count(x=>x==7),vegetation_pixels=veg.Count(v=>v!=0),placement=false,full_idmap=false};
 File.WriteAllText(Path.Combine(args[3],"native-result.json"),JsonSerializer.Serialize(report));
 Console.WriteLine(JsonSerializer.Serialize(report));return 0;
} catch(Exception ex){Console.Error.WriteLine(ex.ToString());return 2;}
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
