"""Verify exact measured native TB inputs through the existing Worker."""
import argparse,json,sys
from pathlib import Path
from v04_migration import need,sha,load,pinned,OLD,LEGACY_PINS
from v04_pair_checkpoint import ROOT,MANIFEST,MANIFEST_SHA,verify,plain
ROOT_TB=OLD.parent/"S04_03_TB_v04"
HANDOFF=OLD.parent/"S04_03_v04_handoff"
TB_MANIFEST_SHA="2a57c06fc59f44167941b82f1ba793017e4f75696ba9095807548bf597da6de4"
HANDOFF_SHA="c587f3529c29d9a5101731752d32d1f7c3b85ff2523d6f262d83fbc19b5df1d5"
def run():
    need(sys.platform=="win32","local Windows only")
    for n,h in LEGACY_PINS.items():pinned(OLD/n,h)
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(OLD))
    try:import production_resume as worker
    finally:sys.path.pop(0)
    need(Path(worker.__file__).resolve()==OLD/"production_resume.py","existing Worker origin")
    with worker.lock():
        worker.stopped();worker.environment();worker.inputs()
        p=verify(ROOT,load(pinned(MANIFEST,MANIFEST_SHA)))
        need(load(ROOT/"pair-current.json")==load(ROOT/"pair-completed.json")==p,"pair checkpoint")
        h=load(pinned(HANDOFF/"manifest.json",HANDOFF_SHA))
        for n,d in h["files"].items():pinned(plain(HANDOFF/n),d)
        r=load(pinned(plain(ROOT_TB/"prepared-manifest.json"),TB_MANIFEST_SHA))
        need(r["source_manifest_sha256"]==HANDOFF_SHA and r["pair_identity"]==p["pair_identity"]==h["pair_identity"],"source linkage")
        out=plain(ROOT_TB/"prepared")
        actual={x.relative_to(out).as_posix():sha(plain(x)) for x in out.rglob("*") if x.is_file()}
        need(actual==r["files"],"exact TB files")
        need(r["native_tb_import"]=="NOT_RUN" and r["approved_for_generation"] is False and r["production_release"] is False,"not native TB acceptance")
        worker.stopped()
        return {"status":"SKIP_VERIFIED_TB_INPUTS","files":len(actual),"manifest_sha256":TB_MANIFEST_SHA,"native_tb_import":"NOT_RUN"}
def main(argv=None):
    argparse.ArgumentParser(description=__doc__).parse_args(argv)
    try:print(json.dumps(run(),sort_keys=True));return 0
    except (OSError,ValueError,TypeError,KeyError,RuntimeError) as e:
        print("BLOCKED:",e,file=sys.stderr);return 2
