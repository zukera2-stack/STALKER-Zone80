"""Modern civilian OSM source and native natural-cover candidate; existing Worker."""
import json, math, sys, re, subprocess, datetime, collections, hashlib
from pathlib import Path
import production_resume as worker
import stage2_run as stage2
import stage1_run as stage1
import source_cache_run as cache
import pipeline_gate as g
ROOT=worker.ROOT
D=ROOT/"osm-current"
RAW="9a2dadfff721dc236d48ded1a88a569aeec1e69ae8775f29a6def3ccd0221db3"
PINS={
 "service-status.json":"f4b1ade7c7681a12051c063c34ccc5c21dc6756f62049b2a51e24e49283d2fa3",
 "request.json":"83e83a871d0a3bf795b27187385aae592c1d75a26e6a77c74a9d6f4ab1aa24cc",
 "progress-1.json":"85f2856a711896b420f5ec9b49ac8d1230866ba9ca7bd4c00da077bd2e0a70a5",
 "source-quarantine.osm.pbf":RAW,
 "native/Program.cs":"51e2f50e04d92e68aa092e45c2a7384ed0f75513387b701c9d4a8d98dee10ad4",
 "native/bin/Debug/net11.0/NativeCover.dll":"98aea88fe5aa1b128cd9b306a6a9a5de0d07bc62230ded5df99b1368f71c58a1",
 "candidate-r2/result.json":"dcdeaa2187fc0ff4cf1f95f17ed83859d7e1b94ca605b4ca1f279511eca3c8f2",
 "candidate-r2/natural-cover-candidate.json":"4200a6cc0153140d298f2c1a012e38634e00ba2f617b480be23b8fbb41ca83aa"}
def need(ok,msg):worker.need(ok,msg)
def ring_area(ring):
    need(isinstance(ring,list) and len(ring)>=4 and ring[0]==ring[-1],"closed ring")
    need(all(isinstance(p,list) and len(p)==2 and all(type(v) in (float,int) and math.isfinite(v) and -0.01<=v<=10240.01 for v in p) for p in ring),"local coordinates")
    a=abs(math.fsum(p[0]*q[1]-p[1]*q[0] for p,q in zip(ring,ring[1:])))/2
    need(a>0,"degenerate ring")
    return a
def verify():
    for rel,sha in PINS.items():need(g.hashed(D/rel)==sha,"source/candidate changed "+rel)
    need(g.hashed(D/"native/runtime-pins.json")=="5446b6844e60ce2f5ff25a9b06a4faa4b27151c68e643bb1523835da3fd596af" and g.tree(D/"native/bin/Debug/net11.0")==g.load(D/"native/runtime-pins.json"),"native runtime identity")
    job=g.load(D/"progress-1.json")
    need(job["Complete"] is True and job["SizeBytes"]==837988 and (D/"source-quarantine.osm.pbf").stat().st_size==837988,"provider receipt")
    need(job["Timestamp"]=="2026-11-29T16:54:51Z","source date")
    need(g.load(D/"request.json")["RegionType"]=="bbox","request")
    result=g.load(D/"candidate-r2/result.json")
    v=g.load(D/"candidate-r2/natural-cover-candidate.json")
    need(sum(result[k] for k in ("source_nodes","source_ways","source_relations"))==job["ElemsTotal"],"provider native element count")
    need(result["status"]=="PASS_NATIVE_NATURAL_GEOMETRY_CANDIDATE" and result["source_sha256"]==RAW and result["geometry_sha256"]==PINS["candidate-r2/natural-cover-candidate.json"],"native receipt")
    need(v["status"]=="CANDIDATE_PRE_PRIORITY" and v["sector"]=="S04_03" and v["crs"]=="tile-local metres / EPSG:32635","geometry contract")
    counts=collections.Counter();area=collections.defaultdict(float);vertices=0;seen=set()
    for f in v["features"]:
        need(set(f)=={"category","source_type","source_id","shell","holes"},"derived keys")
        k=f["category"]
        need(k in {"forest","scrub","grass","meadow","farmland","orchard","vineyard","heath","sand","rock","scree","wetland"} and f["source_type"] in {"Way","Relation"} and type(f["source_id"]) is int and f["source_id"]>0,"natural-only feature")
        key=json.dumps(f,sort_keys=True,separators=(",",":"),allow_nan=False);need(key not in seen,"duplicate exact record");seen.add(key)
        a=ring_area(f["shell"])-math.fsum(ring_area(h) for h in f["holes"])
        need(a>0 and a<=10240.01**2,"polygon net area")
        counts[k]+=1;area[k]+=a;vertices+=len(f["shell"])+sum(len(h) for h in f["holes"])
    need(dict(counts)==result["by_category"] and len(v["features"])==result["polygon_count"]==197,"independent polygon count")
    return {"source_snapshot":job["Timestamp"],"source_sha256":RAW,"source_bytes":837988,"provider":"SliceOSM (OpenStreetMap US)","license":"ODbL-1.0; © OpenStreetMap contributors","source_nodes":result["source_nodes"],"source_ways":result["source_ways"],"source_relations":result["source_relations"],"natural_candidate_sha256":result["geometry_sha256"],"polygon_count":197,"categories":dict(counts),"vertices":vertices,"held":result["held"],"out_of_core_or_not_polygon":result["empty"],"coverage":"candidate natural only; no priority subtraction, seam, full-source or gameplay acceptance"}
