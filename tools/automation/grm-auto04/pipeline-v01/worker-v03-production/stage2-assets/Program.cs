using System.Security.Cryptography;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Reflection;
using System.Text;
using GameRealisticMap.Arma3.GameEngine;
using GameRealisticMap.Arma3.IO;
using Pmad.ProgressTracking;
using SixLabors.ImageSharp;
using SixLabors.ImageSharp.PixelFormats;
using SixLabors.ImageSharp.Processing;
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
 bool bindIce=args.Length==7&&args[0]=="--bind-v04-ice";
 bool reviewV04=(args.Length==3&&args[0]=="--review-v04")||bindIce;
 Check(args.Length==2||reviewV04,"Expected historical v03 paths, --review-v04 config modelinfo, or --bind-v04-ice config modelinfo co nopx preview-tga output");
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
 if(bindIce) {
  BindIce(args,config,cache,assets,selected,requested);
  return 0;
 }
 Console.WriteLine(JsonSerializer.Serialize(new{status=reviewV04?"V04_NATIVE_ASSET_REVIEW_ONLY_BLOCKED_FOR_GENERATION":"NATIVE_ASSET_PLAN_ONLY",config_sha256=Hash(config),modelinfo_sha256=Hash(cache),model_paths=requested.OrderBy(p=>p,StringComparer.OrdinalIgnoreCase),road_profiles=assets.Roads.Count,materials=lib.Definitions.Select(d=>new{usages=d.Usages.Select(u=>u.ToString()).OrderBy(u=>u,StringComparer.Ordinal),rgb=new[]{(int)d.Material.Id.R,(int)d.Material.Id.G,(int)d.Material.Id.B},color=d.Material.ColorTexture,normal=d.Material.NormalTexture}).OrderBy(m=>string.Join(",",m.usages),StringComparer.Ordinal),generators=catalog}));
 return 0;
} catch(Exception ex){Console.Error.WriteLine(ex.ToString());return 2;}

