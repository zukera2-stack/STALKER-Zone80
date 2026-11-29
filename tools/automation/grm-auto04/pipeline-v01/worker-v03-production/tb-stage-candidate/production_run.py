"""Next stage of production v03R1: one command, verified GRM then native TB reopen."""
import json, os, re, subprocess, sys, uuid
from pathlib import Path
import production_resume as worker
import pipeline_gate as g
import cc01_base as b
ROOT=worker.ROOT
DIR=ROOT/"tb-reopen"
SCRIPT=ROOT/"tb_reopen.ps1"
PICKER=Path(r"D:\Zone80\P01_COPDEM_be0c722e9cd84473b9faa6e99cb66e8b\TB\Picker.exe")
PS=Path(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")
def need(ok,msg):worker.need(ok,msg)
def verify(a,identity):
    need(a.parent==DIR and re.fullmatch("attempt-[0-9a-f]{32}",a.name),"attempt path")
    r=g.load(a/"native-result.json")
    need(r["status"]=="REOPEN_PASS" and r["closed"] is True and r["objects"]==0 and r["layers"]==["height_tb.asc","satellite_tb_rgb.tif"],"native readback")
    # Read-only native reopening may update the local dialog history, not core data.
    actual=g.tree(a/"TBProject");actual.pop("Dialogs_new.vdat",None)
    need(actual==worker.TB_PINS,"reopened core files changed")
    logs={n:g.hashed(a/n) for n in ("native-result.json","reopen.log","reopen.png","owned-editor.json","execution.log")}
    need((a/"reopen.png").read_bytes()[:8]==b"\x89PNG\r\n\x1a\n","WGC PNG format")
    need(worker.snapshot()==identity,"base changed")
    return {"stage":"tb-reopen","identity":identity,"attempt":a.name,"files":actual,"evidence":logs,"status":"REOPEN_PASS_VISUAL_PENDING"}
def main():
    need(len(sys.argv)==1 and g.hashed(ROOT/"production_resume.py")=="ca7a02b919d9919683407c677d31d6b2b98df91d2e3d77947d370b1d53faad0b","base Worker pin")
    worker.main()
    with worker.lock():
        worker.stopped();identity=worker.snapshot()
        status=g.load(ROOT/"status.json")
        need(status["identity"]==identity and status["grm_height"]==status["grm_satellite"]=="PASS","upstream state")
        for key in worker.SPECS:
            r=g.load(worker.stage_dir(key)/"current.json")
            need(worker.verify(key,worker.stage_dir(key)/r["attempt"],identity)==r,"upstream receipt")
        need(worker.handoff(identity,{k:g.load(worker.stage_dir(k)/"current.json") for k in worker.SPECS})==status["handoff"],"handoff receipt")
        need(g.hashed(PICKER)=="3d224bb98e67f9c4b6ad28c880944c2e5fe9e53d938b83ba0cf81f56dab9fed9" and g.hashed(PS)=="9785001b0dcf755eddb8af294a373c0b87b2498660f724e76c4d53f9c217c7a3","tool pin")
        profile={"base_identity":identity,"script_sha256":g.hashed(SCRIPT),"entry_sha256":g.hashed(Path(__file__))}
        DIR.mkdir(exist_ok=True)
        p=DIR/"current.json"
        if p.exists():
            old=g.load(p)
            need(old["profile"]==profile and re.fullmatch("attempt-[0-9a-f]{32}",old["receipt"]["attempt"]),"stage profile")
            receipt=verify(DIR/old["receipt"]["attempt"],identity)
            need(receipt==old["receipt"],"TB cached evidence mismatch")
            print("SKIP verified native TB reopen",flush=True)
        else:
            need(not list(DIR.glob("attempt-*")),"previous TB intent unresolved; no blind replay")
            a=DIR/("attempt-"+uuid.uuid4().hex);a.mkdir()
            g.atomic(a/"intent.json",profile)
            g.copy(PICKER,a/"Picker.exe",g.hashed(PICKER))
            for rel,h in worker.TB_PINS.items():g.copy(worker.TB/rel,a/"TBProject"/rel,h)
            # Foreground finite operation; no detached worker or forced GUI termination.
            # Picker uses its own bounded calls. On interruption the attempt remains unresolved.
            with (a/"execution.log").open("xb") as log:
                proc=subprocess.Popen([str(PS),"-NoProfile","-NonInteractive","-File",str(SCRIPT),"-Attempt",str(a)],cwd=a,stdout=log,stderr=subprocess.STDOUT)
                rc=proc.wait(timeout=120)
            need(rc==0,"TB native stage blocked; see "+str(a/"execution.log"))
            receipt=verify(a,identity);worker.stopped()
            g.atomic(p,{"profile":profile,"receipt":receipt})
            print("PASS native TB reopen",flush=True)
        status={**status,"tb_fresh_reopen":"PASS","tb_reopen":receipt,"tb_render":"VISUAL_REVIEW_PENDING_MAPFRAME"}
        s=ROOT/"production-status.json"
        if s.exists():need(g.load(s)==status,"status changed")
        else:g.atomic(s,status)
        print(json.dumps(status,indent=2),flush=True)
if __name__=="__main__":
    try:main()
    except (b.Blocked,OSError,ValueError,TypeError,KeyError,RuntimeError,subprocess.TimeoutExpired) as e:
        print("BLOCKED:",e,file=sys.stderr,flush=True);raise SystemExit(2)
