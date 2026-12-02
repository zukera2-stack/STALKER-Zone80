using System.Xml.Linq;
using System.Globalization;
using OsmSharp;
using OsmSharp.Tags;
using GameRealisticMap.Osm;
static void Check(bool b,string msg){if(!b)throw new Exception(msg);}
var root=new XElement("osm",new XAttribute("version","0.6"));
long id=1;
long[] Ring(double x,double y,double size){
 var a=new List<long>();
 foreach(var (dx,dy) in new[]{(0d,0d),(size,0d),(size,size),(0d,size)}){
  long i=id++;root.Add(new XElement("node",new XAttribute("id",i),new XAttribute("lon",(x+dx).ToString("R",CultureInfo.InvariantCulture)),new XAttribute("lat",(y+dy).ToString("R",CultureInfo.InvariantCulture))));a.Add(i);
 }
 a.Add(a[0]);return a.ToArray();
}
long Way(long[] nodes,params (string k,string v)[] tags){long i=id++;root.Add(new XElement("way",new XAttribute("id",i),nodes.Select(n=>new XElement("nd",new XAttribute("ref",n))),tags.Select(t=>new XElement("tag",new XAttribute("k",t.k),new XAttribute("v",t.v)))));return i;}
var outer=Way(Ring(20,50,.01));var inner=Way(Ring(20.003,50.003,.002),("natural","scrub"));
var rid=id++;root.Add(new XElement("relation",new XAttribute("id",rid),new XElement("member",new XAttribute("type","way"),new XAttribute("ref",outer),new XAttribute("role","outer")),new XElement("member",new XAttribute("type","way"),new XAttribute("ref",inner),new XAttribute("role","inner")),new XElement("tag",new XAttribute("k","type"),new XAttribute("v","multipolygon")),new XElement("tag",new XAttribute("k","natural"),new XAttribute("v","water")),new XElement("tag",new XAttribute("k","water"),new XAttribute("v","river"))));
var pond=Way(Ring(20.02,50,.001),("natural","water"));
var oxbow=Way(Ring(20.03,50,.001),("natural","water"),("water","oxbow"));
var reservoir=Way(Ring(20.04,50,.001),("natural","water"),("water","reservoir"));
var bad=Way(Ring(20.05,50,.001),("natural","water"),("military","yes"));
var marsh=Way(Ring(20.06,50,.001),("natural","wetland"),("wetland","marsh"));
var bog=Way(Ring(20.07,50,.001),("natural","wetland"),("wetland","bog"));
var filtered=XElement.Parse(AdmittedWater.Filter(OsmDataSource.CreateFromInlineXml(root.ToString(SaveOptions.DisableFormatting))));
XElement? Find(string type,long n)=>filtered.Elements(type).SingleOrDefault(e=>(long)e.Attribute("id")! == n);
string? Tag(XElement e,string k)=>e.Elements("tag").Where(t=>(string)t.Attribute("k")! == k).Select(t=>(string)t.Attribute("v")!).SingleOrDefault();
Check(Find("relation",rid)?.Elements("member").Count()==2,"relation geometry retained");Console.WriteLine("PASS river relation with scrub island");
Check(Find("way",inner)!=null&&!Find("way",inner)!.Elements("tag").Any(),"inner geometry only");Console.WriteLine("PASS island not promoted to water");
Check(Find("way",pond)!=null&&Tag(Find("way",pond)!,"natural")=="water","untyped water retained");Console.WriteLine("PASS untyped water");
Check(Find("way",oxbow)!=null&&Tag(Find("way",oxbow)!,"water")=="lake","oxbow mapped");Console.WriteLine("PASS oxbow classifier");
Check(Find("way",reservoir)!=null&&Tag(Find("way",reservoir)!,"water")=="lake","reservoir mapped");Console.WriteLine("PASS reservoir classifier");
Check(Find("way",bad)==null,"restricted root rejected");Console.WriteLine("PASS restricted root excluded");
Check(Find("way",marsh)!=null&&Find("way",bog)==null,"wetland type unchanged");Console.WriteLine("PASS existing wetland admission boundary");
Check(filtered.Descendants("member").All(m=>Find("way",(long)m.Attribute("ref")!)!=null)&&filtered.Descendants("nd").All(n=>Find("node",(long)n.Attribute("ref")!)!=null),"reference closure");Console.WriteLine("PASS reference closure");
return 0;

