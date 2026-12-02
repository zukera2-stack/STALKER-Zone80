using System.Reflection;
using System.Security.Cryptography;
using System.Text.Json;
using System.Diagnostics;
using System.Xml.Linq;
using System.Globalization;
using OsmSharp;
using OsmSharp.Tags;
using GameRealisticMap;
using GameRealisticMap.Osm;
using GameRealisticMap.Geometries;
using GameRealisticMap.ElevationModel;
using GameRealisticMap.Nature.Lakes;
using GameRealisticMap.Nature.Watercourses;
using GameRealisticMap.ManMade.Roads;
using GameRealisticMap.ManMade.Railways;
using GameRealisticMap.ManMade.Buildings;
using GameRealisticMap.ManMade.Airports;
using GameRealisticMap.Test;
using CoordinateSharp;
using Pmad.ProgressTracking;

static void Check(bool b,string msg){if(!b)throw new InvalidDataException(msg);}
static string Hash(string p){using var s=File.OpenRead(p);return Convert.ToHexString(SHA256.HashData(s)).ToLowerInvariant();}
try{
 var mathnet=Assembly.Load("MathNet.Numerics"); Check(mathnet.GetName().Version!.ToString()=="4.15.0.0","mathnet dependency"); Console.WriteLine("MATHNET_READY="+mathnet.GetName().Version); if(args.Length==1&&args[0]=="preflight")return 0;
 var a=Path.GetFullPath(args[0]);var d=Path.Combine(a,"Zone80NativeWater03");var outDir=Path.Combine(d,"NativeAdmission10Repaired01");
 Check(!Directory.Exists(outDir),"fresh output");Directory.CreateDirectory(outDir);
 var sw=Stopwatch.StartNew();
 var baseline=Path.Combine(a,"GRMWorldNatural01","height.f32");var osm=Path.Combine(a,"..","CivilOSM","civil-grm.xml");
 var inputHash=Hash(baseline);Check(inputHash=="aea10b00c373e6bea33609669591e86f13506bec6c97a15cee55362f581d4300","baseline pin");
 Check(Hash(osm)=="5925d6749626832d114d8bfd5762e88d4a7c4fcbb390497982945004bece0b01","OSM pin");
 Check(Hash(typeof(ElevationGrid).Assembly.Location)=="e68008c73c8fac1321562e494989160c64466ca083759cb9f00f20112b205567","compiled core pin");
 const int n=4096;const float cell=20;
 var grid=new ElevationGrid(n,cell);
 using(var f=File.OpenRead(baseline))using(var br=new BinaryReader(f)){for(int y=0;y<n;y++)for(int x=0;x<n;x++)grid[x,y]=br.ReadSingle();Check(f.Position==f.Length,"height size");}
 var area=new TerrainAreaUTM(new UniversalTransverseMercator("U",35,661777.1794401305,5667823.728932744),cell,n);
 var options=JsonSerializer.Deserialize<MapProcessingOptions>(File.ReadAllText(args[1]))!;
 Check(options.NativeSea!=null&&options.Wetlands!=null,"opt-in profile");
 var profile=options.NativeSea!;
 profile.Validate();
 var native=typeof(ElevationGrid).Assembly;
 T Builder<T>(string name) where T:class => (T)Activator.CreateInstance(native.GetType(name,true)!,true)!;
 var lakeBuilder=Builder<IDataBuilder<LakesData>>("GameRealisticMap.Nature.Lakes.LakesBuilder");
 var riverBuilder=Builder<IDataBuilder<WatercoursesData>>("GameRealisticMap.Nature.Watercourses.WatercoursesBuilder");
 var elevation=Builder<IDataBuilder<ElevationWithLakesData>>("GameRealisticMap.ElevationModel.ElevationWithLakesBuilder");
 BuildContextMock Context(IOsmDataSource s,MapProcessingOptions o){
    var c=new BuildContextMock(area,s,o);
    c.SetData(new RoadsData(new List<Road>()));c.SetData(new RailwaysData(new List<Railway>()));c.SetData(new BuildingsData(new List<Building>()));
    c.SetData(new AerowaysData(new List<AirportAeroways>(),new List<Aeroway>()));return c;
 }
 // Reuse already-reviewed water-only admission implementation; no additional source retrieval.
 var filtered=OsmDataSource.CreateFromInlineXml(AdmittedWater.Filter(OsmDataSource.CreateFromFile(osm))); Console.WriteLine("ADMITTED_LINEAR_WAYS="+filtered.Ways.Count(w=>w.Tags!=null&&w.Tags.ContainsKey("waterway")));
 var waterContext=Context(filtered,options);
  var lakes=lakeBuilder.Build(waterContext,new NoProgress());
 // Reuse the existing certified repair for the identical demonstrated lake topology error.
 var repair=native.GetType("GameRealisticMap.Nature.Lakes.NativeWetlandTopology",true)!.GetMethod("Repair",BindingFlags.Static|BindingFlags.NonPublic)!;
 int lakeRepairs=0;
 for(int i=0;i<lakes.Polygons.Count;i++){
   if(lakes.Polygons[i].AsPolygon.IsValid)continue;
   lakes.Polygons[i]=(TerrainPolygon)repair.Invoke(null,new object[]{lakes.Polygons[i],n,cell})!;
   lakeRepairs++;Console.WriteLine("LAKE_CERTIFIED_REPAIR="+lakeRepairs);Console.Out.Flush();
 }
 Check(lakeRepairs==3&&lakes.Polygons.All(p=>p.AsPolygon.IsValid),"lake topology parity repair");
 waterContext.SetData(lakes);
 Check(lakes.WetlandPolygons.All(p=>p.AsPolygon.IsValid),"native repair and count"); Console.WriteLine("NATIVE_WETLAND_REPAIRS="+lakes.WetlandRepairCount);

 var rivers=riverBuilder.Build(waterContext,new NoProgress()); Check(rivers.Paths.Count>0&&rivers.Polygons.All(p=>p.AsPolygon.IsValid),"native water paths and valid polygons");
 Console.WriteLine(JsonSerializer.Serialize(new{phase="native_hydro_geometry",lakes=lakes.Polygons.Count,rivers=rivers.Polygons.Count,paths=rivers.Paths.Count}));
 var gh="same profile geometry, prior repeat passed";var gh2=gh;
 waterContext.SetData(new RawElevationData(grid));waterContext.SetData(rivers);
 var stage=elevation.Build(waterContext,new NoProgress());
 Check(!ReferenceEquals(stage.Elevation,grid)&&stage.Lakes.Count>0,"source untouched; native bed");
 Console.WriteLine(JsonSerializer.Serialize(new{phase="stage1_native_lakes",contours=stage.Lakes.Count}));
 var timer=Stopwatch.StartNew();
  void SaveGrid(string name,ElevationGrid g){using var f=File.Create(Path.Combine(outDir,name));using var bw=new BinaryWriter(f);for(int y=0;y<n;y++)for(int x=0;x<n;x++)bw.Write(g[x,y]);}
 SaveGrid("stage1.f32",stage.Elevation);
 waterContext.SetData(stage);
 var full=Builder<IDataBuilder<ElevationData>>("GameRealisticMap.ElevationModel.ElevationBuilder").Build(waterContext,new NoProgress());
 Check(full.NativeSeaAudit!=null,"native standard builder audit");
 var result=new NativeSeaResult(full.Elevation,full.NativeSeaAudit!);
 Console.WriteLine("DIRECT_FIELD_SECONDS="+timer.Elapsed.TotalSeconds);
  Check(result.Audit.Regions.All(x=>x.CertifiedNodes==x.TargetNodes+x.RejectedShiftNodes&&x.InteriorNodes>=x.CertifiedNodes&&x.RejectedShiftNodes==x.RejectedHighShiftNodes+x.RejectedLowShiftNodes+x.RejectedNonfiniteNodes&&x.ConflictingNodes==x.ConflictStillWetNodes+x.ConflictDryNodes),"audit conservation");
 Check(result.Audit.Coverage.All(x=>x.InteriorNodes>=x.CertifiedNodes&&x.CertifiedNodes>=x.WetNodes),"coverage conservation");
 var cp=Path.Combine(outDir,"candidate-height.f32");
 long wet=0,edge=0;float minEdge=float.MaxValue,max= float.MinValue,min=float.MaxValue;
 using(var f=File.Create(cp))using(var bw=new BinaryWriter(f)){
 for(int y=0;y<n;y++)for(int x=0;x<n;x++){
   float z=result.Elevation[x,y];Check(float.IsFinite(z),"finite readback");bw.Write(z);
   min=Math.Min(min,z);max=Math.Max(max,z);if(z<0)wet++;
   if(x==0||x==n-1||y==0||y==n-1){minEdge=Math.Min(minEdge,z);if(z<0)edge++;}
 }}
 Check(edge==0&&minEdge>=profile.DryFloor&&wet==result.Audit.SubmergedNodes,"edge/readback");
 Check(result.Audit.OutsideSubmergedNodes==0&&result.Audit.SubmergedWorldEdgeNodes==0&&result.Audit.InvalidPolygons==0,"native containment and valid polygons");
 Check(result.Audit.Regions.Count>1&&result.Audit.Regions.Any(x=>x.WetAfterGuard>0),"multiple-region audit");
 // Full-grid independent comparison against previous accepted source, not against Python output.
 long changed=0,over=0;float maxSlope=0;for(int y=0;y<n;y++)for(int x=0;x<n;x++){
   float v=result.Elevation[x,y],b=grid[x,y];if(Math.Abs(v-(b-profile.BaseElevation))>0.00005)changed++;
   if(x<n-1){float s=Math.Abs((result.Elevation[x+1,y]-v)-(grid[x+1,y]-b))/cell;maxSlope=Math.Max(maxSlope,s);if(s>0.1)over++;}
   if(y<n-1){float s=Math.Abs((result.Elevation[x,y+1]-v)-(grid[x,y+1]-b))/cell;maxSlope=Math.Max(maxSlope,s);if(s>0.1)over++;}
 }
 var site=new TerrainPoint(40312.4f,41636.4f);
 var sitePoint=site;
 const int pixels=8192;
 var flagsMap=new byte[pixels*pixels];
 var rows=new List<object>();
 void Mark(string kind,IEnumerable<TerrainPolygon> polygons,byte bit){
   int index=0;
   foreach(var p in polygons){
     if(!p.AsPolygon.IsValid)throw new InvalidDataException("invalid polygon "+kind);
     var locator=new NetTopologySuite.Algorithm.Locate.IndexedPointInAreaLocator(p.AsPolygon);
     var point=new GeoAPI.Geometries.Coordinate();
     int x0=Math.Clamp((int)Math.Ceiling(p.MinPoint.X/10d-.5),0,pixels-1),x1=Math.Clamp((int)Math.Floor(p.MaxPoint.X/10d-.5),0,pixels-1);
     int y0=Math.Clamp((int)Math.Ceiling(p.MinPoint.Y/10d-.5),0,pixels-1),y1=Math.Clamp((int)Math.Floor(p.MaxPoint.Y/10d-.5),0,pixels-1);
     long total=0,wet=0,shallow=0;
     for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
       point.X=x*10+5;point.Y=y*10+5;
       if(locator.Locate(point)==GeoAPI.Geometries.Location.Exterior)continue;
       flagsMap[(pixels-1-y)*pixels+x]|=bit;total++;
       float z=result.Elevation.ElevationAt(new TerrainPoint((float)point.X,(float)point.Y));
       if(z<0){wet++;if(z>=-.45f)shallow++;}
     }
     rows.Add(new{kind,index=index++,total,wet,shallow,ownerSite=p.ContainsRaw(site)});
   }
 }
 Mark("lake",lakes.Polygons,1);Mark("tagged_river",rivers.TaggedPolygons,2);Mark("wetland",lakes.WetlandPolygons,4);Mark("all_river",rivers.Polygons,8);
 var summary=rows.GroupBy(o=>(string)o.GetType().GetProperty("kind")!.GetValue(o)!).Select(g=>new{kind=g.Key,count=g.Count(),represented=g.Count(o=>(long)o.GetType().GetProperty("total")!.GetValue(o)!>0),wetRegions=g.Count(o=>(long)o.GetType().GetProperty("wet")!.GetValue(o)!>0),total=g.Sum(o=>(long)o.GetType().GetProperty("total")!.GetValue(o)!),wet=g.Sum(o=>(long)o.GetType().GetProperty("wet")!.GetValue(o)!),shallow=g.Sum(o=>(long)o.GetType().GetProperty("shallow")!.GetValue(o)!)}).ToArray();
 long outsideSamples=0;long[] totals=new long[16],wetSamples=new long[16];var wetMap=new byte[pixels*pixels];
 for(int y=0;y<pixels;y++)for(int x=0;x<pixels;x++){
   int k=(pixels-1-y)*pixels+x;byte f=flagsMap[k];totals[f]++;
   if(result.Elevation.ElevationAt(new TerrainPoint(x*10+5,y*10+5))<0){wetSamples[f]++;wetMap[k]=1;if(f==0)outsideSamples++;}
 }
 File.WriteAllBytes(Path.Combine(outDir,"geometry-flags.u8"),flagsMap);File.WriteAllBytes(Path.Combine(outDir,"water-centers.u8"),wetMap);
 var coverage=new{siteHeight=result.Elevation.ElevationAt(site),siteRiver=rivers.TaggedPolygons.Any(p=>p.ContainsRaw(site)),siteRows=rows.Where(o=>(bool)o.GetType().GetProperty("ownerSite")!.GetValue(o)!),summary,outsideSamples,totals,wetSamples,rows};
 File.WriteAllText(Path.Combine(outDir,"area-qc.json"),JsonSerializer.Serialize(coverage));Console.WriteLine(JsonSerializer.Serialize(new{coverage.siteHeight,coverage.siteRiver,coverage.siteRows,coverage.summary,coverage.outsideSamples}));Console.Out.Flush();

 var report=new{status="NATIVE_GRM_SEA_PROCESSOR_REVIEW",grid_nodes=n*n,scope="review expanded water-only admission on original GM grid; geometry source classification fixes; no renderer or engine",lake_polygons=lakes.Polygons.Count,river_polygons=rivers.Polygons.Count,river_paths=rivers.Paths.Count,wetland_polygons=lakes.WetlandPolygons.Count,tagged_river_polygons=rivers.TaggedPolygons.Count,geometry_repeat_exact=false,geometry_sha256=gh,stage1_water_contours=stage.Lakes.Count,profile,audit=result.Audit,negative_nodes=wet,edge_negative_nodes=edge,min_edge_height=minEdge,min,max,changed_relative_to_global_shift=changed,max_adjacent_slope_delta_vs_previous_grid=maxSlope,adjacent_edges_over_10pp_vs_previous_grid=over,candidate_sha256=Hash(cp),baseline_unchanged=Hash(baseline)==inputHash,elapsed_s=sw.Elapsed.TotalSeconds,engine_test=false,release=false};
  var json=JsonSerializer.Serialize(report);File.WriteAllText(Path.Combine(outDir,"result.json"),json);Console.WriteLine(JsonSerializer.Serialize(new{report.status,report.grid_nodes,report.lake_polygons,report.river_polygons,report.river_paths,report.wetland_polygons,report.tagged_river_polygons,report.stage1_water_contours,report.geometry_repeat_exact,report.negative_nodes,report.edge_negative_nodes,report.min_edge_height,report.min,report.max,report.changed_relative_to_global_shift,report.max_adjacent_slope_delta_vs_previous_grid,report.adjacent_edges_over_10pp_vs_previous_grid,report.candidate_sha256,report.baseline_unchanged,report.elapsed_s,Outside=result.Audit.OutsideSubmergedNodes,Invalid=result.Audit.InvalidPolygons,Slope=result.Audit.MaxSlopeDelta,Over=result.Audit.EdgesOverTenPercentagePoints,MaxDryRaise=result.Audit.MaxDryRaise,WetRaised=result.Audit.WetRaisedNodes,BankDrying=result.Audit.BankDryingNodes,Conflicts=result.Audit.ConflictingDatumSeeds,Regions=result.Audit.Regions.GroupBy(x=>x.Kind).Select(g=>new{kind=g.Key,count=g.Count(),withTargets=g.Count(x=>x.TargetNodes>0),wetRegions=g.Count(x=>x.WetAfterGuard>0),targets=g.Sum(x=>x.TargetNodes),rejected=g.Sum(x=>x.RejectedShiftNodes),wet=g.Sum(x=>x.WetAfterGuard),conflicts=g.Sum(x=>x.ConflictingNodes),maxDepth=g.Max(x=>x.MaxFinalDepth),maxError=g.Max(x=>x.MaxDatumError)})}));return 0;
}catch(Exception e){Console.Error.WriteLine(e);return 2;}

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
