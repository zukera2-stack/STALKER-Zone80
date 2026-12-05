using System.Security.Cryptography;
using System.Text.Json;
using BIS.PBO;
static void Check(bool b,string m){if(!b)throw new InvalidDataException(m);}
static string Hash(Stream f)=>Convert.ToHexString(SHA256.HashData(f)).ToLowerInvariant();
static string FH(string p){using var f=File.OpenRead(p);return Hash(f);}
var root=args[0];var stage=Path.Combine(root,"stage");var output=Path.Combine(root,"@Duckweed","addons","zone80_duckweed.pbo");
var files=Directory.GetFiles(stage,"*",SearchOption.AllDirectories).ToDictionary(p=>Path.GetRelativePath(stage,p),p=>p,StringComparer.OrdinalIgnoreCase);
Check(files.Count==8,"entry count");Check(!File.Exists(output),"fresh output");
Directory.CreateDirectory(Path.GetDirectoryName(output)!);
using(var pbo=new PBO()){
 pbo.PropertiesPairs.Add(new KeyValuePair<string,string>("prefix",@"z\zone80_duckweed"));
 foreach(var e in files.OrderBy(k=>k.Key,StringComparer.OrdinalIgnoreCase))pbo.Files.Add(new PBOFileToAdd(new FileInfo(e.Value),e.Key));
 pbo.SaveTo(output);
}
using(var pbo=new PBO(output)){
 Check(pbo.Prefix==@"z\zone80_duckweed"&&pbo.Files.Count==8,"prefix/count");
 foreach(var e in pbo.Files){using var f=e.OpenRead();Check(Hash(f)==FH(files[e.FileName]),"entry hash "+e.FileName);}
 Check(pbo.GetRootConfig()?.Root.GetClass("CfgPatches")?.GetClass("Z80_Duckweed")?.GetArray<string>("requiredAddons")?.SequenceEqual(new[]{"A3_Data_F"})==true,"dependency");
}
var report=new{status="PBO_READBACK_PASS",entries=files.Count,sha256=FH(output),bytes=new FileInfo(output).Length,models="MLOD preview only",files=files.ToDictionary(k=>k.Key,k=>FH(k.Value))};
File.WriteAllText(Path.Combine(root,"package-result.json"),JsonSerializer.Serialize(report));Console.WriteLine(JsonSerializer.Serialize(report));