static class AdmittedWater {
 public static string Filter(IOsmDataSource src){
  void Need(bool b,string msg){if(!b)throw new InvalidDataException(msg);}
  var all=src.All.ToArray();var byId=all.ToDictionary(x=>(x.Type,x.Id!.Value));
  var roadClasses=new HashSet<string>{"residential","living_street","unclassified","tertiary","secondary","primary"};
  var roadKeys=new HashSet<string>{"highway","access","surface","lanes","oneway","maxspeed","source","source:date"};
  var waterKeys=new HashSet<string>{"natural","water","waterway","wetland","type","area","source","source:date","intermittent"};
  string? RootType(OsmGeo g){
   var t=g.Tags;if(t==null)return null;
   if(t.ContainsKey("highway"))return null;
   if(!t.All(x=>waterKeys.Contains(x.Key)))return null;
   if(g is Way&&(t.GetValue("waterway") is "river" or "stream")&&!t.ContainsKey("water")&&!t.ContainsKey("natural")&&!t.ContainsKey("area"))return "watercourse";
   if(t.GetValue("natural")=="wetland"&&(t.GetValue("wetland") is "swamp" or "marsh")&&!t.ContainsKey("waterway")&&!t.ContainsKey("water"))return "water_polygon";
   if(t.GetValue("natural")=="water"&&((string.IsNullOrEmpty(t.GetValue("water"))||t.GetValue("water") is "lake" or "pond" or "river" or "stream" or "oxbow" or "reservoir"))&&!t.ContainsKey("waterway"))return "water_polygon";
   return null;
  }
  bool WayOk(Way w,bool closed){
   if(w.Nodes==null||w.Nodes.Length<(closed?4:2)||(closed&&w.Nodes[0]!=w.Nodes[^1]))return false;
   foreach(var id in w.Nodes){
    if(!byId.TryGetValue((OsmGeoType.Node,id),out var n)||n is not Node node||node.Tags?.Count>0||!node.Latitude.HasValue||!node.Longitude.HasValue||!double.IsFinite(node.Latitude.Value)||!double.IsFinite(node.Longitude.Value)||Math.Abs(node.Latitude.Value)>90||Math.Abs(node.Longitude.Value)>180)return false;
   }
   return true;
  }
  bool Closure(OsmGeo g,string k){
   if(g is Way w)return WayOk(w,k=="water_polygon")&&(k=="water_polygon"||w.Nodes[0]!=w.Nodes[^1]);
   if(k!="water_polygon"||g is not Relation r||r.Tags?.GetValue("type")!="multipolygon"||r.Members==null||r.Members.Length==0)return false;
   return r.Members.All(m=>m.Type==OsmGeoType.Way&&(m.Role is "outer" or "inner")&&byId.TryGetValue((m.Type,m.Id),out var o)&&o is Way mw&&WayOk(mw,false)&&(mw.Tags==null||mw.Tags.Count==0||RootType(mw)=="water_polygon"||(m.Role=="inner"&&mw.Tags.Count==1&&mw.Tags.GetValue("natural")=="scrub")));
  }
  // Aggregate-only admission. No reconstruction of restricted or unreviewed features.
  // Never emit source IDs, coordinates, names or derived geometry.
  var candidates=all.Where(g=>g is Way||g is Relation).Where(g=>RootType(g)!=null).ToArray();
  var roots=candidates.Where(g=>Closure(g,RootType(g)!)).ToArray();
  var rootSet=roots.Select(g=>(g.Type,g.Id!.Value)).ToHashSet();
  var ways=roots.OfType<Way>().Concat(roots.OfType<Relation>().SelectMany(r=>r.Members.Select(m=>(Way)byId[(m.Type,m.Id)]))).DistinctBy(w=>w.Id).OrderBy(w=>w.Id).ToArray();
  var nodes=ways.SelectMany(w=>w.Nodes).Distinct().OrderBy(id=>id).Select(id=>(Node)byId[(OsmGeoType.Node,id)]).ToArray();
  XElement Elem(OsmGeo g){
   var e=new XElement(g.Type.ToString().ToLowerInvariant(),new XAttribute("id",g.Id!.Value),new XAttribute("version",1));
   if(g is Node n)e.Add(new XAttribute("lat",n.Latitude!.Value.ToString("R",CultureInfo.InvariantCulture)),new XAttribute("lon",n.Longitude!.Value.ToString("R",CultureInfo.InvariantCulture)));
   if(g is Way w)foreach(var id in w.Nodes)e.Add(new XElement("nd",new XAttribute("ref",id)));
   if(g is Relation r)foreach(var m in r.Members)e.Add(new XElement("member",new XAttribute("type","way"),new XAttribute("ref",m.Id),new XAttribute("role",m.Role)));
   if(rootSet.Contains((g.Type,g.Id.Value))&&g.Tags!=null)foreach(var t in g.Tags.Where(t=>t.Key is "highway" or "access" or "natural" or "water" or "waterway" or "wetland" or "type" or "area"))e.Add(new XElement("tag",new XAttribute("k",t.Key),new XAttribute("v",t.Key=="water"&&(t.Value is "oxbow" or "reservoir")?"lake":t.Value)));
   return e;
  }
  var xml=new XElement("osm",new XAttribute("version","0.6"),nodes.Select(Elem),ways.Select(Elem),roots.OfType<Relation>().OrderBy(r=>r.Id).Select(Elem)).ToString(SaveOptions.DisableFormatting);
  var filtered=OsmDataSource.CreateFromInlineXml(xml);
  Need(filtered.Nodes.Count()==nodes.Length&&filtered.Ways.Count()==ways.Length&&filtered.Relations.Count()==roots.OfType<Relation>().Count(),"filtered topology");
  Need(filtered.All.All(o=>o.Tags==null||o.Tags.All(t=>t.Key is "highway" or "access" or "natural" or "water" or "waterway" or "wetland" or "type" or "area")),"tag scope");

  Need(roots.Length>0&&roots.All(r=>RootType(r)!="public_road"),"water-only scope");
  return xml;
 }
 public static string Merge(string first,string second){
  var entities=XElement.Parse(first).Elements().Concat(XElement.Parse(second).Elements());
  var result=new List<XElement>();
  foreach(var group in entities.GroupBy(e=>(e.Name.LocalName,Id:(long)e.Attribute("id")!)).OrderBy(g=>g.Key.LocalName=="node"?0:g.Key.LocalName=="way"?1:2).ThenBy(g=>g.Key.Id)){
   var merged=new XElement(group.First());
   var tags=new Dictionary<string,string>(StringComparer.Ordinal);
   foreach(var e in group){
    var a=new XElement(merged);a.Elements("tag").Remove();
    var b=new XElement(e);b.Elements("tag").Remove();
    if(!XNode.DeepEquals(a,b))throw new InvalidDataException("source topology disagreement");
    foreach(var t in e.Elements("tag")){
     string k=(string)t.Attribute("k")!,v=(string)t.Attribute("v")!;
     if(tags.TryGetValue(k,out var old)&&old!=v)throw new InvalidDataException("source tag conflict");
     tags[k]=v;
    }
   }
   merged.Elements("tag").Remove();
   foreach(var t in tags.OrderBy(t=>t.Key,StringComparer.Ordinal))merged.Add(new XElement("tag",new XAttribute("k",t.Key),new XAttribute("v",t.Value)));
   result.Add(merged);
  }
  return new XElement("osm",new XAttribute("version","0.6"),result).ToString(SaveOptions.DisableFormatting);
 }
}
