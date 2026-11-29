"""Stage 2: production asset/material gate, native registry; use existing Worker."""
import json,re,sys,subprocess,hashlib
from pathlib import Path
import production_resume as worker
import stage1_run as stage1
import source_cache_run as cache
import pipeline_gate as g
ROOT=worker.ROOT
D=ROOT/"stage2-assets"
CFG=D/"Zone80_v03_EDITOR_ONLY.grma3a"
MODEL=Path(r"D:\Zone80\GRMAUTO04\modelinfo.json")
CFG_SHA="418a6b1db5493c8b9f89f288024a769522f568483a5e614383d934506e7a941e"
MODEL_SHA="1177ec6d4618f198bd40f79880d3434ecbd7e0b8414881e23159c3e2a4cd9e94"
CAT_SHA="5181f4a16f5549d3ced4c69bb63793923a35f556f35321f32f716f38b0b51628"
EXE_SHA="3955261887f8317ffb887bffe68616c2d19894032501b1a92376ff073ea0b3a7"
def need(ok,msg):worker.need(ok,msg)
def refs(v):
    if isinstance(v,str) and re.search(r"\.(p3d|paa|rvmat)$",v,re.I):
        p=v.lower().replace("/","\\")
        need(re.fullmatch(r"(?:a3|z)\\(?:[a-z0-9_-]+\\)+[a-z0-9_.-]+\.(?:p3d|paa|rvmat)",p) is not None,"unexpected resource path")
        yield p
    elif isinstance(v,dict):
        for x in v.values():yield from refs(x)
    elif isinstance(v,list):
        for x in v:yield from refs(x)
def inspect_loose(ref):
    p=Path("P:/")/ref
    try:
        # Only exact configured resources, no scan or writes on P:.
        st=p.stat()
        return {"path":ref,"status":"LOOSE_NONEMPTY" if p.is_file() and st.st_size>0 else "INVALID","bytes":st.st_size}
    except FileNotFoundError:return {"path":ref,"status":"MISSING_LOOSE","bytes":None}
    except OSError:return {"path":ref,"status":"UNREADABLE","bytes":None}
def native_catalog():
    need(g.hashed(CFG)==CFG_SHA and g.hashed(MODEL)==MODEL_SHA,"asset input identity")
    exe=D/"bin/Debug/net11.0/NativeAssets.dll"
    need(g.hashed(exe)==EXE_SHA and g.tree(exe.parent)==g.load(D/"runtime-pins.json"),"native runtime identity")
    p=D/"native-catalog.json";need(g.hashed(p)==CAT_SHA,"native catalog identity")
    result=g.load(p)
    need(result["status"]=="NATIVE_ASSET_PLAN_ONLY" and result["config_sha256"]==CFG_SHA and result["modelinfo_sha256"]==MODEL_SHA,"native evidence")
    need(len(result["model_paths"])==163 and len(result["materials"])==11 and len(result["generators"])==27 and len(set(result["generators"]))==27 and result["road_profiles"]==9,"native count")
    return result
