"""Existing Worker input migration gate: S04_03, v04, review only.

No generation, source acquisition, new scheduler, placement or production pointer.
Reuse deployed Worker lock, environment, input checks and accepted receipts.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
PROFILE_SHA = "227bc137747c6bd233e2e70b37d11f2c01e4a9ba93364bce7978fee3b5b0a179"
MODEL_SHA = "1177ec6d4618f198bd40f79880d3434ecbd7e0b8414881e23159c3e2a4cd9e94"
MISSION_SHA = "d4c2d99e4bc11815aa5fb6e45ec16177fc7dded7eb53781019722c39e4c97bd7"
STAGED_SHA = "54fcc8f6daafdd3136137ab5237b769e3d4e4c2f12316e8092248d0c2c43a370"
PATCH_SHA = "35465df3aec522bd5184c35a42b31c8e0796cc86816c9ab5b1873d8b72471a4a"
PBO_SHA = "462cc8f4fe6e16ca772b38a1167a03516851fbf7e759da020648343beaad1fa2"
OLD = Path(r"D:\Zone80\Production\S04_03\WorkerV03R1")
REVIEW = OLD.parent / "V04Review_20261129" / "worker-v04-migration-review"
H_SHA = "e3e237f8a02ad5c8b805f3882dcbec03224ded333ed016daddd634a6dc3053b8"
S_SHA = "ff926e676f0302a5b255b4323c4c47c15084eb68556d5d66108068e27924afa1"
RAW_SHA = "9a2dadfff721dc236d48ded1a88a569aeec1e69ae8775f29a6def3ccd0221db3"
LEGACY_PINS = {
    "modern_run.py":"2d01dba856e41b8a02678e6d6ae09809b493a0f464a5198c7695baaa99fb231a",
    "production_resume.py":"ca7a02b919d9919683407c677d31d6b2b98df91d2e3d77947d370b1d53faad0b",
    "stage1_geodata.py":"0dbc24989881db0b33275d55e593f66bc187092de32de61c8162d8c6d7da725c",
    "source-cache.json":"01c67424c1bff60a9d6b852a070d5f7d85061f78ba5df25d14dc092fdc43d30d",
    "sector-queue.json":"0415235aa7057694f02407048885a66f6a7083a40e767a8a4564f2bd03165a6e",
    "stage1-status.json":"761ffb870d3c7a41ab88dbf631c4c4b1d4817721bf015bc9e935e93f85e39606",
    "stage2-current.json":"daa5314ed5e11d2d5d5c6e76ffc17d0fc5bc5ee2d5dd2e01b3253d1d05c3fe9f",
    "native-render-current.json":"73765bcacb8fbc7cb73164427ebc70eb99756dcf6be6f75a0495dedfa5c8bef8",
    "grm-height/current.json":"188b93a1c2d8f29d93f8109c11bee055b8333cdac9879288e69905d98d8c8e37",
    "grm-satellite/current.json":"b4744a82ba7d049e55f5adb0b7f2b86da8aa4b5aebae0d62d0eb525c4110b49d",
}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(path):
    with Path(path).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def pinned(path,digest):
    need(sha(path)==digest,"input pin "+Path(path).name)
    return Path(path)
def load(path):
    return json.loads(Path(path).read_bytes())
def identity(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest()
def exact_review(mission,staged,patch):
    need(all(m.get("approved_for_generation") is False for m in (mission,staged,patch)),"review-only gate")
    need(all(m.get("profile_sha256")==PROFILE_SHA for m in (mission,staged,patch)),"profile linkage")
    need(mission.get("status")=="OWN_WORLD_MISSION_RUNTIME_PROBE_PASS_REVIEW_ONLY" and mission.get("config_checks_pass")==39 and mission.get("surface_samples_pass")==33 and mission.get("materials_pass")==11 and mission.get("ice_samples_pass")==3 and mission.get("normal_exit_0") is True,"actual mission receipt")
    need(mission.get("pbo_sha256")==staged.get("pbo_sha256")==PBO_SHA and len(patch["candidate_requiredAddons"])==42,"package and patch linkage")
    need(mission["remaining_gates"]["production_generation"]=="FORBIDDEN","production gate must remain closed")
def native_input(g,kind,name,digest):
    base=OLD/kind;r=load(base/"current.json")
    need(re.fullmatch(r"attempt-[0-9a-f]{32}",r["attempt"]) is not None,"native input pointer")
    a=base/r["attempt"]
    need(g.tree(a/"output")==r["files"] and r["files"][name]==digest and sha(a/"execution.json")==r["execution_sha256"],"native input receipt")
    return pinned(a/"output"/name,digest)
def prepare(profile,model,dll,output,render=False):
    need(sys.platform=="win32","local Windows only")
    output=output.resolve()
    root=REVIEW.parent/"worker-v04-natural-review" if render else REVIEW
    need(output.parent==root.resolve() and re.fullmatch(r"attempt-[0-9a-f]{32}",output.name) is not None if render else output.parent==root.resolve() and output.name.startswith("prepared-"),"own output scope")
    need(not output.exists(),"fresh own migration output")
    need(all(not(p.stat().st_file_attributes&0x400) for p in output.parents if p.exists()),"reparse point")
    profile=pinned(profile.resolve(),PROFILE_SHA);model=pinned(model.resolve(),MODEL_SHA);dll=dll.resolve()
    cfg=REPO/"configs/grm"
    m=load(pinned(cfg/"zone80-v04-owned-ice.world-mission-runtime.review.json",MISSION_SHA))
    s=load(pinned(cfg/"zone80-v04-owned-ice.staged-world-fixture.review.json",STAGED_SHA))
    c=load(pinned(cfg/"zone80-v04-owned-ice.patch-closure.review.json",PATCH_SHA))
    exact_review(m,s,c)
    need(dll==root/"bin/Debug/net11.0/NativeRender.dll","exact isolated executable")
    pin=HERE/"native-render"/("v04-natural-runtime-pins.json" if render else "v04-review-runtime-pins.json");r=load(pin)
    # Historical input-only DLL still tied to its isolated source, not a later C# revision.
    need(r["approved_for_generation"] is False and sha(root/"Program.cs")==r["source_sha256"],"renderer source gate")
    if render:
        need(sha(HERE/"native-render/Program.cs")==r["source_sha256"],"tracked render source")
        mig=load(pinned(cfg/"zone80-v04-owned-ice.worker-migration.review.json","246a19948965c1d8272bd82e1a4f7c6cf220b913ccbeab53a42538d18089b79c"))
        actual=load(pinned(REVIEW/"prepared-01/migration.json","22c024350cc96f098ed30176900310d0d928c910c5f4040346d74e68db184a24"))
        need(mig["identity"]==actual["identity"] and actual["generation"]=="NOT_RUN" and actual["approved_for_generation"] is False,"migration predecessor")
        need(sha(REVIEW/"prepared-01/native-inputs/result.json")==actual["native_result_sha256"],"migration native evidence")
    need({f.name:sha(f) for f in dll.parent.iterdir() if f.is_file()}==r["files"],"renderer runtime pins")
    for n,h in LEGACY_PINS.items():pinned(OLD/n,h)
    # Import the exact existing deployed Worker with its own helper closure.
    # No new worker, scheduler or production pointer; prevent pycache writes.
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(OLD))
    try:
        import production_resume as worker
        import stage1_geodata as gis
    finally:
        sys.path.pop(0)
    need(Path(worker.__file__).resolve()==OLD/"production_resume.py" and Path(gis.__file__).resolve()==OLD/"stage1_geodata.py","existing Worker origin")
    g=worker.g
    with worker.lock():
        worker.stopped();worker.environment()
        rasters=worker.inputs()
        index=load(OLD/"source-cache.json");queue=load(OLD/"sector-queue.json")
        need(queue["source_index_sha256"]==LEGACY_PINS["source-cache.json"] and len(queue["sectors"])==64 and [x["id"] for x in queue["sectors"] if x["authorized"]]==["S04_03"],"one sector authorization")
        need(len(index["sources"])==4,"original source count")
        for source in index["sources"]:
            rel=Path(source["local_path"])
            need(not rel.is_absolute() and ".." not in rel.parts,"source containment")
            p=Path(r"D:\Zone80")/rel
            need(p.stat().st_size==source["bytes"] and sha(p)==source["sha256"],"original cache source "+source["id"])
        accepted=load(OLD/"stage1-status.json");need(accepted["sector"]=="S04_03","raster sector")
        for kind,key in (("height","gm_height"),("satellite","gm_satellite"),("rgb24","gm_rgb24")):
            base=OLD/"gm-stage1"/kind;r0=load(base/"current.json")
            need(r0==accepted[key] and re.fullmatch(r"attempt-[0-9a-f]{32}",r0["attempt"]) is not None,"GM pointer")
            a=base/r0["attempt"]
            need(gis.verify(kind,a,accepted["identity"])==r0,"GM receipt")
        h=native_input(g,"grm-height","height_grm_native.f32",H_SHA)
        sat=native_input(g,"grm-satellite","satellite_grm.rgba",S_SHA)
        osm=pinned(OLD/"osm-current/source-quarantine.osm.pbf",RAW_SHA)
        progress=load(OLD/"osm-current/progress-1.json")
        need(progress["Complete"] is True and progress["SizeBytes"]==osm.stat().st_size==837988 and progress["Timestamp"]=="2026-11-29T16:54:51Z","OSM snapshot")
        id_inputs={"schema":1,"sector":"S04_03","profile":PROFILE_SHA,"modelinfo":MODEL_SHA,"mission_manifest":MISSION_SHA,"patch_manifest":PATCH_SHA,"staged_manifest":STAGED_SHA,"native":sha(dll),"runtime":sha(pin),"entry":sha(HERE/"modern_run.py"),"gate":sha(Path(__file__)),"legacy":LEGACY_PINS,"height":H_SHA,"satellite":S_SHA,"source":RAW_SHA}
        ident=identity(id_inputs)
        need(ident!=load(OLD/"native-render-current.json")["native_render"]["identity"],"legacy identity collision")
        need(g.available_ram()>=4*1024**3,"RAM preflight")
        if render:
            from v04_natural_qc import execute
            return execute(worker,root,output,dll,profile,model,osm,h,sat,id_inputs,r,actual)
        output.mkdir()
        argv=[str(worker.DOTNET),str(dll),"--prepare-v04-inputs",str(profile),str(model),str(osm),str(h),str(sat),str(output/"native-inputs")]
        worker.stopped()
        with (output/"stdout.log").open("xb") as o,(output/"stderr.log").open("xb") as e:
            proc=subprocess.run(argv,cwd=output,stdout=o,stderr=e,timeout=45)
        need(proc.returncode==0,"native input review exit")
        result=load(output/"native-inputs/result.json")
        need(set(p.name for p in (output/"native-inputs").iterdir())=={"result.json"} and result["status"]=="V04_NATIVE_INPUTS_READY_REVIEW_ONLY" and result["approved_for_generation"] is False and result["rendered"] is False and result["placement"] is False,"no generation")
        need(result["profile_sha256"]==PROFILE_SHA and result["height_sha256"]==H_SHA and result["satmap_sha256"]==S_SHA and result["osm_sha256"]==RAW_SHA,"native parity")
        need((result["native_models"],result["material_definitions"],result["material_usages"],result["road_profiles"],result["roots"],result["filtered_nodes"],result["filtered_ways"],result["filtered_relations"])==(163,11,16,9,323,7355,332,2),"native scope")
        for n,digest in LEGACY_PINS.items():pinned(OLD/n,digest)
        worker.stopped()
        receipt={"status":"V04_WORKER_INPUT_MIGRATION_READY_REVIEW_ONLY","approved_for_generation":False,"identity":ident,"identity_inputs":id_inputs,"reused_raster_files":len(rasters),"original_source_files":4,"sector":"S04_03","authorized_sectors":1,"legacy_unchanged":True,"native":result,"native_result_sha256":sha(output/"native-inputs/result.json"),"remaining_gates":["production approval","visual clutter","entitlement","residual Binarize diagnostics","real placement","native v04 render/quality acceptance"],"generation":"NOT_RUN"}
        # Unique immutable receipt; never update v03 pointers.
        with (output/"migration.json").open("x",encoding="utf-8",newline="\n") as f:json.dump(receipt,f,indent=2,sort_keys=True);f.write("\n")
        return receipt
def main(argv=None,render=False):
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--profile",type=Path,required=True)
    a.add_argument("--modelinfo",type=Path,required=True)
    a.add_argument("--native",type=Path,required=True)
    a.add_argument("--output",type=Path,required=True)
    v=a.parse_args(argv)
    try:print(json.dumps(prepare(v.profile,v.modelinfo,v.native,v.output,render=render),indent=2));return 0
    except (OSError,ValueError,TypeError,KeyError,RuntimeError,subprocess.SubprocessError) as e:
        print("BLOCKED:",e,file=sys.stderr);return 2
