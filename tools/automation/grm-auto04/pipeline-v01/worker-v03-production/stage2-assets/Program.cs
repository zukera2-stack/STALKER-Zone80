using System.Security.Cryptography;
using System.Text.Json;
using System.Diagnostics.CodeAnalysis;
using GameRealisticMap.Arma3;
using GameRealisticMap.Arma3.Assets;
using GameRealisticMap.Arma3.TerrainBuilder;
static void Check(bool ok,string message) { if(!ok) throw new InvalidDataException(message); }
static string Hash(byte[] b)=>Convert.ToHexString(SHA256.HashData(b)).ToLowerInvariant();
static IEnumerable<string> Paths(JsonElement e) {
 if(e.ValueKind==JsonValueKind.String && e.GetString()!.EndsWith(".p3d",StringComparison.OrdinalIgnoreCase)) yield return e.GetString()!;
 else if(e.ValueKind==JsonValueKind.Array) { foreach(var a in e.EnumerateArray()) foreach(var p in Paths(a)) yield return p; }
 else if(e.ValueKind==JsonValueKind.Object) { foreach(var a in e.EnumerateObject()) foreach(var p in Paths(a.Value)) yield return p; }
}
try {
 // Historical v03 invocation stays byte-compatible. Explicit v04 review only.
 bool reviewV04=args.Length==3&&args[0]=="--review-v04";
 Check(args.Length==2||reviewV04,"Expected historical v03 paths or --review-v04 config modelinfo");
 int offset=reviewV04?1:0;
 var config=File.ReadAllBytes(args[offset]); var cache=File.ReadAllBytes(args[offset+1]);
 var expectedConfig=reviewV04?"e2c4963027c0d8da854511772c91ca23db7238feb608136c836f8e10ac58c27e":"418a6b1db5493c8b9f89f288024a769522f568483a5e614383d934506e7a941e";
 Check(Hash(config)==expectedConfig,"config hash");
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
 var catalog=new Arma3LayerGeneratorCatalog(assets).Generators.Select(g=>g.GetType().Name).OrderBy(n=>n,StringComparer.Ordinal).ToArray();
 Check(catalog.Length==27&&catalog.Distinct().Count()==27,"native generator catalog");
 if(reviewV04) {
  Check(cfg.RootElement.GetProperty("BaseWorldName").GetString()=="CAWorld"&&cfg.RootElement.GetProperty("BaseDependency").GetString()=="A3_Map_Data","v04 base");
  var definitions=cfg.RootElement.GetProperty("Materials").GetProperty("Definitions");
  Check(definitions.EnumerateArray().All(d=>!d.TryGetProperty("Data",out var data)||data.ValueKind==JsonValueKind.Null),"stock material Data must be absent/null");
 }
 Console.WriteLine(JsonSerializer.Serialize(new{status=reviewV04?"V04_NATIVE_ASSET_REVIEW_ONLY_BLOCKED_FOR_GENERATION":"NATIVE_ASSET_PLAN_ONLY",config_sha256=Hash(config),modelinfo_sha256=Hash(cache),model_paths=requested.OrderBy(p=>p,StringComparer.OrdinalIgnoreCase),road_profiles=assets.Roads.Count,materials=lib.Definitions.Select(d=>new{usages=d.Usages.Select(u=>u.ToString()).OrderBy(u=>u,StringComparer.Ordinal),rgb=new[]{(int)d.Material.Id.R,(int)d.Material.Id.G,(int)d.Material.Id.B},color=d.Material.ColorTexture,normal=d.Material.NormalTexture}).OrderBy(m=>string.Join(",",m.usages),StringComparer.Ordinal),generators=catalog}));
 return 0;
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
