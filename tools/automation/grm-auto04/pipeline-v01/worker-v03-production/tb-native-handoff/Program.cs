using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Globalization;
using System.Diagnostics.CodeAnalysis;
using GameRealisticMap;
using GameRealisticMap.Arma3;
using GameRealisticMap.Arma3.TerrainBuilder;
using GameRealisticMap.Arma3.Assets;
using GameRealisticMap.Arma3.GameEngine;
using GameRealisticMap.Arma3.IO;
using GameRealisticMap.ElevationModel;
using Pmad.Cartography;
using Pmad.Cartography.DataCells.FileFormats;
using Pmad.ProgressTracking;
using SixLabors.ImageSharp;
static void Need(bool b,string msg){if(!b)throw new InvalidDataException(msg);}
static string Hash(byte[] b)=>Convert.ToHexString(SHA256.HashData(b)).ToLowerInvariant();
CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
CultureInfo.CurrentUICulture=CultureInfo.InvariantCulture;
Need(args.Length==4,"handoff, modelinfo, fresh output, exact expected pair height SHA");
var input=Path.GetFullPath(args[0]);var output=Path.GetFullPath(args[2]);
Need(Path.GetFileName(input)=="S04_03_v04_handoff"&&Path.GetFileName(output)=="prepared"&&!Directory.Exists(output),"fresh sector output");
var config=File.ReadAllBytes(Path.Combine(input,"Zone80_v04.grma3a"));
var cache=File.ReadAllBytes(args[1]);
Need(Hash(config)=="227bc137747c6bd233e2e70b37d11f2c01e4a9ba93364bce7978fee3b5b0a179"&&Hash(cache)=="1177ec6d4618f198bd40f79880d3434ecbd7e0b8414881e23159c3e2a4cd9e94","exact profile and model cache");
Need(Hash(File.ReadAllBytes(typeof(Arma3Assets).Assembly.Location))=="2d1ba0763c13ce2cae50aaa329858045cb01dfd62efe3db49d97541eeb178329","native assembly pin");
var resolver=new ReviewModels(JsonSerializer.Deserialize<List<ModelInfo>>(cache)!);
var assets=JsonSerializer.Deserialize<Arma3Assets>(config,Arma3Assets.CreateJsonSerializerOptions(resolver,false))!;
Need(assets.Materials.Definitions.Count==11&&resolver.Seen.Count==163&&assets.BaseWorldName=="CAWorld"&&assets.Dependencies.Count==0,"profile contract");
var bytes=File.ReadAllBytes(Path.Combine(input,"game-height.f32"));
Need(bytes.Length==512*512*4&&Hash(bytes)==args[3]&&args[3]=="6928049d2584f64e8cf9f603111b02eba92277a689192b0dac1367d85d5deeea","exact paired height");
var map=new WorldReviewMap();var writer=new SectorWriter(output);var progress=new NoProgress();
var type=typeof(Arma3Assets).Assembly.GetType("GameRealisticMap.Arma3.TerrainBuilder.LayersCfgGenerator",true)!;
type.GetMethod("WriteLayersCfg")!.Invoke(Activator.CreateInstance(type,assets.Materials,progress,writer),new object[]{map});
var grid=new ElevationGrid(512,20);
for(int y=0;y<512;y++)for(int x=0;x<512;x++){float v=BitConverter.ToSingle(bytes,4*(y*512+x));Need(float.IsFinite(v),"finite height");grid[x,y]=v;}
var cell=grid.ToDataCell(new Coordinates(30720,240960));
using(var wr=new StreamWriter(new FileStream(Path.Combine(output,"elevation.asc"),FileMode.CreateNew),new UTF8Encoding(false)))
using(var report=progress.CreatePercent("Elevation.AscFile"))EsriAsciiHelper.SaveDataCell(wr,cell,"-9999",report);
var result=new{status="NATIVE_TB_MATERIAL_AND_ASC_EXPORT",world_size_m=81920,sector_size_m=10240,sector_offset_m=new[]{40960,30720},mapframe_origin_m=new[]{200000,0},sector_origin_m=new[]{240960,30720},texture_layer_m=map.SizeInMeters/WrpCompiler.LandRange(map.SizeInMeters),texture_scale=ImageryCompiler.GetTextureScale(map,assets.Materials),materials=assets.Materials.Definitions.Count,profile_sha256=Hash(config),game_height_sha256=Hash(bytes),placement=false,wrp=false};
Console.WriteLine(JsonSerializer.Serialize(result));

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
sealed class SectorWriter:IGameFileSystemWriter {
 readonly string root;
 public SectorWriter(string r){root=r;Directory.CreateDirectory(r);}
 string Resolve(string p){
  if(!p.StartsWith(@"zone80\",StringComparison.Ordinal)&&p!="zone80")throw new InvalidDataException("outside fixture prefix "+p);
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
