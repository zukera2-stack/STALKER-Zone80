using System.Security.Cryptography;
using System.Text.Json;
using BIS.PBO;
using BIS.Core.Config;
using GameRealisticMap;
using GameRealisticMap.ManMade.Places;
using GameRealisticMap.Nature.Ocean;
using GameRealisticMap.ElevationModel;
using GameRealisticMap.Nature.Weather;
using Pmad.HugeImages.Storage;
using Pmad.HugeImages;
using BIS.WRP;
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
 if(args.Length==1&&args[0]=="--pack-staged-own-fixture") {
  var root=Directory.GetCurrentDirectory();var d=Path.Combine(root,"binarize-staged-review-01");
  string FH(string p)=>Hash(File.ReadAllBytes(p));
  var receipt=Path.Combine(d,"receipt.json");Check(FH(receipt)=="062082db6226a864d57b6b86c6e52cca83d1737bf1565f2d19f309c2c2f69b4c","exact staged receipt");
  using var rd=JsonDocument.Parse(File.ReadAllBytes(receipt));var r=rd.RootElement;
  foreach(var k in new[]{"all_model_errors","material_errors","texture_errors","asserts","exit"})Check(r.GetProperty(k).GetInt32()==0,"staged diagnostic gate "+k);
  var source=Path.Combine(root,"fixture-export","zone80_qa_surface");
  var binary=Path.Combine(d,"zone80_qa_surface","zone80_qa_surface.wrp");
  var sourceWrp=Path.Combine(source,"zone80_qa_surface.wrp");
  Check(FH(sourceWrp)=="3a88ea8405c4da53dee8b82e5fe730056e5a250c0cbd77095bfa7f31449ddaf9","source WRP");
  Check(FH(binary)=="fa086332ca51e1780a26310f8e4f703edd9143a997d775463a67611d7d5ac79a","staged WRP");
  AnyWrp ReadWrp(string p){using var f=File.OpenRead(p);var w=new AnyWrp();w.Read(new BIS.Core.Streams.BinaryReaderEx(f));return w;}
  var a=ReadWrp(sourceWrp);var b=ReadWrp(binary);
  var ma=a.MaterialIndex.Select(i=>a.MatNames[i]).ToArray();var mb=b.MaterialIndex.Select(i=>b.MatNames[i]).ToArray();
  Check(a.LandRangeX==b.LandRangeX&&a.LandRangeY==b.LandRangeY&&a.TerrainRangeX==b.TerrainRangeX&&a.TerrainRangeY==b.TerrainRangeY&&a.CellSize==b.CellSize&&a.Elevation.SequenceEqual(b.Elevation)&&ma.SequenceEqual(mb,StringComparer.OrdinalIgnoreCase)&&ma.Length==16384&&b.ObjectsCount==0,"native WRP readback");
  var old=Path.Combine(root,"package-review.json");
  Check(FH(old)=="b6b528deba3a0d95beb9c1ae18d67923bf152a78aa32eedaff61a37ebef42397","original package receipt");
  Check(FH(Path.Combine(root,"mod-review","addons","zone80_qa_surface.pbo"))=="7db9ecd3fe30db8f81c0c3f353e25e7273745ac3e3b511041733a46fe234a4f2","original PBO");
  using var prior=JsonDocument.Parse(File.ReadAllBytes(old));
  var entries=new SortedDictionary<string,string>(StringComparer.OrdinalIgnoreCase);
  foreach(var row in prior.RootElement.GetProperty("entries").EnumerateObject()){
   var n=row.Name;Check(!Path.IsPathRooted(n)&&!n.Split('\\').Any(x=>x==".."||x=="."||x.Length==0)&&!n.StartsWith("a3\\",StringComparison.OrdinalIgnoreCase),"own entry");
   var path=n.EndsWith(".wrp")?binary:n.EndsWith(".rvmat")?Path.Combine(root,"binarized","zone80_qa_surface",n):Path.Combine(source,n);
   if(!n.EndsWith(".wrp"))Check(FH(path)==row.Value.GetString(),"unchanged entry "+n);
   entries.Add(n,path);
  }
  Check(entries.Count==85,"exact count");
  var dest=Path.Combine(d,"mod-review","addons");Check(!Directory.Exists(dest),"fresh successor");Directory.CreateDirectory(dest);
  var target=Path.Combine(dest,"zone80_qa_surface.pbo");
  using(var pbo=new PBO()){
   pbo.PropertiesPairs.Add(new KeyValuePair<string,string>("prefix","zone80_qa_surface"));
   foreach(var kv in entries)pbo.Files.Add(new PBOFileToAdd(new FileInfo(kv.Value),kv.Key));
   pbo.SaveTo(target);
  }
  var hashes=new SortedDictionary<string,string>(StringComparer.OrdinalIgnoreCase);
  using(var pbo=new PBO(target)){
   Check(pbo.Prefix=="zone80_qa_surface"&&pbo.Files.Count==85,"native prefix/count");
   foreach(var e in pbo.Files){using var f=e.OpenRead();using var mem=new MemoryStream();f.CopyTo(mem);var h=Hash(mem.ToArray());Check(h==FH(entries[e.FileName]),"exact entry "+e.FileName);hashes.Add(e.FileName,h);}
   var pc=pbo.GetRootConfig();Check(pc?.Root.GetClass("CfgPatches")?.GetClass("arm_zone80_qa_surface")?.GetArray<string>("requiredAddons")?.Length==42,"42 patches");
  }
  var result=new{status="STAGED_OWN_FIXTURE_PACKAGE_PASS_RESIDUAL_CONFIG_DIAGNOSTICS_OPEN",approved_for_generation=false,game_runtime="NOT_RUN",pbo_sha256=FH(target),bytes=new FileInfo(target).Length,entries=hashes,changed_entry="zone80_qa_surface.wrp",source_cells=ma.Length,elevation_exact=true,material_cells_exact=true,objects=0,staged_receipt_sha256=FH(receipt),original_package_receipt_sha256=FH(old)};
  using(var f=new FileStream(Path.Combine(d,"package-review.json"),FileMode.CreateNew))f.Write(JsonSerializer.SerializeToUtf8Bytes(result,new JsonSerializerOptions{WriteIndented=true}));
  Console.WriteLine(JsonSerializer.Serialize(new{result.status,result.pbo_sha256,result.bytes,entries=hashes.Count,result.source_cells}));
  return 0;
 }
 if(args.Length==1&&args[0]=="--pack-own-fixture") {
  var root=Directory.GetCurrentDirectory();var exp=Path.Combine(root,"fixture-export");var src=Path.Combine(exp,"zone80_qa_surface");
  var bin=Path.Combine(root,"binarized","zone80_qa_surface");
  string FileHash(string p)=>Hash(File.ReadAllBytes(p));
  var conv=Path.Combine(root,"conversion.json");var rv=Path.Combine(root,"rvmat-conversion.json");
  Check(FileHash(conv)=="50e6ef57fa1a60bc3049fa3c716f35d82f1133e1c1096d3c827cb0dc5abdb19f"&&FileHash(rv)=="280bbe3f6369fdd288300c93f020773896a7de08e8e678cbf3e7959e657dc323","exact conversion receipts");
  Check(FileHash(Path.Combine(root,"wrp-readback.json"))=="54d24a9f4ac3b4a63cda82a5486f25c2afc7153e3fc28526aad69331f50147c7","exact WRP readback");
  using var cv=JsonDocument.Parse(File.ReadAllBytes(conv));using var rm=JsonDocument.Parse(File.ReadAllBytes(rv));
  var sourceReport=Path.Combine(exp,"fixture-source.json");Check(FileHash(sourceReport)==cv.RootElement.GetProperty("source_sha256").GetString(),"exact source receipt");
  using var original=JsonDocument.Parse(File.ReadAllBytes(sourceReport));
  foreach(var row in original.RootElement.GetProperty("files").EnumerateObject())Check(FileHash(Path.Combine(exp,row.Name))==row.Value.GetString(),"source intact "+row.Name);
  var entries=new SortedDictionary<string,string>(StringComparer.OrdinalIgnoreCase);
  void Add(string name,string path,string sha) {
   Check(!Path.IsPathRooted(name)&&!name.Split('\\').Any(n=>n==".."||n=="."||n.Length==0)&&FileHash(path)==sha,"own exact entry "+name);
   entries.Add(name,path);
  }
  Add("config.bin",Path.Combine(src,"config.bin"),cv.RootElement.GetProperty("cfg_sha256").GetString()!);
  Add("zone80_qa_surface.wrp",Path.Combine(bin,"zone80_qa_surface.wrp"),"0ce2b8408b4d9c3ecc7b949485c78542fa265eba81f62845301e1817974842ba");
  foreach(var row in cv.RootElement.GetProperty("paa").EnumerateArray())Add(row[0].GetString()!,Path.Combine(src,row[0].GetString()!),row[1].GetString()!);
  foreach(var row in rm.RootElement.GetProperty("rvmats").EnumerateArray()) {
   var name=@"data\layers\"+row[0].GetString();Add(name,Path.Combine(bin,name),row[1].GetString()!);
  }
  foreach(var row in original.RootElement.GetProperty("files").EnumerateObject()) {
   var rel=row.Name.Substring("zone80_qa_surface\\".Length);
   if(rel.StartsWith(@"data\gdt\")&&rel.EndsWith(".paa")||rel.StartsWith(@"data\roads\"))Add(rel,Path.Combine(src,rel),row.Value.GetString()!);
  }
  Check(entries.Count==85&&entries.Keys.Count(n=>n.EndsWith(".paa"))==54&&entries.Keys.Count(n=>n.EndsWith(".rvmat"))==25,"own package entry count");
  Check(entries.Keys.All(n=>!n.StartsWith("a3\\",StringComparison.OrdinalIgnoreCase)),"no stock assets packed");
  var outDir=Path.Combine(root,"mod-review","addons");Check(!Directory.Exists(outDir),"fresh output");Directory.CreateDirectory(outDir);
  var target=Path.Combine(outDir,"zone80_qa_surface.pbo");
  using(var pbo=new PBO()) {
   pbo.PropertiesPairs.Add(new KeyValuePair<string,string>("prefix","zone80_qa_surface"));
   foreach(var kv in entries)pbo.Files.Add(new PBOFileToAdd(new FileInfo(kv.Value),kv.Key));
   pbo.SaveTo(target);
  }
  var hashes=new SortedDictionary<string,string>(StringComparer.OrdinalIgnoreCase);
  using(var pbo=new PBO(target)) {
   Check(pbo.Prefix=="zone80_qa_surface"&&pbo.Files.Count==entries.Count,"PBO prefix/count");
   foreach(var e in pbo.Files) {using var f=e.OpenRead();using var mem=new MemoryStream();f.CopyTo(mem);var hash=Hash(mem.ToArray());Check(hash==FileHash(entries[e.FileName]),"PBO entry byte equality "+e.FileName);hashes.Add(e.FileName,hash);}
   var packConfig=pbo.GetRootConfig();Check(packConfig!=null,"native PBO config");
   var patch=packConfig!.Root.GetClass("CfgPatches")?.GetClass("arm_zone80_qa_surface");
   Check(patch!=null&&patch.GetArray<string>("requiredAddons")?.Length==42,"native PBO 42 requiredAddons");
  }
  var result=new{status="OWN_SYNTHETIC_PBO_PACKED_READBACK_PASS_BINARIZE_DIAGNOSTICS_OPEN",approved_for_generation=false,game_runtime="NOT_RUN",prefix="zone80_qa_surface",pbo_sha256=FileHash(target),bytes=new FileInfo(target).Length,entries=hashes,source_receipt_sha256=FileHash(sourceReport),conversion_receipt_sha256=FileHash(conv),rvmat_receipt_sha256=FileHash(rv),wrp_readback_sha256=FileHash(Path.Combine(root,"wrp-readback.json")),binarize_receipt_sha256=FileHash(Path.Combine(root,"binarize-review.json"))};
  using(var f=new FileStream(Path.Combine(root,"package-review.json"),FileMode.CreateNew))f.Write(JsonSerializer.SerializeToUtf8Bytes(result,new JsonSerializerOptions{WriteIndented=true}));
  Console.WriteLine(JsonSerializer.Serialize(new{result.status,result.pbo_sha256,result.bytes,entries=hashes.Count,result.source_receipt_sha256}));
  return 0;
 }
 if(args.Length==1&&args[0]=="--verify-own-wrp") {
  var root=Directory.GetCurrentDirectory();
  var src=Path.Combine(root,"fixture-export","zone80_qa_surface","zone80_qa_surface.wrp");
  var dst=Path.Combine(root,"binarized","zone80_qa_surface","zone80_qa_surface.wrp");
  Check(Hash(File.ReadAllBytes(src))=="3a88ea8405c4da53dee8b82e5fe730056e5a250c0cbd77095bfa7f31449ddaf9","source WRP");
  Check(Hash(File.ReadAllBytes(dst))=="0ce2b8408b4d9c3ecc7b949485c78542fa265eba81f62845301e1817974842ba","binary WRP");
  AnyWrp ReadWrp(string p){using var f=File.OpenRead(p);var w=new AnyWrp();w.Read(new BIS.Core.Streams.BinaryReaderEx(f));return w;}
  var a=ReadWrp(src);var b=ReadWrp(dst);
  var ma=a.MaterialIndex.Select(i=>a.MatNames[i]).ToArray();var mb=b.MaterialIndex.Select(i=>b.MatNames[i]).ToArray();
  var result=new{status="NATIVE_WRP_READBACK",source_dims=new[]{a.LandRangeX,a.LandRangeY,a.TerrainRangeX,a.TerrainRangeY},binary_dims=new[]{b.LandRangeX,b.LandRangeY,b.TerrainRangeX,b.TerrainRangeY},source_cell=a.CellSize,binary_cell=b.CellSize,elevation_exact=a.Elevation.SequenceEqual(b.Elevation),source_height_min=a.Elevation.Min(),binary_height_min=b.Elevation.Min(),binary_height_max=b.Elevation.Max(),source_materials=a.MatNames,binary_materials=b.MatNames,material_cells_exact=ma.SequenceEqual(mb,StringComparer.OrdinalIgnoreCase),source_cells=ma.Length,binary_cells=mb.Length,source_objects=a.ObjectsCount,binary_objects=b.ObjectsCount};
  Console.WriteLine(JsonSerializer.Serialize(result));
  using var f=new FileStream(Path.Combine(root,"wrp-readback.json"),FileMode.CreateNew);
  f.Write(JsonSerializer.SerializeToUtf8Bytes(result,new JsonSerializerOptions{WriteIndented=true}));
  return 0;
 }
 if(args.Length==1&&args[0]=="--inspect-wrp-api") {
  foreach(var t in typeof(EditableWrp).Assembly.GetExportedTypes().Where(t=>t.Name.Contains("Wrp",StringComparison.OrdinalIgnoreCase))) {
   Console.WriteLine(t.FullName+" "+string.Join(";",t.GetConstructors().Select(c=>c.ToString()))+" PROPS="+string.Join(",",t.GetProperties().Select(p=>p.Name+":"+p.PropertyType.Name))+" METHODS="+string.Join(";",t.GetMethods(BindingFlags.Public|BindingFlags.Static|BindingFlags.DeclaredOnly).Select(m=>m.ToString())));
  }
  return 0;
 }
 // Historical v03 invocation stays byte-compatible. Explicit v04 review only.
 bool buildFixture=args.Length==5&&args[0]=="--build-own-world-fixture";
 bool reviewClosure=(args.Length==7||args.Length==8)&&args[0]=="--review-patch-closure";
 bool reviewExtra=args.Length==7&&args[0]=="--review-model-extra-deps";
 bool reviewModels=args.Length==6&&args[0]=="--review-model-deps";
 bool reviewPbo=args.Length==6&&args[0]=="--review-pbo-deps";
 bool reviewWorld=args.Length==4&&args[0]=="--review-world-config";
 bool bindIce=args.Length==7&&args[0]=="--bind-v04-ice";
 bool reviewV04=(args.Length==3&&args[0]=="--review-v04")||bindIce;
 Check(args.Length==2||reviewV04||reviewWorld||reviewPbo||reviewModels||reviewExtra||reviewClosure||buildFixture,"Expected historical v03 paths, --review-v04 config modelinfo, --bind-v04-ice config modelinfo co nopx preview-tga output or --review-world-config profile modelinfo output or --review-pbo-deps profile modelinfo prior-manifest game-root output");
 int offset=reviewV04||reviewWorld||reviewPbo||reviewModels||reviewExtra||reviewClosure||buildFixture?1:0;
 var config=File.ReadAllBytes(args[offset]); var cache=File.ReadAllBytes(args[offset+1]);
 var expectedConfig=reviewWorld||reviewPbo||reviewModels||reviewExtra||reviewClosure||buildFixture?"227bc137747c6bd233e2e70b37d11f2c01e4a9ba93364bce7978fee3b5b0a179":reviewV04?"e2c4963027c0d8da854511772c91ca23db7238feb608136c836f8e10ac58c27e":"418a6b1db5493c8b9f89f288024a769522f568483a5e614383d934506e7a941e";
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
 if(buildFixture) {
  await BuildFixture(args,assets,config);
  return 0;
 }
 if(reviewClosure) {
  ReviewPatchClosure(args,config);
  return 0;
 }
 if(reviewExtra) {
  ReviewExtraDependencies(args,config);
  return 0;
 }
 if(reviewModels) {
  ReviewModelDependencies(args,config,requested);
  return 0;
 }
 if(reviewPbo) {
  ReviewPbo(args,config);
  return 0;
 }
 if(reviewWorld) {
  ReviewWorld(args,assets,config);
  return 0;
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

static void ReviewWorld(string[] args,Arma3Assets assets,byte[] config) {
 var output=Path.GetFullPath(args[3]);
 Check(Path.GetFileName(output)=="world-config-export"&&String.Equals(Path.GetDirectoryName(output),Directory.GetCurrentDirectory(),StringComparison.OrdinalIgnoreCase)&&!Directory.Exists(output)&&!File.Exists(output),"fresh own world review output required");
 Check(assets.BaseWorldName=="CAWorld"&&assets.BaseDependency=="A3_Map_Data"&&assets.Dependencies.Count==0,"own base/dependency contract");
 var defs=assets.Materials.Definitions;
 var ice=defs.Single(d=>d.Usages.SequenceEqual(new[]{TerrainMaterialUsage.IceSurface}));
 Check(defs.Count==11&&defs.Sum(d=>d.Usages.Length)==16&&defs.Count(d=>d.Data!=null)==1&&ice.Data?.Format==TerrainMaterialDataFormat.PAA&&ice.Surface?.Name=="Zone80Ice","owned profile contract");
 // This is a config-only synthetic fixture at the approved world SIZE, never a new map/sector.
 // No real geography, acquisition, builders, WRP or game. Any unexpected context access throws.
 var map=new WorldReviewMap();
 var area=TerrainAreaUTM.CreateFromSouthWest(new CoordinateSharp.Coordinate(0.5,3.0),20,4096);
 Check(area.SizeInMeters==81920&&map.SizeInMeters==81920,"one-world size");
 var writer=new ReviewWriter(true);var context=new WorldReviewContext();
 var type=typeof(Arma3Assets).Assembly.GetType("GameRealisticMap.Arma3.GameEngine.GameConfigGenerator",true)!;
 var generator=Activator.CreateInstance(type,assets,writer)??throw new InvalidDataException("native generator constructor");
 type.GetMethod("Generate",BindingFlags.Public|BindingFlags.Instance)!.Invoke(generator,new object[]{map,context,area});
 string Text(string name)=>Encoding.UTF8.GetString(writer.Files[@"zone80\"+name].ToArray());
 var expected=new[]{"config.cpp","mapinfos.hpp","names.hpp","ace-weather.hpp","clutter.hpp","surfaces.hpp","grma3-dependencies.json"};
 Check(writer.Files.Keys.ToHashSet().SetEquals(expected.Select(x=>@"zone80\"+x)),"exact native world config outputs");
 var main=Text("config.cpp");var infos=Text("mapinfos.hpp");var surf=Text("surfaces.hpp");var clutter=Text("clutter.hpp");
 Check(main.Contains("class zone80: CAWorld")&&main.Contains("class arm_zone80")&&main.Contains("class CAWorld;")&&main.Contains("worldName = \"zone80\\zone80.wrp\""),"native world class and own world path");
 Check(System.Text.RegularExpressions.Regex.IsMatch(main,@"requiredAddons\[\]\s*=\s*\{\s*""A3_Map_Data""\s*\};"),"measured base-only native requiredAddons");
 Check(!main.Contains("arm_centraleurope")&&!main.Contains("arm_world_centraleurope")&&!main.Contains("z\\arm"),"forbidden base excluded");
 Check(infos.Contains("mapSize=81920;")&&infos.Contains("enableTerrainSynth = 0;"),"synthetic config world size and no outer elevation");
 Check(Text("names.hpp")==""&&Text("ace-weather.hpp")==""&&Text("grma3-dependencies.json")=="[]","explicit empty fixture inputs; no third-party mod list");
 foreach(var inc in new[]{"names.hpp","clutter.hpp","mapinfos.hpp","ace-weather.hpp","surfaces.hpp"})Check(System.Text.RegularExpressions.Regex.IsMatch(main,@"#include\s*"""+System.Text.RegularExpressions.Regex.Escape(inc)+@""""),"native include "+inc);
 Check(surf.Contains("class Zone80Ice : Default")&&System.Text.RegularExpressions.Regex.Matches(surf,@"class\s+\w+\s*:\s*Default").Count==1&&!surf.Contains("arm_ice"),"own surface only");
 var characters=defs.Where(d=>d.Surface!=null).SelectMany(d=>d.Surface!.Character).ToArray();
 Check(characters.Length==35&&characters.Select(c=>c.Name).Distinct(StringComparer.OrdinalIgnoreCase).Count()==35,"profile unique clutter names");
 var classes=System.Text.RegularExpressions.Regex.Matches(clutter,@"class\s+(\w+)\s*:\s*DefaultClutter").Select(m=>m.Groups[1].Value).ToHashSet(StringComparer.OrdinalIgnoreCase);
 Check(classes.SetEquals(characters.Select(c=>c.Name)),"generated local clutter names");
 foreach(var c in characters)Check(clutter.Contains(c.Model.Path,StringComparison.OrdinalIgnoreCase),"generated local clutter model "+c.Name);
 Check(context.Reads.OrderBy(x=>x).SequenceEqual(new[]{"CitiesData","CitiesData","ElevationOutOfBoundsData","OceanData","WeatherData"}),"bounded data access: "+string.Join(",",context.Reads));
 // Output after native generation and all bounded review checks succeeded. No stub .wrp or PBO.
 Directory.CreateDirectory(output);
 foreach(var kv in writer.Files) {
  var p=Path.Combine(output,kv.Key);
  Directory.CreateDirectory(Path.GetDirectoryName(p)!);
  using var f=new FileStream(p,FileMode.CreateNew);f.Write(kv.Value.ToArray());
 }
 var report=new{status="NATIVE_WORLD_CONFIG_FIXTURE_PASS_REVIEW_ONLY",approved_for_generation=false,profile_sha256=Hash(config),native_world_size=81920,synthetic_geography=true,native_outputs=writer.Files.ToDictionary(k=>k.Key,k=>Hash(k.Value.ToArray())),native_required_addons=new[]{"A3_Map_Data"},dependency_count=assets.Dependencies.Count,clutter_classes=classes.Count,stock_global_surface_definitions=0,own_global_surface_definitions=1,required_addons_closure="PARTIAL_NOT_PRODUCTION",stock_character_inheritance="NOT_RUN",runtime="NOT_RUN",generation="FORBIDDEN",context_reads=context.Reads};
 using(var f=new FileStream(Path.Combine(output,"world-config-review.json"),FileMode.CreateNew))f.Write(JsonSerializer.SerializeToUtf8Bytes(report,new JsonSerializerOptions{WriteIndented=true}));
 Console.WriteLine(JsonSerializer.Serialize(report));
}

static void ReviewPbo(string[] args,byte[] config) {
 // Only official archive headers / CfgPatches metadata, not surface/character
 // comparison, extraction, P3D/RVMAT content, game execution or P: writes.
 const string priorHash="9ac0bc4d69fc0fcad0aa8e44b8fa5db02c9a4d6ec9e16fc179cef324427d9d9c";
 var priorBytes=File.ReadAllBytes(args[3]);Check(Hash(priorBytes)==priorHash,"exact prior audit manifest");
 using var prior=JsonDocument.Parse(priorBytes);using var profile=JsonDocument.Parse(config);
 var game=Path.GetFullPath(args[4]);var output=Path.GetFullPath(args[5]);
 Check(File.Exists(Path.Combine(game,"arma3_x64.exe")),"installed game");
 Check(Path.GetFileName(output)=="pbo-dependency-export"&&String.Equals(Path.GetDirectoryName(output),Directory.GetCurrentDirectory(),StringComparison.OrdinalIgnoreCase)&&!Directory.Exists(output)&&!File.Exists(output),"fresh own dependency output required");
 // Native PboFileSystem uses the official platform archive directories; no mods or Contact.
 var gamePaths=PboFileSystem.GetArma3Paths(game).Where(Directory.Exists).ToArray();
 Check(gamePaths.Length>0&&gamePaths.All(p=>!Path.GetFileName(p).Equals("Contact",StringComparison.OrdinalIgnoreCase)),"official archive roots only");
 var fs=new PboFileSystem(gamePaths,Array.Empty<string>());
 IEnumerable<string> Leaves(JsonElement e) {
  if(e.ValueKind==JsonValueKind.String) {
   var v=e.GetString()!;
   if(new[]{".p3d",".paa",".rvmat"}.Any(s=>v.EndsWith(s,StringComparison.OrdinalIgnoreCase)))yield return v.ToLowerInvariant();
  } else if(e.ValueKind==JsonValueKind.Array) {
   foreach(var a in e.EnumerateArray())foreach(var x in Leaves(a))yield return x;
  } else if(e.ValueKind==JsonValueKind.Object) {
   foreach(var a in e.EnumerateObject())foreach(var x in Leaves(a.Value))yield return x;
  }
 }
 var leaves=Leaves(profile.RootElement).ToHashSet(StringComparer.OrdinalIgnoreCase);
 var stock=leaves.Where(p=>p.StartsWith(@"a3\")).OrderBy(p=>p,StringComparer.Ordinal).ToArray();
 var own=leaves.Except(stock,StringComparer.OrdinalIgnoreCase).ToHashSet();
 Check(stock.Length==201&&own.SetEquals(new[]{@"{pboprefix}\data\gdt\zone80_ice_co.paa",@"{pboprefix}\data\gdt\zone80_ice_nopx.paa"}),"reviewed resource reference set");
 var owners=new SortedDictionary<string,string>(StringComparer.OrdinalIgnoreCase);var missing=new List<string>();
 string Rel(string p) {
  var rel=Path.GetRelativePath(game,Path.GetFullPath(p));
  Check(!Path.IsPathRooted(rel)&&!rel.StartsWith(".."+Path.DirectorySeparatorChar)&&rel!="..","archive containment");
  return rel.Replace('\\','/');
 }
 foreach(var leaf in stock) {
  var pbo=fs.GetPboFile(leaf);
  if(pbo==null)missing.Add(leaf);
  else owners.Add(leaf,Rel(pbo));
 }
 // Read only exact CfgPatches declarations for these selected archives and the
 // 28 named unresolved candidates. Retain the old audit's static evidence.
 var requested=prior.RootElement.GetProperty("direct_asset_patch_candidates").EnumerateObject().Select(x=>x.Name).OrderBy(n=>n,StringComparer.OrdinalIgnoreCase).ToArray();
 var unresolved=prior.RootElement.GetProperty("closure").GetProperty("unresolved_local_names").EnumerateArray().Select(e=>e.GetString()!).ToArray();
 Check(requested.Length==34&&unresolved.Length==28,"prior review scope");
 var files=new SortedDictionary<string,string[]>(StringComparer.OrdinalIgnoreCase);
 var configClasses=new SortedDictionary<string,string[]>(StringComparer.OrdinalIgnoreCase);
 var leafConfigs=new SortedDictionary<string,string>(StringComparer.OrdinalIgnoreCase);
 var noNearestConfig=new List<string>();
 // Exact filename candidates for the unresolved names; no broad config read.
 var roots=gamePaths.Concat(new[]{Path.Combine(game,"Tacops")}.Where(Directory.Exists)).Distinct(StringComparer.OrdinalIgnoreCase);
 var inventory=roots.SelectMany(p=>Directory.EnumerateFiles(p,"*.pbo",SearchOption.AllDirectories)).GroupBy(p=>Path.GetFileNameWithoutExtension(p),StringComparer.OrdinalIgnoreCase).ToDictionary(g=>g.Key,g=>g.ToArray(),StringComparer.OrdinalIgnoreCase);
 var archivePaths=owners.Values.Distinct(StringComparer.OrdinalIgnoreCase).ToHashSet(StringComparer.OrdinalIgnoreCase);
 foreach(var patch in unresolved) {
  Check(patch.StartsWith("a3_",StringComparison.OrdinalIgnoreCase),"unresolved A3 patch only");
  if(inventory.TryGetValue(patch.Substring(3),out var candidates)&&candidates.Length==1)archivePaths.Add(Rel(candidates[0]));
 }
 var declaredBy=new Dictionary<string,List<string>>(StringComparer.OrdinalIgnoreCase);
 var required=new SortedDictionary<string,string[]>(StringComparer.OrdinalIgnoreCase);
 var errors=new SortedDictionary<string,string>(StringComparer.OrdinalIgnoreCase);
 foreach(var rel in archivePaths.OrderBy(p=>p,StringComparer.OrdinalIgnoreCase)) {
  try {
   using var pbo=new PBO(Path.Combine(game,rel));
   // Use actual owner archive prefix plus exact nearest config.bin entry,
   // not the extracted P: directory and not a scan of unrelated configurations.
   var entries=pbo.Files.Where(e=>Path.GetFileName(e.FileName).Equals("config.bin",StringComparison.OrdinalIgnoreCase))
    .GroupBy(e=>e.FileName,StringComparer.OrdinalIgnoreCase).ToDictionary(g=>g.Key,g=>g.ToArray(),StringComparer.OrdinalIgnoreCase);
   var selectedConfigs=new HashSet<string>(StringComparer.OrdinalIgnoreCase);
   if(entries.ContainsKey("config.bin"))selectedConfigs.Add("config.bin");
   var prefix=pbo.Prefix.TrimEnd('\\')+"\\";
   foreach(var leaf in owners.Where(kv=>kv.Value.Equals(rel,StringComparison.OrdinalIgnoreCase)).Select(kv=>kv.Key)) {
    if(!leaf.StartsWith(prefix,StringComparison.OrdinalIgnoreCase)){noNearestConfig.Add(leaf);continue;}
    var inner=leaf.Substring(prefix.Length);
    var dir=Path.GetDirectoryName(inner)??"";
    string? nearest=null;
    while(true) {
     var name=dir.Length==0?"config.bin":dir+"\\config.bin";
     if(entries.ContainsKey(name)){nearest=name;break;}
     if(dir.Length==0)break;
     dir=Path.GetDirectoryName(dir)??"";
    }
    if(nearest==null){noNearestConfig.Add(leaf);continue;}
    selectedConfigs.Add(nearest);
    leafConfigs.Add(leaf,rel+"#"+nearest);
   }
   var archiveClasses=new HashSet<string>(StringComparer.OrdinalIgnoreCase);
   foreach(var entryName in selectedConfigs.OrderBy(n=>n,StringComparer.OrdinalIgnoreCase)) {
    var locator=rel+"#"+entryName;
    try {
     Check(entries[entryName].Length==1,"unique config entry");
     var cfg=entries[entryName][0].ReadAsConfig();
     var patches=cfg?.Root.GetClass("CfgPatches");
     if(patches==null){errors.Add(locator,"NO_CFGPATCHES");continue;}
     var classes=patches.Entries.OfType<ParamClass>().ToArray();
     configClasses.Add(locator,classes.Select(c=>c.Name).ToArray());
     foreach(var c in classes) {
      archiveClasses.Add(c.Name);
      if(!declaredBy.TryGetValue(c.Name,out var a))declaredBy[c.Name]=a=new();
      a.Add(locator);
      if(requested.Contains(c.Name,StringComparer.OrdinalIgnoreCase)||unresolved.Contains(c.Name,StringComparer.OrdinalIgnoreCase)) {
       if(!required.ContainsKey(c.Name))required.Add(c.Name,c.GetArray<string>("requiredAddons")??Array.Empty<string>());
      }
     }
    } catch(Exception ex){errors[locator]=ex.GetType().Name;}
   }
   files.Add(rel,archiveClasses.OrderBy(n=>n,StringComparer.OrdinalIgnoreCase).ToArray());
  } catch(Exception ex){errors[rel]=ex.GetType().Name;}
 }
 object[] Rows(IEnumerable<string> names)=>names.Select(n=>(object)new{name=n,providers=declaredBy.TryGetValue(n,out var p)?p.ToArray():Array.Empty<string>(),requiredAddons=required.TryGetValue(n,out var req)?req:Array.Empty<string>()}).ToArray();
 int Unique(IEnumerable<string> names)=>names.Count(n=>declaredBy.TryGetValue(n,out var p)&&p.Count==1);
 var report=new{status="PBO_METADATA_REVIEW_ONLY",approved_for_generation=false,profile_sha256=Hash(config),prior_audit_sha256=Hash(priorBytes),stock_references=stock.Length,stock_resolved=owners.Count,stock_missing=missing,stock_archives=owners.Values.Distinct(StringComparer.OrdinalIgnoreCase).Count(),native_archive_metadata_errors=errors,actual_owners=owners,archive_patch_classes=files,config_patch_classes=configClasses,nearest_leaf_configs=leafConfigs,missing_nearest_config=noNearestConfig,direct_patch_names=requested.Length,direct_unique=Unique(requested),direct=Rows(requested),previously_unresolved_names=unresolved.Length,previously_unresolved_unique=Unique(unresolved),previously_unresolved=Rows(unresolved),stock_surface_character_inheritance="NOT_RUN",p3d_rvmat_transitive="NOT_RUN",entitlement="NOT_RUN",runtime="NOT_RUN",generation="FORBIDDEN"};
 Directory.CreateDirectory(output);
 using(var f=new FileStream(Path.Combine(output,"pbo-dependency-review.json"),FileMode.CreateNew))f.Write(JsonSerializer.SerializeToUtf8Bytes(report,new JsonSerializerOptions{WriteIndented=true}));
 Console.WriteLine(JsonSerializer.Serialize(new{report.status,report.stock_references,report.stock_resolved,report.stock_missing,report.stock_archives,report.native_archive_metadata_errors,nearest_config_count=leafConfigs.Count,missing_nearest_config=noNearestConfig,selected_config_count=configClasses.Count,report.direct_patch_names,report.direct_unique,report.previously_unresolved_names,report.previously_unresolved_unique,report.generation}));
}

static void ReviewModelDependencies(string[] args,byte[] config,HashSet<string> requested) {
 var manifest=File.ReadAllBytes(args[3]);
 Check(Hash(manifest)=="bc144e6945673f3d9757e8ab4416309119ae4db321371968b9c16dfbbd6fa873","exact prior dependency manifest");
 using var prior=JsonDocument.Parse(manifest);using var profile=JsonDocument.Parse(config);
 Check(prior.RootElement.GetProperty("profile_sha256").GetString()==Hash(config)&&!prior.RootElement.GetProperty("approved_for_generation").GetBoolean(),"review identity");
 var game=Path.GetFullPath(args[4]);var output=Path.GetFullPath(args[5]);
 Check(File.Exists(Path.Combine(game,"arma3_x64.exe")),"installed game");
 Check(Path.GetFileName(output)=="model-dependency-export"&&String.Equals(Path.GetDirectoryName(output),Directory.GetCurrentDirectory(),StringComparison.OrdinalIgnoreCase)&&!Directory.Exists(output)&&!File.Exists(output),"fresh own model review output required");
 var fs=new PboFileSystem(PboFileSystem.GetArma3Paths(game).Where(Directory.Exists),Array.Empty<string>());
 var library=new ModelInfoLibrary(fs);
 var todo=new Queue<string>();var visited=new HashSet<string>(StringComparer.OrdinalIgnoreCase);
 var owners=new SortedDictionary<string,string>(StringComparer.OrdinalIgnoreCase);
 var missing=new SortedSet<string>(StringComparer.OrdinalIgnoreCase);var unsupported=new SortedSet<string>(StringComparer.OrdinalIgnoreCase);
 var procedural=new HashSet<string>(StringComparer.OrdinalIgnoreCase);var extras=new SortedSet<string>(StringComparer.OrdinalIgnoreCase);
 var errors=new SortedDictionary<string,string>(StringComparer.OrdinalIgnoreCase);
 var edges=new SortedDictionary<string,SortedSet<string>>(StringComparer.OrdinalIgnoreCase);
 var models=new SortedSet<string>(StringComparer.OrdinalIgnoreCase);var materials=new SortedSet<string>(StringComparer.OrdinalIgnoreCase);
 var seeds=new HashSet<string>(StringComparer.OrdinalIgnoreCase);
 var watch=System.Diagnostics.Stopwatch.StartNew();bool limit=false;int lods=0,proxies=0;
 void Enqueue(string raw,string? parent,string kind) {
  if(string.IsNullOrWhiteSpace(raw))return;
  if(raw.TrimStart().StartsWith("#")){procedural.Add(raw);return;}
  var p=raw.Trim().Replace('/','\\').TrimStart('\\').ToLowerInvariant();
  if(kind=="proxy"&&p.StartsWith("proxy:"))p=p.Substring(6);
  if(kind=="proxy"&&!p.EndsWith(".p3d"))p+=".p3d";
  if(!p.StartsWith(@"a3\")||p.Contains(':')||p.Split('\\').Any(x=>x.Length==0||x==".."||x==".")){unsupported.Add(raw);return;}
  if(!new[]{".p3d",".paa",".rvmat"}.Any(s=>p.EndsWith(s))){extras.Add(p);return;}
  if(parent!=null){if(!edges.TryGetValue(parent,out var e))edges[parent]=e=new(StringComparer.OrdinalIgnoreCase);e.Add(p);}
  else seeds.Add(p);
  if(visited.Add(p))todo.Enqueue(p);
 }
 IEnumerable<string> Leaves(JsonElement e) {
  if(e.ValueKind==JsonValueKind.String){var v=e.GetString()!;if(v.StartsWith(@"a3\",StringComparison.OrdinalIgnoreCase)&&new[]{".p3d",".paa",".rvmat"}.Any(x=>v.EndsWith(x,StringComparison.OrdinalIgnoreCase)))yield return v;}
  else if(e.ValueKind==JsonValueKind.Array){foreach(var a in e.EnumerateArray())foreach(var x in Leaves(a))yield return x;}
  else if(e.ValueKind==JsonValueKind.Object){foreach(var a in e.EnumerateObject())foreach(var x in Leaves(a.Value))yield return x;}
 }
 foreach(var p in Leaves(profile.RootElement).Distinct(StringComparer.OrdinalIgnoreCase).OrderBy(p=>p,StringComparer.OrdinalIgnoreCase))Enqueue(p,null,"declared");
 Check(seeds.Count==201&&seeds.Where(p=>p.EndsWith(".p3d")).ToHashSet(StringComparer.OrdinalIgnoreCase).SetEquals(requested),"exact stock seeds");
 var proxyProperty=typeof(BIS.P3D.ODOL.LOD).GetProperty("Proxies",BindingFlags.Instance|BindingFlags.NonPublic|BindingFlags.Public);
 Check(proxyProperty!=null,"native proxy metadata available");
 void ScanMaterial(ParamClass c,string parent) {
  foreach(var key in new[]{"texture","surfaceInfo","material"}){var v=c.GetValue<string>(key);if(!String.IsNullOrEmpty(v))Enqueue(v,parent,"material");}
  foreach(var child in c.Entries.OfType<ParamClass>())ScanMaterial(child,parent);
 }
 while(todo.Count>0) {
  if(owners.Count+missing.Count>=5000||models.Count>=500||materials.Count>=1500||watch.Elapsed.TotalSeconds>90){limit=true;break;}
  var p=todo.Dequeue();
  try {
   var archive=fs.GetPboFile(p);
   if(archive==null){missing.Add(p);continue;}
   var rel=Path.GetRelativePath(game,Path.GetFullPath(archive));
   Check(!Path.IsPathRooted(rel)&&!rel.StartsWith(".."+Path.DirectorySeparatorChar)&&rel!="..","archive containment");
   owners.Add(p,rel.Replace('\\','/'));
   if(p.EndsWith(".p3d")) {
    var odol=library.ReadODOL(p);if(odol==null){errors[p]="NATIVE_ODOL_NOT_AVAILABLE";continue;}
    Check(odol.Lods!=null&&odol.Lods.Length>0,"native LOD list");
    foreach(var lod in odol.Lods!) {
     foreach(var t in lod.GetTextures())Enqueue(t,p,"texture");
     foreach(var m in lod.GetMaterials())Enqueue(m,p,"material");
     var arr=(Array?)proxyProperty!.GetValue(lod);Check(arr!=null,"native proxy array");
     foreach(var proxy in arr!){var prop=proxy!.GetType().GetProperty("ProxyModel");Check(prop!=null,"native proxy property");Enqueue((string?)prop!.GetValue(proxy)??"",p,"proxy");proxies++;}
     lods++;
    }
    models.Add(p);
   } else if(p.EndsWith(".rvmat")) {
    using var stream=fs.OpenFileIfExists(p);Check(stream!=null,"native material stream");
    var rv=new ParamFile(stream!);ScanMaterial(rv.Root,p);materials.Add(p);
   }
  } catch(Exception ex){errors[p]=ex.GetType().Name+":"+ex.GetBaseException().GetType().Name;}
 }
 var report=new{status="MODEL_MATERIAL_NATIVE_REFERENCE_REVIEW_ONLY",approved_for_generation=false,profile_sha256=Hash(config),prior_manifest_sha256=Hash(manifest),declared_count=seeds.Count,seed_models=requested.Count,seed_models_parsed=requested.Count(p=>models.Contains(p)),models_parsed=models.Count,lods_parsed=lods,proxy_records=proxies,materials_parsed=materials.Count,stock_paths_resolved=owners.Count,archives=owners.Values.Distinct(StringComparer.OrdinalIgnoreCase).Count(),unresolved_paths=missing,unclassified_references=unsupported,other_extension_references=extras,native_parse_errors=errors,procedural_texture_count=procedural.Count,queued_remaining=todo.Count,limit_hit=limit,owners,reference_edges=edges,parsed_models=models,parsed_materials=materials,stock_character_inheritance="NOT_RUN",config_dependency_closure="PARTIAL",runtime="NOT_RUN",generation="FORBIDDEN"};
 Directory.CreateDirectory(output);
 using(var f=new FileStream(Path.Combine(output,"model-dependency-review.json"),FileMode.CreateNew))f.Write(JsonSerializer.SerializeToUtf8Bytes(report,new JsonSerializerOptions{WriteIndented=true}));
 Console.WriteLine(JsonSerializer.Serialize(new{report.status,report.seed_models,report.seed_models_parsed,report.models_parsed,report.lods_parsed,report.proxy_records,report.materials_parsed,report.stock_paths_resolved,report.archives,missing=missing.Count,unclassified=unsupported.Count,other_extensions=extras.Count,errors=errors.Count,report.procedural_texture_count,report.queued_remaining,report.limit_hit,report.generation}));
}

static void ReviewExtraDependencies(string[] args,byte[] config) {
 var models=File.ReadAllBytes(args[3]);var direct=File.ReadAllBytes(args[4]);
 Check(Hash(models)=="c59addaf1cfb16ba9c87358597831a3c54868ae157e08e3971a4e070d64cac19"&&Hash(direct)=="fa63dfc7189ae9adbe1eecdfce3dadb953d29a98c2191d5485ccbcb3f6f21fb1","exact reviewed receipts");
 using var m=JsonDocument.Parse(models);using var d=JsonDocument.Parse(direct);
 Check(m.RootElement.GetProperty("profile_sha256").GetString()==Hash(config)&&d.RootElement.GetProperty("profile_sha256").GetString()==Hash(config),"same profile");
 var game=Path.GetFullPath(args[5]);var output=Path.GetFullPath(args[6]);
 Check(File.Exists(Path.Combine(game,"arma3_x64.exe")),"installed game");
 Check(Path.GetFileName(output)=="model-extra-export"&&String.Equals(Path.GetDirectoryName(output),Directory.GetCurrentDirectory(),StringComparison.OrdinalIgnoreCase)&&!Directory.Exists(output)&&!File.Exists(output),"fresh own extra review output required");
 var owners=m.RootElement.GetProperty("owners").EnumerateObject().ToDictionary(x=>x.Name,x=>x.Value.GetString()!,StringComparer.OrdinalIgnoreCase);
 var seeds=d.RootElement.GetProperty("actual_owners").EnumerateObject().ToDictionary(x=>x.Name,x=>x.Value.GetString()!,StringComparer.OrdinalIgnoreCase);
 Check(owners.Count==1049&&seeds.Count==201&&seeds.All(kv=>owners.TryGetValue(kv.Key,out var o)&&o==kv.Value),"original seed archive parity");
 var extras=m.RootElement.GetProperty("other_extension_references").EnumerateArray().Select(x=>x.GetString()!).ToHashSet(StringComparer.OrdinalIgnoreCase);
 Check(extras.Count==25&&extras.All(p=>p.StartsWith(@"a3\")&&p.EndsWith(".bisurf")),"exact extra extension scope");
 var archives=owners.Values.Distinct(StringComparer.OrdinalIgnoreCase).OrderBy(n=>n,StringComparer.OrdinalIgnoreCase).ToArray();
 Check(archives.Length==29,"exact archive scope");
 var bisurfMatches=new SortedDictionary<string,List<string>>(StringComparer.OrdinalIgnoreCase);
 var leafConfigs=new SortedDictionary<string,string>(StringComparer.OrdinalIgnoreCase);
 var configClasses=new SortedDictionary<string,string[]>(StringComparer.OrdinalIgnoreCase);
 var required=new SortedDictionary<string,string[]>(StringComparer.OrdinalIgnoreCase);
 var errors=new SortedDictionary<string,string>(StringComparer.OrdinalIgnoreCase);
 var missingNearest=new List<string>();
 var candidatePatchCounts=new SortedDictionary<string,int>(StringComparer.OrdinalIgnoreCase);
 var multi=new SortedDictionary<string,string[]>(StringComparer.OrdinalIgnoreCase);
 var noPatch=new List<string>();
 foreach(var rel in archives) {
  var full=Path.GetFullPath(Path.Combine(game,rel));var check=Path.GetRelativePath(game,full);
  Check(!Path.IsPathRooted(check)&&!check.StartsWith(".."+Path.DirectorySeparatorChar)&&check!="..","archive containment");
  using var pbo=new PBO(full);
  var prefix=pbo.Prefix.TrimEnd('\\')+"\\";
  var entries=pbo.Files.GroupBy(e=>e.FileName,StringComparer.OrdinalIgnoreCase).ToDictionary(g=>g.Key,g=>g.ToArray(),StringComparer.OrdinalIgnoreCase);
  var refs=owners.Where(kv=>kv.Value.Equals(rel,StringComparison.OrdinalIgnoreCase)&&!seeds.ContainsKey(kv.Key)).Select(kv=>kv.Key).ToList();
  foreach(var extra in extras.Where(p=>p.StartsWith(prefix,StringComparison.OrdinalIgnoreCase))) {
   var name=extra.Substring(prefix.Length);
   if(entries.TryGetValue(name,out var found)) {
    if(!bisurfMatches.TryGetValue(extra,out var matches))bisurfMatches[extra]=matches=new();
    foreach(var e in found){Check(e.Size>0,"nonempty BISURF entry");matches.Add(rel);}
    refs.Add(extra);
   }
  }
  var selected=new Dictionary<string,List<string>>(StringComparer.OrdinalIgnoreCase);
  foreach(var leaf in refs) {
   if(!leaf.StartsWith(prefix,StringComparison.OrdinalIgnoreCase)){missingNearest.Add(leaf);continue;}
   var inner=leaf.Substring(prefix.Length);
   if(!entries.ContainsKey(inner)){errors[leaf]="OWNER_ENTRY_MISMATCH";continue;}
   var dir=Path.GetDirectoryName(inner)??"";string? nearest=null;
   while(true) {
    var name=dir.Length==0?"config.bin":dir+"\\config.bin";
    if(entries.ContainsKey(name)){nearest=name;break;}
    if(dir.Length==0)break;
    dir=Path.GetDirectoryName(dir)??"";
   }
   if(nearest==null){missingNearest.Add(leaf);continue;}
   if(!selected.TryGetValue(nearest,out var refsForConfig))selected[nearest]=refsForConfig=new();
   refsForConfig.Add(leaf);
   if(!leafConfigs.TryAdd(leaf,rel+"#"+nearest))errors[leaf]="AMBIGUOUS_EXTRA_OWNER";
  }
  foreach(var item in selected) {
   var loc=rel+"#"+item.Key;
   try {
    Check(entries[item.Key].Length==1,"unique config entry");
    var patches=entries[item.Key][0].ReadAsConfig()?.Root.GetClass("CfgPatches");
    var classes=patches?.Entries.OfType<ParamClass>().ToArray()??Array.Empty<ParamClass>();
    var names=classes.Select(c=>c.Name).ToArray();
    configClasses.Add(loc,names);
    foreach(var c in classes) {
     var req=c.GetArray<string>("requiredAddons")??Array.Empty<string>();
     if(required.TryGetValue(c.Name,out var old)){if(!old.SequenceEqual(req))errors[loc+"#"+c.Name]="PATCH_REQUIREMENTS_CONFLICT";}
     else required.Add(c.Name,req);
    }
    if(names.Length==1)candidatePatchCounts[names[0]]=candidatePatchCounts.GetValueOrDefault(names[0])+item.Value.Count;
    else if(names.Length==0)noPatch.AddRange(item.Value);
    else foreach(var leaf in item.Value)multi.Add(leaf,names);
   }catch(Exception ex){errors[loc]=ex.GetType().Name;}
  }
 }
 var missingBisurf=extras.Where(p=>!bisurfMatches.ContainsKey(p)).OrderBy(p=>p).ToArray();
 var ambiguousBisurf=bisurfMatches.Where(kv=>kv.Value.Count!=1).Select(kv=>kv.Key).ToArray();
 var seedPatchNames=d.RootElement.GetProperty("direct").EnumerateArray().Select(x=>x.GetProperty("name").GetString()!).ToHashSet(StringComparer.OrdinalIgnoreCase);
 var newCandidates=candidatePatchCounts.Keys.Where(n=>!seedPatchNames.Contains(n)).OrderBy(n=>n,StringComparer.OrdinalIgnoreCase).ToArray();
 var report=new{status="MODEL_EXTRA_PBO_METADATA_REVIEW_ONLY",approved_for_generation=false,profile_sha256=Hash(config),model_receipt_sha256=Hash(models),direct_receipt_sha256=Hash(direct),new_p3d_paa_rvmat=owners.Count-seeds.Count,bisurf_expected=extras.Count,bisurf_unique=bisurfMatches.Count(kv=>kv.Value.Count==1),bisurf_matches=bisurfMatches,bisurf_missing=missingBisurf,bisurf_ambiguous=ambiguousBisurf,nearest_leaf_configs=leafConfigs,missing_nearest_config=missingNearest,config_patch_classes=configClasses,required_addons_by_patch=required,unique_patch_leaf_counts=candidatePatchCounts,new_patch_candidates=newCandidates,multiple_patch_candidates=multi,no_patch_declaration=noPatch,metadata_errors=errors,stock_character_inheritance="NOT_RUN",config_dependency_closure="PARTIAL",runtime="NOT_RUN",generation="FORBIDDEN"};
 Directory.CreateDirectory(output);
 using(var f=new FileStream(Path.Combine(output,"model-extra-review.json"),FileMode.CreateNew))f.Write(JsonSerializer.SerializeToUtf8Bytes(report,new JsonSerializerOptions{WriteIndented=true}));
 Console.WriteLine(JsonSerializer.Serialize(new{report.status,report.new_p3d_paa_rvmat,report.bisurf_expected,report.bisurf_unique,report.bisurf_missing,report.bisurf_ambiguous,nearest_count=leafConfigs.Count,missing_nearest=missingNearest.Count,configs=configClasses.Count,single_class_leaves=candidatePatchCounts.Values.Sum(),multi=multi.Count,no_patch=noPatch.Count,report.new_patch_candidates,report.metadata_errors,report.generation}));
}

static void ReviewPatchClosure(string[] args,byte[] config) {
 var b=File.ReadAllBytes(args[3]);var c=File.ReadAllBytes(args[4]);
 Check(Hash(b)=="bc144e6945673f3d9757e8ab4416309119ae4db321371968b9c16dfbbd6fa873"&&Hash(c)=="ef20bafea91d403f95d98000ee2389ccc709d62fd87e2223945d03059a84df4b","exact prior manifests");
 using var direct=JsonDocument.Parse(b);using var model=JsonDocument.Parse(c);
 Check(direct.RootElement.GetProperty("profile_sha256").GetString()==Hash(config)&&model.RootElement.GetProperty("profile_sha256").GetString()==Hash(config),"same profile");
 var game=Path.GetFullPath(args[5]);var output=Path.GetFullPath(args[6]);
 Check(File.Exists(Path.Combine(game,"arma3_x64.exe")),"installed game");
 Check(Path.GetFileName(output)=="patch-closure-export"&&String.Equals(Path.GetDirectoryName(output),Directory.GetCurrentDirectory(),StringComparison.OrdinalIgnoreCase)&&!Directory.Exists(output)&&!File.Exists(output),"fresh own closure output");
 var graph=new SortedDictionary<string,string[]>(StringComparer.OrdinalIgnoreCase);
 var provenance=new SortedDictionary<string,string>(StringComparer.OrdinalIgnoreCase);
 void Add(string name,string[] deps,string source) {
  deps=deps.Distinct(StringComparer.OrdinalIgnoreCase).OrderBy(n=>n,StringComparer.OrdinalIgnoreCase).ToArray();
  if(graph.TryGetValue(name,out var old))Check(old.SequenceEqual(deps,StringComparer.OrdinalIgnoreCase),"conflicting declarations "+name);
  else {graph.Add(name,deps);provenance.Add(name,source);}
 }
 foreach(var k in new[]{"direct_required_addons_candidate","formerly_unresolved_declared_classes"})
  foreach(var row in direct.RootElement.GetProperty(k).EnumerateArray())Add(row.GetProperty("name").GetString()!,row.GetProperty("requiredAddons").EnumerateArray().Select(v=>v.GetString()!).ToArray(),"prior direct manifest");
 foreach(var row in model.RootElement.GetProperty("new_config_required_addons").EnumerateObject())Add(row.Name,row.Value.EnumerateArray().Select(v=>v.GetString()!).ToArray(),"prior model manifest");
 var seeds=model.RootElement.GetProperty("candidate_patch_leaf_counts").EnumerateObject().Select(x=>x.Name).OrderBy(x=>x,StringComparer.OrdinalIgnoreCase).ToArray();
 Check(seeds.Length==42&&graph.Count==70,"prior graph shape");
 // Native PBO headers only for index; read only exact candidate CfgPatches entries.
 var roots=PboFileSystem.GetArma3Paths(game).Concat(new[]{Path.Combine(game,"Tacops")}).Where(Directory.Exists).Distinct(StringComparer.OrdinalIgnoreCase).ToArray();
 var files=roots.SelectMany(r=>Directory.EnumerateFiles(r,"*.pbo",SearchOption.AllDirectories)).Distinct(StringComparer.OrdinalIgnoreCase).OrderBy(x=>x,StringComparer.OrdinalIgnoreCase).ToArray();
 Check(files.Length<=1800,"archive bound");
 var index=new Dictionary<string,List<(string archive,string entry)>>(StringComparer.OrdinalIgnoreCase);
 var headerErrors=new SortedDictionary<string,string>();var readErrors=new SortedDictionary<string,string>();var read=new HashSet<string>(StringComparer.OrdinalIgnoreCase);
 var providers=new SortedDictionary<string,List<string>>(StringComparer.OrdinalIgnoreCase);
 string? previousReceipt=null;
 if(args.Length==8) {
  var raw=File.ReadAllBytes(args[7]);
  Check(new[]{"19424ecdc684d28429d1b9c887db7a0a9bde11aec4df7f5e5c3162afb6b33f50","03cbc79d830399ef590c7f58739b48aee0a773dc17f32f5b6ea09deaa8643d96"}.Contains(Hash(raw),StringComparer.Ordinal),"exact prior closure receipt");
  previousReceipt=Hash(raw);
  using var previous=JsonDocument.Parse(raw);var prior=previous.RootElement;
  Check(prior.GetProperty("profile_sha256").GetString()==Hash(config)&&prior.GetProperty("limit_hit").GetBoolean()&&!prior.GetProperty("approved_for_generation").GetBoolean(),"partial prior review only");
  foreach(var row in prior.GetProperty("graph").EnumerateObject())Add(row.Name,row.Value.EnumerateArray().Select(v=>v.GetString()!).ToArray(),prior.GetProperty("provenance").GetProperty(row.Name).GetString()!);
  foreach(var row in prior.GetProperty("new_providers").EnumerateObject()) {
   var list=row.Value.EnumerateArray().Select(v=>v.GetString()!).ToList();providers.Add(row.Name,list);
   foreach(var loc in list)read.Add(loc);
  }
  foreach(var row in prior.GetProperty("config_errors").EnumerateObject()) {readErrors.Add(row.Name,row.Value.GetString()!);read.Add(row.Name);}
 }
 int priorReadCount=read.Count;
 string Rel(string p)=>Path.GetRelativePath(game,p).Replace('\\','/');
 void Index(string key,string rel,string entry) {
  if(!index.TryGetValue(key,out var l))index[key]=l=new();
  if(!l.Contains((rel,entry)))l.Add((rel,entry));
 }
 foreach(var f in files) {
  var rel=Rel(f);
  try {
   using var pbo=new PBO(f);
   var prefix=pbo.Prefix.TrimEnd('\\').Replace('\\','_');
   foreach(var e in pbo.Files.Where(e=>Path.GetFileName(e.FileName).Equals("config.bin",StringComparison.OrdinalIgnoreCase))) {
    var dir=Path.GetDirectoryName(e.FileName)??"";
    var key=prefix+(dir.Length==0?"":"_"+dir.Replace('\\','_'));
    Index(key,rel,e.FileName);
    if(dir.Length==0)Index("a3_"+Path.GetFileNameWithoutExtension(f),rel,e.FileName);
   }
  }catch(Exception ex){headerErrors[rel]=ex.GetType().Name;}
 }
 var seen=new HashSet<string>(StringComparer.OrdinalIgnoreCase);var missing=new SortedSet<string>(StringComparer.OrdinalIgnoreCase);
 var todo=new Queue<string>(seeds);var watch=System.Diagnostics.Stopwatch.StartNew();bool limit=false;
 while(todo.Count>0) {
  if(seen.Count>=(previousReceipt==null?300:1500)||read.Count-priorReadCount>=(previousReceipt==null?250:500)||watch.Elapsed.TotalSeconds>75){limit=true;break;}
  var n=todo.Dequeue();if(!seen.Add(n))continue;
  if(!graph.ContainsKey(n)&&index.TryGetValue(n,out var candidates)) {
   foreach(var item in candidates) {
    var loc=item.archive+"#"+item.entry;if(!read.Add(loc))continue;
    try {
     using var pbo=new PBO(Path.Combine(game,item.archive));
     var entry=pbo.Files.Single(e=>e.FileName.Equals(item.entry,StringComparison.OrdinalIgnoreCase));
     var patches=entry.ReadAsConfig()?.Root.GetClass("CfgPatches");
     foreach(var cl in patches?.Entries.OfType<ParamClass>()??Enumerable.Empty<ParamClass>()) {
      if(!providers.TryGetValue(cl.Name,out var l))providers[cl.Name]=l=new();
      l.Add(loc);
      Add(cl.Name,cl.GetArray<string>("requiredAddons")??Array.Empty<string>(),loc);
     }
    }catch(Exception ex){readErrors[loc]=ex.GetType().Name+":"+ex.Message;}
   }
  }
  if(!graph.TryGetValue(n,out var deps))missing.Add(n);
  else foreach(var dep in deps)todo.Enqueue(dep);
 }
 // Recompute actual reachability independently from all accumulated declarations.
 var reachable=new HashSet<string>(StringComparer.OrdinalIgnoreCase);var frontier=new SortedSet<string>(StringComparer.OrdinalIgnoreCase);
 var queue=new Queue<string>(seeds);
 while(queue.Count>0) {
  var n=queue.Dequeue();if(!reachable.Add(n))continue;
  if(graph.TryGetValue(n,out var deps))foreach(var dep in deps)queue.Enqueue(dep);else frontier.Add(n);
 }
 var cycles=new List<string>();var active=new HashSet<string>(StringComparer.OrdinalIgnoreCase);var done=new HashSet<string>(StringComparer.OrdinalIgnoreCase);
 void Visit(string n) {
  if(done.Contains(n))return;
  if(!active.Add(n)){cycles.Add(n);return;}
  if(graph.TryGetValue(n,out var deps))foreach(var dep in deps)Visit(dep);
  active.Remove(n);done.Add(n);
 }
 foreach(var n in seeds)Visit(n);
 var report=new{status="RECURSIVE_CFGPATCHES_REVIEW_ONLY",approved_for_generation=false,profile_sha256=Hash(config),prior_direct_sha256=Hash(b),prior_model_sha256=Hash(c),seeds,archive_headers=files.Length,header_errors=headerErrors,previous_receipt_sha256=previousReceipt,reused_config_locators=priorReadCount,new_configs_read=read.Count-priorReadCount,total_config_locators=read.Count,config_errors=readErrors,reachable=reachable.OrderBy(x=>x,StringComparer.OrdinalIgnoreCase),unresolved=frontier,cycles,limit_hit=limit,graph=graph.Where(k=>reachable.Contains(k.Key)).ToDictionary(k=>k.Key,k=>k.Value),provenance=provenance.Where(k=>reachable.Contains(k.Key)).ToDictionary(k=>k.Key,k=>k.Value),new_providers=providers,stock_character_inheritance="NOT_RUN",runtime="NOT_RUN",generation="FORBIDDEN"};
 Directory.CreateDirectory(output);
 using(var f=new FileStream(Path.Combine(output,"patch-closure-review.json"),FileMode.CreateNew))f.Write(JsonSerializer.SerializeToUtf8Bytes(report,new JsonSerializerOptions{WriteIndented=true}));
 Console.WriteLine(JsonSerializer.Serialize(new{report.status,report.archive_headers,header_errors=headerErrors.Count,report.new_configs_read,report.config_errors,reachable=reachable.Count,known=reachable.Count-frontier.Count,report.unresolved,report.cycles,report.limit_hit}));
}

static async Task BuildFixture(string[] args,Arma3Assets assets,byte[] config) {
 var manifest=File.ReadAllBytes(args[3]);
 Check(Hash(manifest)=="35465df3aec522bd5184c35a42b31c8e0796cc86816c9ab5b1873d8b72471a4a","exact candidate manifest");
 using var m=JsonDocument.Parse(manifest);
 var required=m.RootElement.GetProperty("candidate_requiredAddons").EnumerateArray().Select(e=>e.GetString()!).ToArray();
 Check(required.Length==42&&required.All(n=>System.Text.RegularExpressions.Regex.IsMatch(n,@"^A3_\w+$")),"candidate patches");
 var output=Path.GetFullPath(args[4]);Check(Path.GetFileName(output)=="fixture-export"&&Path.GetDirectoryName(output)==Directory.GetCurrentDirectory()&&!Directory.Exists(output),"fresh own fixture");
 Check(assets.BaseWorldName=="CAWorld"&&assets.Dependencies.Count==0&&assets.Materials.Definitions.Count==11,"profile contract");
 var map=new OwnFixtureMap();var writer=new OwnFixtureWriter(output);var progress=new NoProgress();
 var area=TerrainAreaUTM.CreateFromSouthWest(new CoordinateSharp.Coordinate(0.5,3.0),16,128);
 var type=typeof(Arma3Assets).Assembly.GetType("GameRealisticMap.Arma3.GameEngine.GameConfigGenerator",true)!;
 type.GetMethod("Generate")!.Invoke(Activator.CreateInstance(type,assets,writer),new object[]{map,new WorldReviewContext(),area});
 var cfg=Path.Combine(output,map.PboPrefix,"config.cpp");
 var text=File.ReadAllText(cfg);
 Check(text.Contains("requiredAddons[] = { \"A3_Map_Data\" };"),"native base-only config");
 File.WriteAllText(cfg,text.Replace("requiredAddons[] = { \"A3_Map_Data\" };","requiredAddons[] = { "+string.Join(", ",required.Select(n=>"\""+n+"\""))+" };"),new UTF8Encoding(false));
 var roads=new RoadsCompiler(progress,writer,((IArma3RegionAssets)assets).RoadTypeLibrary);
 roads.Write(map,Array.Empty<GameRealisticMap.ManMade.Roads.Road>());
 var source=new OwnFixtureImagery(assets.Materials);
 var imagery=new ImageryCompiler(assets.Materials,progress,writer);
 var tiles=await imagery.Compile(map,source);
 var grid=new ElevationGrid(128,16);grid.Fill(50);
 var wrp=new WrpCompiler(progress,writer);
 wrp.Write(map,grid,tiles,Array.Empty<EditableWrpObject>());
 Check(wrp.UsedModels.Count==0,"no placement");
 var paths=Directory.GetFiles(output,"*",SearchOption.AllDirectories).OrderBy(n=>n,StringComparer.Ordinal).ToArray();
 var report=new{status="OWN_SYNTHETIC_FIXTURE_SOURCE_EXPORTED",approved_for_generation=false,profile_sha256=Hash(config),world=map.WorldName,size=2048,grid=128,cell=16,synthetic_flat_height=50,material_strips=source.Strips,tiles=tiles.Segments.Length,required_addons=required,objects=0,files=paths.ToDictionary(p=>Path.GetRelativePath(output,p),p=>Hash(File.ReadAllBytes(p)))};
 File.WriteAllText(Path.Combine(output,"fixture-source.json"),JsonSerializer.Serialize(report,new JsonSerializerOptions{WriteIndented=true}));
 Console.WriteLine(JsonSerializer.Serialize(new{report.status,report.tiles,report.objects,count=paths.Length}));
}
sealed class OwnFixtureMap:IArma3MapConfig {
 public float SizeInMeters=>2048;public int TileSize=>256;public double Resolution=>2;public int IdMapMultiplier=>1;public string PboPrefix=>"zone80_qa_surface";public float FakeSatBlend=>0;public string WorldName=>"zone80_qa_surface";public bool UseColorCorrection=>false;
}
sealed class OwnFixtureImagery:IImagerySource {
 readonly TerrainMaterialLibrary lib;
 readonly MemoryHugeImageStorage storage=new();
 public OwnFixtureImagery(TerrainMaterialLibrary l){lib=l;}
 public object[] Strips=>lib.Definitions.Select((d,i)=>(object)new{index=i,usages=d.Usages.Select(u=>u.ToString()),rgb=new[]{d.Material.Id.R,d.Material.Id.G,d.Material.Id.B},x0=i*2048d/11,x1=(i+1)*2048d/11}).ToArray();
 async Task<HugeImage<Rgba32>> Make(bool mask){
  var huge=new HugeImage<Rgba32>(storage,mask?"fixture-mask":"fixture-sat",new Size(1024,1024));
  foreach(var part in huge.Parts){using var token=await part.AcquireAsync();var img=token.GetImageReadWrite();for(int y=0;y<part.RealRectangle.Height;y++)for(int x=0;x<part.RealRectangle.Width;x++){
   var i=Math.Min(10,(part.RealRectangle.X+x)*11/1024);var c=lib.Definitions[i].Material.Id;
   img[x,y]=mask?new Rgba32(c.R,c.G,c.B,255):new Rgba32(100,110,95,255);
  }}
  return huge;
 }
 public Task<HugeImage<Rgba32>> CreateIdMap()=>Make(true);
 public Task<HugeImage<Rgba32>> CreateSatMap()=>Make(false);
 public Task<Image> CreatePictureMap()=>Task.FromResult<Image>(new Image<Rgba32>(256,256,new Rgba32(100,110,95,255)));
 public Image CreateSatOut()=>new Image<Rgba32>(256,256,new Rgba32(100,110,95,255));
}
sealed class OwnFixtureWriter:IGameFileSystemWriter {
 readonly string root;
 public OwnFixtureWriter(string r){root=r;Directory.CreateDirectory(r);}
 string Resolve(string p){
  if(!p.StartsWith(@"zone80_qa_surface\",StringComparison.Ordinal)&&p!="zone80_qa_surface")throw new InvalidDataException("outside fixture prefix "+p);
  var f=Path.GetFullPath(Path.Combine(root,p));if(!f.StartsWith(root+Path.DirectorySeparatorChar,StringComparison.OrdinalIgnoreCase))throw new InvalidDataException("path escape");
  return f;
 }
 public void CreateDirectory(string p)=>Directory.CreateDirectory(Resolve(p));
 public Stream Create(string p){var f=Resolve(p);Directory.CreateDirectory(Path.GetDirectoryName(f)!);return new FileStream(f,FileMode.CreateNew);}
 public void WriteTextFile(string p,string text){using var s=Create(p);s.Write(Encoding.UTF8.GetBytes(text));}
 public void WritePngImage(string p,Image image){using var s=Create(p);image.SaveAsPng(s);}
 public bool FileExists(string p)=>File.Exists(Resolve(p));
 public Stream? OpenFileIfExists(string p)=>File.Exists(Resolve(p))?File.OpenRead(Resolve(p)):null;
 public IEnumerable<string> FindAll(string p)=>throw new NotSupportedException();
 public DateTime? GetLastWriteTimeUtc(string p)=>null;
 public string? GetLocationInfoForError(string p)=>null;
}
sealed class WorldReviewMap:IArma3MapConfig {
 public float SizeInMeters=>81920;public int TileSize=>512;public double Resolution=>10;public int IdMapMultiplier=>1;public string PboPrefix=>"zone80";public float FakeSatBlend=>0;public string WorldName=>"zone80";public bool UseColorCorrection=>false;
}
sealed class WorldReviewContext:IContext {
 public List<string> Reads{get;}=new();
 public T GetData<T>(IProgressScope? parentScope=null) where T:class {
  Reads.Add(typeof(T).Name);
  object value;
  if(typeof(T)==typeof(CitiesData))value=new CitiesData(new());
  else if(typeof(T)==typeof(OceanData))value=new OceanData(new(),new(),false);
  else if(typeof(T)==typeof(ElevationOutOfBoundsData))value=new ElevationOutOfBoundsData(Array.Empty<ElevationMinMax>());
  else if(typeof(T)==typeof(WeatherData))value=new WeatherData(null);
  else throw new InvalidDataException("unexpected synthetic config data access "+typeof(T).Name);
  return (T)value;
 }
 public Task<T> GetDataAsync<T>(IProgressScope? parentScope=null) where T:class=>Task.FromResult(GetData<T>(parentScope));
 public IEnumerable<T> GetOfType<T>() where T:class=>throw new NotSupportedException();
 public IHugeImageStorage HugeImageStorage=>throw new NotSupportedException();
}
sealed class IceReviewMap:IArma3MapConfig{
 public float SizeInMeters=>10240;public int TileSize=>512;public double Resolution=>10;public int IdMapMultiplier=>1;public string PboPrefix=>"zone80";public float FakeSatBlend=>0;public string WorldName=>"zone80";public bool UseColorCorrection=>false;
}
sealed class ReviewWriter:IGameFileSystemWriter{
 private readonly bool worldConfig;
 public ReviewWriter(bool worldConfig=false){this.worldConfig=worldConfig;}
 public Dictionary<string,MemoryStream> Files{get;}=new(StringComparer.OrdinalIgnoreCase);
 public void CreateDirectory(string p){if(p!=@"zone80"&&p!=@"zone80\data\gdt")throw new InvalidDataException("unexpected directory "+p);}
 public Stream Create(string p){
  if(worldConfig) {
   if(!new[]{@"zone80\config.cpp",@"zone80\mapinfos.hpp",@"zone80\names.hpp",@"zone80\ace-weather.hpp",@"zone80\clutter.hpp",@"zone80\surfaces.hpp",@"zone80\grma3-dependencies.json"}.Contains(p,StringComparer.Ordinal))throw new InvalidDataException("unexpected world config output "+p);
  }
  else if(p!=@"zone80\data\gdt\zone80_ice_co.paa"&&p!=@"zone80\data\gdt\zone80_ice_nopx.paa"&&p!=@"zone80\surfaces.hpp"&&p!=@"zone80\clutter.hpp")throw new InvalidDataException("unexpected output "+p);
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
