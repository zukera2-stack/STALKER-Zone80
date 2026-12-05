"""Adopt one measured native pair into the existing Worker; no rerender.
Only the pinned review candidate is accepted. Intent and pointer contain
the whole pair, never separate height/mask pointers. Call under Worker lock.
"""
import json,os,sys,argparse
from pathlib import Path
from v04_migration import need,sha,load,pinned,identity,OLD,REVIEW,REPO,LEGACY_PINS,H_SHA,S_SHA,native_input
ROOT=REVIEW.parent/"worker-v04-combined-review"
MANIFEST=REPO/"configs/grm/zone80-v04-owned-ice.natural-water-paired.review.json"
MANIFEST_SHA="c9dcf1e99c3c998a1900765df2ca890ea71e2c8af0d856518cd578db91953b6b"
ATTEMPT="attempt-5043d0785aba45438865aac0189fbdb3"
def plain(p):
    p=Path(p)
    need(not p.is_symlink() and not(getattr(p.stat(),"st_file_attributes",0)&0x400),"reparse point")
    return p
def verify(root,m):
    need(m["attempt"]==ATTEMPT and m["status"]=="V04_NATURAL_WATER_PAIRED_CANDIDATE","exact candidate")
    need(all(m[k] is False for k in ("approved_for_generation","production_release","placement","full_geography")),"review only")
    need(m["job_absent"] is True and m["exit_code"]==0 and m["independent_delta_qc"]==m["png_rgba_parity"]=="PASS","measured QC")
    a=plain(root/ATTEMPT);out=plain(a/"output")
    need(not (root/"inflight.json").exists(),"unresolved native job")
    receipt=load(pinned(plain(a/"receipt.json"),m["receipt_sha256"]))
    need(all(m[k]==v for k,v in receipt.items()),"receipt linkage")
    need(set(m["files"])=={"game-height.f32","idmap.rgba","idmap.png","result.json"} and set(f.name for f in out.iterdir())==set(m["files"]),"exact output set")
    for n,h in m["files"].items():pinned(plain(out/n),h)
    need(m["files"]["game-height.f32"]==m["game_sha256"] and m["files"]["idmap.rgba"]==m["idmap_sha256"] and m["files"]["result.json"]==m["native_result_sha256"],"pair byte linkage")
    need(m["master_sha256"]==H_SHA and m["satmap_sha256"]==S_SHA and m["game_sha256"]!=H_SHA,"immutable master")
    ident=identity({"master":m["master_sha256"],"game":m["game_sha256"],"mask":m["idmap_sha256"],"satellite":m["satmap_sha256"],"input":m["combined_input_sha256"],"runtime":m["native_dll_sha256"]})
    need(ident==m["pair_identity"],"pair identity")
    return {"schema":1,"status":"CANDIDATE_ONLY","sector":"S04_03","attempt":ATTEMPT,"pair_identity":ident,"manifest_sha256":MANIFEST_SHA,"receipt_sha256":m["receipt_sha256"],"files":m["files"],"master_sha256":H_SHA,"satellite_sha256":S_SHA,"approved_for_generation":False}
def checkpoint(root,pointer,atomic,interrupt=None):
    """Caller holds existing lock; verify all bytes again before calling.
    Only exact intended transition is recoverable; no arbitrary adoption.
    """
    plain(root)
    intent=root/"pair-intent.json";current=root/"pair-current.json";done=root/"pair-completed.json"
    for p in (intent,current,done):
        if p.exists():need(load(plain(p))==pointer,"checkpoint conflict "+p.name)
    if done.exists():
        need(current.exists(),"completed without current")
        need(not intent.exists(),"unexpected concurrent intent")
        return "SKIP_VERIFIED_PAIR"
    recovering=intent.exists()
    need(not current.exists() or recovering,"unowned pointer")
    if not recovering:atomic(intent,pointer)
    if interrupt:interrupt("after_intent")
    if not current.exists():atomic(current,pointer)
    if interrupt:interrupt("after_current")
    need(load(current)==load(intent)==pointer,"transaction disagreement")
    os.replace(intent,done)
    return "RECOVERED_VERIFIED_PAIR" if recovering else "PUBLISHED_VERIFIED_PAIR"
def run(interrupt=None):
    need(sys.platform=="win32","local Windows only")
    for n,h in LEGACY_PINS.items():pinned(OLD/n,h)
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(OLD))
    try:import production_resume as worker
    finally:sys.path.pop(0)
    need(Path(worker.__file__).resolve()==OLD/"production_resume.py","existing Worker origin")
    with worker.lock():
        worker.stopped();worker.environment();worker.inputs()
        native_input(worker.g,"grm-height","height_grm_native.f32",H_SHA)
        native_input(worker.g,"grm-satellite","satellite_grm.rgba",S_SHA)
        for p in (ROOT,*ROOT.parents):plain(p)
        m=load(pinned(MANIFEST,MANIFEST_SHA))
        pointer=verify(ROOT,m)
        runtime=load(pinned(ROOT/"runtime-pins.json",m["runtime_pins_sha256"]))
        need(runtime["approved_for_generation"] is False and sha(ROOT/"Program.cs")==runtime["source_sha256"]==m["native_source_sha256"],"native source")
        dll=ROOT/"bin/Debug/net11.0"
        need({p.name:sha(plain(p)) for p in dll.iterdir() if p.is_file()}==runtime["files"],"native runtime")
        need(runtime["files"]["NativeRender.dll"]==m["native_dll_sha256"],"native executable")
        for n,h in LEGACY_PINS.items():pinned(OLD/n,h)
        worker.stopped()
        status=checkpoint(ROOT,pointer,worker.g.atomic,interrupt)
        need(verify(ROOT,m)==pointer,"post publication pair")
        return {"status":status,"pointer":pointer,"pointer_sha256":sha(ROOT/"pair-current.json"),"journal_sha256":sha(ROOT/"pair-completed.json")}
def main(argv=None):
    a=argparse.ArgumentParser(description=__doc__);a.parse_args(argv)
    try:print(json.dumps(run(),sort_keys=True));return 0
    except (OSError,ValueError,TypeError,KeyError,RuntimeError) as e:
        print("BLOCKED:",e,file=sys.stderr);return 2