static void BindIce(string[] args,byte[] config,byte[] cache,Arma3Assets baseline,ModelInfo[] selected,HashSet<string> requested) {
 // Only reviewed inputs; no game engine, full terrain generation or P: writes.
 const string coHash="1a4104498558b42d7b11c2ce7bbdc3a281368086ee43d4d9b7848dfe526208d7";
 const string noHash="02b7cc77a0529a59744e4730995ef8ce802763a9e6081161a93a11b0d67b47c0";
 const string tgaHash="664ccf7b07b7ba7d2de83584265991f3d5f85cbe69c7e7f7998d59e25f2116be";
 var co=File.ReadAllBytes(args[3]);var no=File.ReadAllBytes(args[4]);var tga=File.ReadAllBytes(args[5]);
 Check(Hash(co)==coHash&&Hash(no)==noHash&&Hash(tga)==tgaHash,"reviewed ice source identity");
 var output=Path.GetFullPath(args[6]);
 Check(Path.GetFileName(output)=="ice-bound-export"&&String.Equals(Path.GetDirectoryName(output),Directory.GetCurrentDirectory(),StringComparison.OrdinalIgnoreCase)&&!Directory.Exists(output)&&!File.Exists(output),"fresh own review output required");
 var root=JsonNode.Parse(config)!.AsObject();
 var rows=root["Materials"]!["Definitions"]!.AsArray();
 var ice=rows.Single(x=>x!["Usages"]!.AsArray().Count==1&&x["Usages"]![0]!.GetValue<string>()=="IceSurface")!.AsObject();
 var mat=ice["Material"]!.AsObject();var surface=ice["Surface"]!.AsObject();
 Check(mat["Id"]!.GetValue<string>()=="C3E6FFFF"&&surface["Name"]!.GetValue<string>()=="arm_ice"&&surface["Files"]!.GetValue<string>()=="arm_ice_*"&&ice["Data"]==null,"exact old ice contract");
 mat["ColorTexture"]=@"{PboPrefix}\data\gdt\zone80_ice_co.paa";
 mat["NormalTexture"]=@"{PboPrefix}\data\gdt\zone80_ice_nopx.paa";
 using(var img=Image.Load<Rgba32>(tga)) {
  Check(img.Width==2048&&img.Height==2048,"preview source size");
  img.Mutate(c=>c.Resize(8,8));
  using var png=new MemoryStream();img.SaveAsPng(png);
  mat["FakeSatPngImage"]=Convert.ToBase64String(png.ToArray());
 }
 surface["Name"]="Zone80Ice";surface["Files"]="zone80_ice_*";
 var resolver=new ReviewModels(selected);
 var opts=Arma3Assets.CreateJsonSerializerOptions(resolver,false);
 ice["Data"]=JsonSerializer.SerializeToNode(new TerrainMaterialData(TerrainMaterialDataFormat.PAA,co,no),opts);
 var candidate=Encoding.UTF8.GetBytes(root.ToJsonString(new JsonSerializerOptions{WriteIndented=true})+"\n");
 var assets=JsonSerializer.Deserialize<Arma3Assets>(candidate,opts)??throw new InvalidDataException("native candidate parser");
 Check(resolver.Seen.SetEquals(requested)&&assets.BaseWorldName=="CAWorld"&&assets.BaseDependency=="A3_Map_Data","native candidate base/models");
 var lib=assets.Materials;
 Check(lib.Definitions.Count==11&&lib.Definitions.Sum(d=>d.Usages.Length)==16&&assets.Roads.Count==9,"native candidate shape");
 var d=lib.Definitions.Single(d=>d.Usages.SequenceEqual(new[]{TerrainMaterialUsage.IceSurface}));
 Check(d.Data!=null&&d.Data.Format==TerrainMaterialDataFormat.PAA&&lib.Definitions.Count(x=>x.Data!=null)==1&&Hash(d.Data.ColorTexture)==coHash&&Hash(d.Data.NormalTexture)==noHash,"owned embedded data only");
 Check(d.Surface!=null&&d.Surface.Name=="Zone80Ice"&&d.Surface.Files=="zone80_ice_*"&&d.Surface.Character.Count==0&&d.Surface.Match("zone80_ice_co")&&d.Surface.Match("zone80_ice_nopx"),"native ice surface match");
 Check(ReferenceEquals(lib.GetMaterialByUsage(TerrainMaterialUsage.IceSurface),d.Material)&&ReferenceEquals(lib.GetMaterialById(d.Material.Id),d.Material),"native ice mapping");
 Check(new Arma3LayerGeneratorCatalog(assets).Generators.Count()==27,"native generator catalog");
 // Exercise actual native config generator and actual native embedded-file unpacker,
 // using a memory-only writer, then persist only the bounded review artifacts.
 var map=new IceReviewMap();
 var oldWriter=new ReviewWriter();MaterialConfigGenerator.GenerateConfigFiles(oldWriter,map,baseline.Materials);
 var writer=new ReviewWriter();MaterialConfigGenerator.GenerateConfigFiles(writer,map,lib);
 var helper=typeof(Arma3Assets).Assembly.GetType("GameRealisticMap.Arma3.GameEngine.TerrainMaterialHelper",true)!;
 helper.GetMethod("UnpackEmbeddedFiles",BindingFlags.Public|BindingFlags.Static)!.Invoke(null,new object[]{lib,new NoProgress(),writer,map});
 const string coPath=@"zone80\data\gdt\zone80_ice_co.paa",noPath=@"zone80\data\gdt\zone80_ice_nopx.paa";
 Check(writer.Files.Keys.ToHashSet().SetEquals(new[]{coPath,noPath,@"zone80\surfaces.hpp",@"zone80\clutter.hpp"}),"native output whitelist");
 Check(Hash(writer.Files[coPath].ToArray())==coHash&&Hash(writer.Files[noPath].ToArray())==noHash,"native embedded unpack parity");
 string Text(ReviewWriter w,string path)=>Encoding.UTF8.GetString(w.Files[path].ToArray());
 var cfg=Text(writer,@"zone80\surfaces.hpp");
 Check(Text(oldWriter,@"zone80\surfaces.hpp")==""&&Text(oldWriter,@"zone80\clutter.hpp")==Text(writer,@"zone80\clutter.hpp"),"stock globals absent; clutter unchanged");
 Check(cfg.Contains("class Zone80Ice : Default")&&cfg.Contains("files=\"zone80_ice_*\"")&&cfg.Contains("character=\"empty\"")&&!cfg.Contains("arm_ice")&&System.Text.RegularExpressions.Regex.Matches(cfg,@"class\s+\w+\s*:\s*Default").Count==1,"unique native surface only");
 // Single synthetic RVMAT reference fixture; no real terrain layers.
 var rv=ImageryCompiler.MakeRvMat(new ImageryTile(0,0,512,0,512,512,1),map,new[]{d.Material});
 Check(rv.Contains(coPath)&&rv.Contains(noPath)&&!rv.Contains("{PboPrefix}")&&!rv.Contains("arm_ice"),"native RVMAT owned texture references");
 Check(Hash(File.ReadAllBytes(args[1]))==Hash(config)&&Hash(File.ReadAllBytes(args[2]))==Hash(cache),"original inputs unchanged");
 Directory.CreateDirectory(output);
 void Save(string rel,byte[] b) {
  var path=Path.Combine(output,rel);
  Directory.CreateDirectory(Path.GetDirectoryName(path)!);
  using var f=new FileStream(path,FileMode.CreateNew);f.Write(b);
 }
 Save("Zone80_v04_OWNED_ICE_REVIEW.grma3a",candidate);
 foreach(var kv in writer.Files)Save(kv.Key,kv.Value.ToArray());
 Save("ice-reference-fixture.rvmat",Encoding.UTF8.GetBytes(rv));
 var report=new{status="OWNED_ICE_NATIVE_EXPORT_PASS_REVIEW_ONLY",approved_for_generation=false,source_sha256=Hash(config),profile_sha256=Hash(candidate),co_sha256=coHash,nopx_sha256=noHash,embedded_native_unpack="PASS",native_surface="PASS",stock_globals="NONE",clutter="UNCHANGED",native_rvmat_fixture="PASS",native_parser="PASS",runtime="NOT_RUN",generation="FORBIDDEN",native_outputs=writer.Files.ToDictionary(k=>k.Key,k=>Hash(k.Value.ToArray()))};
 Save("binding-review.json",JsonSerializer.SerializeToUtf8Bytes(report,new JsonSerializerOptions{WriteIndented=true}));
 Console.WriteLine(JsonSerializer.Serialize(report));
}
sealed class IceReviewMap:IArma3MapConfig{
 public float SizeInMeters=>10240;public int TileSize=>512;public double Resolution=>10;public int IdMapMultiplier=>1;public string PboPrefix=>"zone80";public float FakeSatBlend=>0;public string WorldName=>"zone80";public bool UseColorCorrection=>false;
}
sealed class ReviewWriter:IGameFileSystemWriter{
 public Dictionary<string,MemoryStream> Files{get;}=new(StringComparer.OrdinalIgnoreCase);
 public void CreateDirectory(string p){if(p!=@"zone80"&&p!=@"zone80\data\gdt")throw new InvalidDataException("unexpected directory "+p);}
 public Stream Create(string p){
  if(p!=@"zone80\data\gdt\zone80_ice_co.paa"&&p!=@"zone80\data\gdt\zone80_ice_nopx.paa"&&p!=@"zone80\surfaces.hpp"&&p!=@"zone80\clutter.hpp")throw new InvalidDataException("unexpected output "+p);
  var m=new MemoryStream();Files.Add(p,m);return m;
 }
 public void WriteTextFile(string p,string text){using var s=Create(p);s.Write(Encoding.UTF8.GetBytes(text));}
 public void WritePngImage(string p,Image image)=>throw new NotSupportedException();
 public bool FileExists(string p)=>Files.ContainsKey(p);
 public IEnumerable<string> FindAll(string p)=>throw new NotSupportedException();
 public Stream? OpenFileIfExists(string p)=>throw new NotSupportedException();
 public DateTime? GetLastWriteTimeUtc(string p)=>throw new NotSupportedException();
 public string? GetLocationInfoForError(string p)=>throw new NotSupportedException();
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