def main():
    need(len(sys.argv)==1,"one authorized tile")
    # Keep historical receipts intact; do NOT invoke the old historical XML inbox.
    print("POLICY modern civilian OSM; historical receipt messages below are superseded for vectors",flush=True)
    stage1.restore_known()
    stage1.gis.main()
    with worker.lock():
        worker.stopped();r=verify()
        old=g.load(ROOT/"stage2-current.json")
        need(re.fullmatch("[0-9a-f]{64}\\.json",old["receipt"]) is not None,"stage2 pointer")
        ap=ROOT/"stage2-receipts"/old["receipt"]
        need(g.hashed(ap)==old["sha256"],"stage2 receipt")
        assets=g.load(ap);cat=stage2.native_catalog()
        need(assets["native_asset_catalog_sha256"]==stage2.CAT_SHA and len(cat["generators"])==27,"accepted asset catalog")
        paths=sorted(set(stage2.refs(g.load(stage2.CFG))))
        need([stage2.inspect_loose(x) for x in paths]==assets["resource_checks"],"asset inventory changed; review")
        for prop in assets["zpb_transfer_candidates"]:
            f=Path("P:/")/prop["path"]
            with f.open("rb") as stream:sha=hashlib.file_digest(stream,"sha256").hexdigest()
            need(sha==prop["actual_sha256"]==prop["expected_mlod_sha256"],"ZPB source changed")
        print("PASS revalidated existing asset receipt",flush=True)
        status={"schema":1,"sector":"S04_03","status":"PARTIAL","policy":"MODERN_CIVILIAN_OSM; archival imagery remains 2021","source":"ACQUIRED_NATIVE_READBACK_PASS","historical_date_gate":"SUPERSEDED_BY_OWNER","natural_cover":"PASS_CANDIDATE_PRE_PRIORITY","evidence":r,"asset_gate_sha256":old["sha256"],"roads_buildings_water":"NOT_RUN_CIVILIAN_REVIEW_REQUIRED","surface_mask":"NOT_RUN","placement":"NOT_AUTHORIZED","other_63":"NOT_AUTHORIZED"}
        receipts=ROOT/"modern-receipts";receipts.mkdir(exist_ok=True)
        k=worker.b.digest(worker.b.canonical(status));p=receipts/(k+".json")
        cache.publish(p,status)
        ptr=ROOT/"modern-current.json";v={"receipt":p.name,"sha256":g.hashed(p)}
        if not ptr.exists() or g.load(ptr)!=v:g.atomic(ptr,v)
        print("PASS modern OSM source and native natural-cover candidate; 197 polygons",flush=True)
        print(json.dumps({"status":status["status"],"evidence":r,"receipt":v},indent=2),flush=True)
if __name__=="__main__":
    try:main()
    except (worker.b.Blocked,OSError,ValueError,TypeError,KeyError,RuntimeError,subprocess.SubprocessError) as e:
        print("BLOCKED:",e,file=sys.stderr,flush=True);raise SystemExit(2)
