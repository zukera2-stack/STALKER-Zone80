"""Single supported entry for S04_03 native GRM readiness.
No custom surface rendering, no historical inbox, no raw OSM handoff or placement.
Keep earlier measured receipts immutable. The stock generator is not launched here.
"""
import hashlib, json, re, sys
from pathlib import Path
import production_resume as worker
import source_cache_run as cache
import stage1_geodata as gis
import stage2_run as assets
import pipeline_gate as g

ROOT=worker.ROOT
D=ROOT/"osm-current"
RAW_SHA="9a2dadfff721dc236d48ded1a88a569aeec1e69ae8775f29a6def3ccd0221db3"
def need(ok,msg):worker.need(ok,msg)
def main():
    # The retired surface_run.py used to invoke modern.main(). Stop that route,
    # without editing its code, accepted output or historical identity.
    need(__name__=="__main__","review-only caller retired; run modern_run.py directly")
    need(len(sys.argv)==1,"one authorized tile; readiness only")
    with worker.lock():
        worker.stopped();worker.environment()
        index=g.load(ROOT/"source-cache.json")
        need([cache.source(x) for x in cache.SRC]==index["sources"],"source index mismatch")
        queue=g.load(ROOT/"sector-queue.json")
        need(queue["source_index_sha256"]==g.hashed(ROOT/"source-cache.json"),"queue identity")
        authorized=[t["id"] for t in queue["sectors"] if t["authorized"]]
        need(authorized==["S04_03"] and len(queue["sectors"])==64,"sector authorization")
        accepted=g.load(ROOT/"stage1-status.json")
        need(accepted["sector"]=="S04_03","raster sector")
        for kind,key in (("height","gm_height"),("satellite","gm_satellite"),("rgb24","gm_rgb24")):
            d=ROOT/"gm-stage1"/kind;receipt=g.load(d/"current.json")
            need(receipt==accepted[key] and re.fullmatch("attempt-[0-9a-f]{32}",receipt["attempt"]),"raster pointer")
            need(gis.verify(kind,d/receipt["attempt"],accepted["identity"])==receipt,"raster verification")
        print("PASS existing GM raster inputs; no acquisition or export invoked",flush=True)
        # Raw OSM is a quarantined source, not a vetted gameplay input.
        p=D/"source-quarantine.osm.pbf"
        job=g.load(D/"progress-1.json")
        need(g.hashed(p)==RAW_SHA and p.stat().st_size==837988 and job["Complete"] is True and job["SizeBytes"]==p.stat().st_size,"source identity")
        need(job["Timestamp"]=="2026-11-29T16:54:51Z","source snapshot")
        print("PASS current OSM source identity; stock generator input review pending",flush=True)
        ptr=g.load(ROOT/"stage2-current.json")
        need(re.fullmatch("[0-9a-f]{64}\\.json",ptr["receipt"]),"asset pointer")
        ap=ROOT/"stage2-receipts"/ptr["receipt"]
        need(g.hashed(ap)==ptr["sha256"],"asset receipt")
        prior=g.load(ap);cat=assets.native_catalog()
        need(prior["native_asset_catalog_sha256"]==assets.CAT_SHA and len(cat["generators"])==27,"native assets")
        paths=sorted(set(assets.refs(g.load(assets.CFG))))
        inventory=[assets.inspect_loose(x) for x in paths]
        need(inventory==prior["resource_checks"],"asset inventory changed; review")
        for prop in prior["zpb_transfer_candidates"]:
            f=Path("P:/")/prop["path"]
            with f.open("rb") as stream:sha=hashlib.file_digest(stream,"sha256").hexdigest()
            need(sha==prop["actual_sha256"]==prop["expected_mlod_sha256"],"ZPB source changed")
        print("PASS existing native GRM asset config and resource receipt",flush=True)
        worker.stopped()
        report={"status":"PREFLIGHT_PASS_NATIVE_GENERATION_NOT_RUN","sector":"S04_03","raster_inputs":"VERIFIED_EXISTING","osm":"QUARANTINED_SOURCE_VERIFIED","assets":"EXACT_EDITOR_ONLY_V03_VERIFIED","missing_loose_count":sum(x["status"]!="LOOSE_NONEMPTY" for x in inventory),"retired":["historical intake as requirement","custom natural category priority and mask as required input","TB reopen candidate as production step"],"next":"Use existing native GRM BuildersCatalog/BuildContext and renderer with verified local inputs; review permitted vector input and dependency policy. Do not start stock gentb blindly.","blocked":["native local-source handoff and approved vector review","editor-only asset runtime closure","real placement and build authorization"],"full_idmap":"NOT_RUN","other_63":"NOT_AUTHORIZED"}
        print(json.dumps(report,indent=2),flush=True)
if __name__=="__main__":
    try:main()
    except (worker.b.Blocked,OSError,ValueError,TypeError,KeyError,RuntimeError) as e:
        print("BLOCKED:",e,file=sys.stderr,flush=True);raise SystemExit(2)
