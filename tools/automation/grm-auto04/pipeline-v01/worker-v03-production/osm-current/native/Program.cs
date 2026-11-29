using System.Security.Cryptography;
using System.Text.Json;
using CoordinateSharp;
using GameRealisticMap;
using GameRealisticMap.Geometries;
using GameRealisticMap.Osm;
using GeoAPI.Geometries;
using OsmSharp;
using OsmSharp.Tags;

static string Hash(string p)=>Convert.ToHexString(SHA256.HashData(File.ReadAllBytes(p))).ToLowerInvariant();
static void Need(bool b,string msg){if(!b)throw new InvalidDataException(msg);}
const string RawSha="9a2dadfff721dc236d48ded1a88a569aeec1e69ae8775f29a6def3ccd0221db3";
Need(args.Length==2,"source and fresh output");
var input=Path.GetFullPath(args[0]);var output=Path.GetFullPath(args[1]);
Need(Path.GetFileName(input)=="source-quarantine.osm.pbf"&&new FileInfo(input).Length==837988&&Hash(input)==RawSha&&!Directory.Exists(output),"source/output identity");
Need(Hash(typeof(OsmDataSource).Assembly.Location)=="f67cfc494ceb636294e93246471518ab2cdceb8effd46322c0065c574d70bd4e","GRM pin");
var src=OsmDataSource.CreateFromFile(input);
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
var geometry=new List<object>();var stats=new SortedDictionary<string,int>(StringComparer.Ordinal);
int candidates=0,held=0,empty=0;var errors=new SortedDictionary<string,int>();
foreach(var o in all.Where(x=>x is Way||x is Relation).OrderBy(x=>x.Type).ThenBy(x=>x.Id)){
 var cat=Category(o);if(cat==null)continue;candidates++;
 if(!Closure(o,cat)){held++;continue;}
 try{
  var polys=src.Interpret(o).Where(geo=>geo.OgcGeometryType is OgcGeometryType.Polygon or OgcGeometryType.MultiPolygon || (o is Way && geo is ILineString ln && ln.IsClosed && ln.NumPoints>=4))
   .SelectMany(geo=>TerrainPolygon.FromGeometry(geo,area.LatLngToTerrainPoint))
   .SelectMany(poly=>poly.ClippedBy(area.TerrainBounds)).ToArray();
  if(polys.Length==0){empty++;continue;}
  bool ValidRing(IEnumerable<TerrainPoint> ring)=>ring.All(p=>float.IsFinite(p.X)&&float.IsFinite(p.Y)&&p.X>=-0.01f&&p.Y>=-0.01f&&p.X<=10240.01f&&p.Y<=10240.01f);
  if(polys.Any(p=>p.Area<=0||!double.IsFinite(p.Area)||!p.AsPolygon.IsValid||!ValidRing(p.Shell)||p.Holes.Any(h=>!ValidRing(h)))){held++;continue;}
  foreach(var poly in polys){
   geometry.Add(new{category=cat,source_type=o.Type.ToString(),source_id=o.Id!.Value,shell=poly.Shell.Select(p=>new[]{p.X,p.Y}),holes=poly.Holes.Select(h=>h.Select(p=>new[]{p.X,p.Y}))});
   stats[cat]=stats.GetValueOrDefault(cat)+1;
  }
 }catch(Exception ex) when(ex is ArgumentException or InvalidOperationException || ex.GetType().Name=="TopologyException"){
  held++;var key=ex.GetType().Name;errors[key]=errors.GetValueOrDefault(key)+1;
 }
}
Need(geometry.Count>0&&geometry.Count<=100000&&Hash(input)==RawSha,"native natural coverage/source changed");
Directory.CreateDirectory(output);
var target=Path.Combine(output,"natural-cover-candidate.json");
File.WriteAllText(target,JsonSerializer.Serialize(new{schema=1,sector="S04_03",crs="tile-local metres / EPSG:32635",status="CANDIDATE_PRE_PRIORITY",features=geometry}));
var result=new{status="PASS_NATIVE_NATURAL_GEOMETRY_CANDIDATE",source_sha256=RawSha,source_nodes=all.Count(x=>x is Node),source_ways=all.Count(x=>x is Way),source_relations=all.Count(x=>x is Relation),candidates,held,empty,polygon_count=geometry.Count,by_category=stats,errors,geometry_sha256=Hash(target),placement=false,full_surface_mask=false};
File.WriteAllText(Path.Combine(output,"result.json"),JsonSerializer.Serialize(result));Console.WriteLine(JsonSerializer.Serialize(result));