def main():
    need(len(sys.argv)==1,"one authorized sector only")
    stage1.main()
    with worker.lock():
        worker.stopped()
        cur=g.load(ROOT/"stage1-current.json")
        need(re.fullmatch("[0-9a-f]{64}\\.json",cur["receipt"]) is not None,"stage1 pointer")
        p=ROOT/"stage1-intake"/cur["receipt"];need(g.hashed(p)==cur["sha256"],"stage1 receipt")
        prev=g.load(p);need(prev["raster"]=="PASS","raster upstream")
        need(Path("P:/a3").is_dir(),"P drive unavailable")
        cat=native_catalog();cfg=g.load(CFG)
        paths=sorted(set(refs(cfg)))
        need(len(paths)==203 and {p for p in paths if not p.startswith("a3\\")}=={r"z\arm\addons\common_v2\data\gdt\arm_ice_co.paa",r"z\arm\addons\common_v2\data\gdt\arm_ice_nopx.paa"},"reference closure")
        need(set(x.lower() for x in cat["model_paths"])<=set(paths),"native model refs")
        checks=[inspect_loose(p) for p in paths];by={x["path"]:x["status"] for x in checks}
        totals={k:sum(x["status"]==k for x in checks) for k in ("LOOSE_NONEMPTY","MISSING_LOOSE","UNREADABLE","INVALID")}
        palette=[]
        usages=set();colors=set()
        for m in cat["materials"]:
            need(len(m["rgb"])==3 and all(type(x) is int and 0<=x<=255 for x in m["rgb"]),"native RGB")
            rgb=tuple(m["rgb"]);need(rgb not in colors,"duplicate native color");colors.add(rgb)
            for u in m["usages"]:
                need(u not in usages,"duplicate usage");usages.add(u)
                co=m["color"].lower();no=m["normal"].lower()
                need(co in by and no in by,"texture absent from exact config refs")
                palette.append({"usage":u,"rgb":m["rgb"],"color":co,"normal":no,"color_loose":by[co],"normal_loose":by[no],"status":"EDITOR_CANDIDATE_ONLY"})
        need(len(usages)==16 and len(colors)==11,"palette closure")
        # Transfer candidates already reviewed by the producer. No placement or release acceptance.
        props=[]
        for ident,ref,sha in [
            ("ZPB013-PLAY-SLIDE",r"z\stalker_pripyat_buildings\addons\props\models\zpb_slide_01.p3d","4b4ad9cdaf180aa360ee8cd5c0192c1710f39ff4e568b421cc5ec5cdee6fd7a8"),
            ("ZPB013-PLAY-SWING-FLOWERS",r"z\stalker_pripyat_buildings\addons\props\models\zpb_swing_flowers_01.p3d","de80de091d5a306f6397504f2d1ad97757f8c958c37e568d5e192ee8553f7f66")]:
            p=Path("P:/")/ref;v=inspect_loose(ref)
            actual=None
            if v["status"]=="LOOSE_NONEMPTY" and v["bytes"]<=128*1024*1024:
                with p.open("rb") as f:actual=hashlib.file_digest(f,"sha256").hexdigest()
            props.append({"id":ident,"path":ref,"expected_mlod_sha256":sha,"actual_sha256":actual,"model_identity":"MATCH" if actual==sha else "REVIEW","placement":"CANDIDATE_NOT_AUTHORIZED","dependency":"ZPB_Props"})
        layers=[]
        for name in cat["generators"]:
            if name=="SidewalksGenerator":reason="DISABLED_BY_EXISTING_CONFIG"
            elif name=="BuildingGenerator":reason="BLOCKED_ZPB_BINDINGS_AND_ARCHIVE"
            else:reason="BLOCKED_ARCHIVE_ASSET_RELEASE_AND_PLACEMENT"
            layers.append({"native_generator":name,"status":reason,"executed":False})
        report={"schema":1,"stage":"2_GRM","sector":"S04_03","status":"PARTIAL","stage1_receipt_sha256":cur["sha256"],"stage1_osm":prev["osm"]["status"],"native_asset_catalog_sha256":CAT_SHA,"native_models":163,"material_definitions":11,"material_usages":16,"road_profiles":9,"loose_file_inventory":totals,"resource_checks":checks,"palette":sorted(palette,key=lambda x:x["usage"]),"zpb_transfer_candidates":props,"layers":layers,"geometry":{"roads":"BLOCKED_ARCHIVE","water":"BLOCKED_ARCHIVE","surfaces":"BLOCKED_ARCHIVE_AND_ASSET_RELEASE","vegetation":"BLOCKED_ARCHIVE_AND_ASSET_RELEASE","buildings":"BLOCKED_ARCHIVE_AND_ZPB_BINDINGS"},"full_mask":"NOT_RUN","runtime_asset_acceptance":"NOT_RUN","placement":"NOT_AUTHORIZED","completed_tiles":0}
        # Preserve immutable receipt; refresh only when actual dependency evidence changes.
        d=ROOT/"stage2-receipts";d.mkdir(exist_ok=True)
        k=worker.b.digest(worker.b.canonical(report));dest=d/(k+".json")
        cache.publish(dest,report)
        pointer=ROOT/"stage2-current.json";v={"receipt":dest.name,"sha256":g.hashed(dest)}
        if not pointer.exists() or g.load(pointer)!=v:g.atomic(pointer,v)
        print("PASS native asset plan: 163 references, 11 materials, 16 usages, 27 generators, 9 road profiles",flush=True)
        print(json.dumps({"status":report["status"],"loose":totals,"missing":[x["path"] for x in checks if x["status"]!="LOOSE_NONEMPTY"],"zpb":props,"geometry":report["geometry"],"receipt":v},indent=2),flush=True)
if __name__=="__main__":
    try:main()
    except (worker.b.Blocked,OSError,ValueError,TypeError,KeyError,RuntimeError,subprocess.SubprocessError) as e:
        print("BLOCKED:",e,file=sys.stderr,flush=True);raise SystemExit(2)
