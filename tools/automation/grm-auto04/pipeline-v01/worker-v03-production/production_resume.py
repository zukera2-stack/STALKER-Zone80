"""Production profile for existing Windows Worker v02. S04_03 only, finite foreground run."""
import contextlib, ctypes as C, json, os, re, shutil, sys, time, uuid, msvcrt, collections, hashlib
from pathlib import Path
from ctypes import wintypes as W
import pipeline_gate as g
import cc01_base as b
import sector_manager as sm
import job_owner as jo
import job_probe as j
ROOT=Path(__file__).resolve().parent
DATA=ROOT.parent
OLD=Path(r"D:\Zone80\PipelineV01_02")
DOTNET=Path(r"C:\Program Files\dotnet\dotnet.exe")
HEIGHT=DATA/"Height_4c13134616284ca18e0ee25d07aae0c1"
SAT=DATA/"Satellite_dc326fc20f3e4a3fa46d0d6063586211"
GRM=DATA/"GRM_7323eaf5d776412d86659f1aa88e20b6"
SATGRM=DATA/"SatelliteGRM_2222c1a92cb947a4a82219e667613fd0"
TB=SATGRM/"TBProject_RGB24"
HELPERS={"cc01_base.py":"7ee6a93a45e61b3ee53776709e2df85effb2d002a1cc2fe232da32ad35a7b547","sector_manager.py":"514072c171cf29128215e8fa4163612f2b3b38ecfb326e307c8d59c14845e66c","pipeline_gate.py":"3ae6a7cdde23fbb88386d68ed91e07cbad080dcdac013c458b994325843b0c96","job_owner.py":"21252163536bf440ab5f84d7ede26459df1dca8f48a0f3cf235f3d175f40c0bf","job_probe.py":"79c52423cf10add491dfe141e8769cbb46291328667f9fd4ec6a726240ba2025","preflight.py":"9aa2bbf4138ad61c5086b26039c0552eb3df3e44dbdc6c86f0ff71d00c9fd286"}
INPUTS={
 "height/height_tb.asc":(HEIGHT/"height_tb.asc","17b8c807bc77109d1cff94fdf816f10e91eeed878f1314cee4d94886d46db665"),
 "height/height_tb.tif":(HEIGHT/"height_tb.tif","0e01d2f771b3f806f831ea0311ea2dc884978049857712a49e2cce1685b6ba3d"),
 "height/height_tb_halo.tif":(HEIGHT/"height_tb_halo.tif","54e33c3b97b1c31d2de133d6219e94113fe0915dde31b5c0d48d8891c4345025"),
 "height/height_grm.asc":(HEIGHT/"height_grm.asc","86f00551cd1f5031cf607ffe6c956260e1c223b713c8088290be11b8549d3b07"),
 "height/height_grm.prj":(HEIGHT/"height_grm.prj","01029ffcf46478751712b19489c4bcc2146fc51449c2ededc9199e638c329cda"),
 "height/height_tb.prj":(HEIGHT/"height_tb.prj","01029ffcf46478751712b19489c4bcc2146fc51449c2ededc9199e638c329cda"),
 "satellite/satellite_10m.tif":(SAT/"satellite_10m.tif","6c1886f9b357831b37414e28c22c9e3031a41ceae10cf3a355284b4e8512aad5"),
 "satellite/satellite_10m_halo.tif":(SAT/"satellite_10m_halo.tif","cc197e6adf5d659335e7cf365c9849fbcf617b39bbab440e3663af1d58948a64"),
 "satellite/satellite_tb_rgb.tif":(SATGRM/"satellite_tb_rgb.tif","19c22073852147de5345aa61f99fc2a62aafbc22d44815b3a8a5a5d08814c5d6")}
SPECS={
 "grm-height":(GRM,"86cd3de8e5c7ec0b308d41e6789ca0b869095178e551dbef18d2d8c0a0bdc1c6",{"height_grm_native.f32":"e3e237f8a02ad5c8b805f3882dcbec03224ded333ed016daddd634a6dc3053b8","contours.geojson":"b4730b1f3318b4c0df2b3db464caf4fba897cf26fc4d5adcc9ff243d47f2ca0e","result.json":"5bde94c5e877854fe3118deac2781d4f97b8e9418ca15d23c3dabfadc03a436c"}),
 "grm-satellite":(SATGRM,"da435c9bb0fab020f4887b8e269a7fc23e387b1ee937a3271e9bc5d6dfddcb8d",{"satellite_grm.rgba":"ff926e676f0302a5b255b4323c4c47c15084eb68556d5d66108068e27924afa1","satellite_grm.png":"d7541ac08343cce167fea6b1d47c24375de4fd591c7f23f33656ad79604a2e31"})}
TB_PINS={"S04_03.tv4p":"e1d388e545e2ae679d9a988d725565480884acab6c09251fe6336faeb674fc8c","S04_03_000.v4d":"587af72467b21ea639050037b537074ed8daeda2b33d85767081123a5a99d78b","S04_03_001.v4d":"929bf16c48b534126223856c47ea318e0f77f3109762f98d0f8d8748c60382d2","S04_03.Cache/block_0000.cache":"902bb540baabd63c71aa5c61853400ddd2078a4f32923edf2ffd60e474cb5f9f","S04_03.Cache/block_0001.cache":"0d653d6c07471a60837587b686567ecd863e3d08f04dca2a9e7bb15ddb546b61","S04_03.Layers/default.tv4l":"5a3dc0abdd712415f01a30218df910388e4d642b407776182e110a6a5a0d76c4","S04_03.Shapes/default area.tv4s":"44dca5063b72320aa8cb64a47da1816d11e930490c51b42633c980418580fa5e"}
def need(ok,msg):g.need(ok,msg)
def stopped():need(not (ROOT/"stop.request").exists(),"stop requested")
def digest(p):return g.hashed(p)
@contextlib.contextmanager
def lock():
    # Reuse the deployed v02 worker lock; never mutate its existing synthetic state.
    with g.safe(OLD/"runner.lock").open("r+b") as f:
        f.seek(0)
        try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:raise b.Blocked("existing Worker lock held") from None
        try:yield
        finally:f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
def inputs():
    for k,(p,h) in INPUTS.items():need(digest(p)==h,"input mismatch "+k)
    for k,h in TB_PINS.items():need(digest(TB/k)==h,"TB staging changed "+k)
    return {k:h for k,(p,h) in INPUTS.items()}
def environment():
    need(sys.platform=="win32" and DATA==Path(r"D:\Zone80\Production\S04_03") and ROOT.name=="WorkerV03R1","fixed authorized sector root")
    for k,h in HELPERS.items():
        need(digest(ROOT/k)==h and digest(OLD/k)==h,"helper pin "+k)
    need(digest(DOTNET)=="56428a0bbb054f1b4a9d4fb221aa3c008b1a7579090d14a246294107f05acb66","dotnet pin")
    need(digest(Path(sys.executable).resolve())=="d4e19e9a33268fb0ce575a24ab2d4b85972524f1933df008a6befc14dce19fbd","python pin")
    need(shutil.disk_usage(ROOT).free>=512*1024**2,"low disk")
    return {"code":digest(Path(__file__)),"helpers":HELPERS,"dotnet":digest(DOTNET),"python":digest(Path(sys.executable).resolve())}
def snapshot():
    snap=ROOT/"snapshot.json"
    m={"schema":1,"sector":"S04_03","approved_scope":"one production sector; no bulk, placement or build","environment":environment(),"inputs":inputs(),"tb":TB_PINS}
    rt={}
    for key,(src,dll,expected) in SPECS.items():
        r=src/"bin/Debug/net11.0"
        files=g.tree(r)
        need(files["Probe.dll"]==dll and files["GameRealisticMap.dll"]=="f67cfc494ceb636294e93246471518ab2cdceb8effd46322c0065c574d70bd4e","native DLL pin "+key)
        rt[key]=files
    m["runtime"]=rt
    m["expected"]={k:v[2] for k,v in SPECS.items()}
    if not snap.exists():
        need(not (ROOT/"runtime").exists(),"incomplete snapshot, review")
        for key,(src,_,_) in SPECS.items():
            for rel,h in rt[key].items():g.copy(src/"bin/Debug/net11.0"/rel,ROOT/"runtime"/key/rel,h)
        g.atomic(snap,m)
    else:need(g.load(snap)==m,"snapshot changed; review, do not replay")
    for key in rt:need(g.tree(ROOT/"runtime"/key)==rt[key],"runtime copy changed")
    return b.digest(b.canonical(m))
def stage_dir(key):return ROOT/key
def output_files(key,output):
    files=g.tree(output);expected=SPECS[key][2]
    need(set(files)==set(expected),"native output file set "+key)
    if key!="grm-height":
        need(files==expected,"native output differs from accepted reference "+key)
        return files
    # GRM emits a parallel collection of lines in nondeterministic order.
    # Require identical full features, ordered vertices, properties and multiplicity.
    need(files["height_grm_native.f32"]==expected["height_grm_native.f32"],"height bytes mismatch")
    f=g.load(output/"contours.geojson")
    need(set(f)=={"type","features"} and f["type"]=="FeatureCollection" and len(f["features"])==3328,"contour collection")
    counts=collections.Counter(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False) for v in f["features"])
    canon=hashlib.sha256(json.dumps(sorted(counts.items()),separators=(",",":")).encode()).hexdigest()
    need(canon=="6654d946f6de60e036270469cd2de44b1958199e1f632edfb82bc9f2b71ddb8f","contour feature multiset mismatch")
    reference=GRM/"output"/"result.json"
    need(digest(reference)==expected["result.json"],"reference result changed")
    result=g.load(output/"result.json"); baseline=g.load(reference)
    need(result.get("contour_sha256")==files["contours.geojson"],"raw contour hash mismatch")
    baseline["contour_sha256"]=files["contours.geojson"]
    need(result==baseline,"height result semantics mismatch")
    return files
def verify(key,attempt,identity):
    need(re.fullmatch("attempt-[0-9a-f]{32}",attempt.name) and attempt.parent==stage_dir(key),"attempt identity")
    files=output_files(key,attempt/"output")
    e=g.load(attempt/"execution.json")
    need(e["stage"]==key and e["identity"]==identity and e["exit_code"]==0 and type(e["pid"]) is int and e["pid"]>0,"exit evidence")
    return {"stage":key,"identity":identity,"attempt":attempt.name,"execution_sha256":digest(attempt/"execution.json"),"files":files}
def recover(identity):
    marker=ROOT/"inflight.json"
    if not marker.exists():return
    rec=g.load(marker);key=rec.get("stage")
    need(key in SPECS and rec.get("identity")==identity and rec.get("protocol")=="production-win-job-v1" and re.fullmatch("attempt-[0-9a-f]{32}",rec.get("attempt","")),"unrecognized journal")
    need(rec.get("job")==jo.name(rec["attempt"]) and all(type(rec.get(k)) is int and rec[k]>0 for k in ("owner_pid","owner_birth","pid","birth")),"incomplete ownership; review")
    need(jo.owner_gone(rec["owner_pid"]) and jo.owner_gone(rec["pid"]),"previous owner or child still live")
    jo.wait_absent(rec["job"])
    p=stage_dir(key)/rec["attempt"];cur=stage_dir(key)/"current.json"
    if (p/"execution.json").exists():
        receipt=verify(key,p,identity);stopped()
        if cur.exists():need(g.load(cur)==receipt,"recovery pointer mismatch")
        else:g.atomic(cur,receipt)
        label="recovered"
    else:
        need(not cur.exists() and len(list(stage_dir(key).glob("attempt-*")))<2,"unresolved/budget exhausted")
        label="interrupted"
    jo.archive(g,marker,label);print("RECOVER",key,label,flush=True)
def execute(key,attempt,identity):
    marker=ROOT/"inflight.json";need(not marker.exists(),"unresolved journal")
    rec={"protocol":"production-win-job-v1","stage":key,"attempt":attempt.name,"identity":identity,"owner_pid":os.getpid(),"owner_birth":j.birth(j.current()),"job":jo.name(attempt.name)}
    g.atomic(marker,rec)
    job=pi=None;start=time.monotonic()
    try:
        C.set_last_error(0);job=j.create_job(None,rec["job"]);j.checked(job,"CreateJobObject")
        need(C.get_last_error()!=183,"job collision")
        lim=j.EXT();lim.basic.flags=0x2000;j.checked(j.set_job(job,9,C.byref(lim),C.sizeof(lim)),"SetInformationJobObject")
        inp=HEIGHT if key=="grm-height" else SAT/"satellite_10m_halo.tif"
        argv=[str(DOTNET),str(ROOT/"runtime"/key/"Probe.dll"),str(inp),str(attempt/"output")]
        with open(os.devnull,"rb") as i,(attempt/"stdout.log").open("xb") as o,(attempt/"stderr.log").open("xb") as e:
            handles=[msvcrt.get_osfhandle(f.fileno()) for f in (i,o,e)]
            try:
                for h in handles:os.set_handle_inheritable(h,True)
                pi=jo.create_child(job,argv,attempt,handles)
            finally:
                for h in handles:os.set_handle_inheritable(h,False)
            inside=W.BOOL();j.checked(j.in_job(pi.process,job,C.byref(inside)),"IsProcessInJob")
            need(inside.value and jo.active(job)==1,"membership before resume")
            rec.update(pid=int(pi.pid),birth=j.birth(pi.process));g.atomic(marker,rec)
            need(j.resume(pi.thread)==1,"resume")
            while True:
                w=j.wait(pi.process,50)
                if w==0:break
                need(w==258 and time.monotonic()-start<90,"native wait/timeout");stopped()
            ec=j.D();j.checked(j.get_exit(pi.process,C.byref(ec)),"GetExitCodeProcess")
            need(jo.active(job)==0,"descendant still running");rc=ec.value
    finally:
        if job:j.close(job)
        if pi:j.close(pi.thread);j.close(pi.process)
    jo.wait_absent(rec["job"])
    need(rc==0,"native nonzero exit "+str(rc))
    output_files(key,attempt/"output")
    need(snapshot()==identity,"input/runtime changed")
    g.atomic(attempt/"execution.json",{"stage":key,"identity":identity,"pid":rec["pid"],"exit_code":rc,"wall_seconds":time.monotonic()-start})
    return verify(key,attempt,identity)
def stage(key,identity):
    stopped();d=stage_dir(key);d.mkdir(exist_ok=True);cur=d/"current.json"
    if cur.exists():
        old=g.load(cur);need(re.fullmatch("attempt-[0-9a-f]{32}",old.get("attempt","")),"pointer path")
        need(verify(key,d/old["attempt"],identity)==old,"cached stage mismatch")
        print("SKIP verified",key,flush=True);return old
    need(len(list(d.glob("attempt-*")))<2,"retry budget exhausted "+key)
    need(g.available_ram()>=4*1024**3,"low available RAM")
    a=d/("attempt-"+uuid.uuid4().hex);a.mkdir()
    receipt=execute(key,a,identity);stopped();g.atomic(cur,receipt)
    jo.archive(g,ROOT/"inflight.json","completed")
    print("PASS native",key,flush=True);return receipt
def handoff(identity,receipts):
    stopped()
    grid=sm.Grid(8,10240000,(0,0),20000)
    need(grid.id(4,3)=="S04_03" and grid.bounds(4,3)==[40960000,30720000,51200000,40960000],"CC03 local grid")
    files=dict(INPUTS)
    for k,r in receipts.items():
        for rel,h in r["files"].items():files[k+"/"+rel]=(stage_dir(k)/r["attempt"]/"output"/rel,h)
    manifest={"schema":1,"sector":"S04_03","identity":identity,"crs":"EPSG:32635","datum":"EGM2008","epoch":"2021 working base","world_origin_m":["661777.1794401305","5667823.728932744"],"local_core_mm":grid.bounds(4,3),"neighbors":grid.neighbors(4,3),"height_step_m":20,"satellite_step_m":10,"files":{k:h for k,(_,h) in files.items()},"tb_staging":{"relative_to_sector":TB.relative_to(DATA).as_posix(),"files":TB_PINS,"status":"IMPORT_SAVE_PASS_RENDER_PENDING"},"complete":False,"blockers":["OSM 2021 archive unavailable","TB mapframe and visual render pending","surface/road/vegetation/building generation not run; placement/build not authorized"]}
    d=ROOT/"handoff";d.mkdir(exist_ok=True);cur=d/"current.json"
    if cur.exists():
        p=g.load(cur);need(re.fullmatch("attempt-[0-9a-f]{32}",p.get("attempt","")) and p.get("identity")==identity,"handoff pointer")
        a=d/p["attempt"];need(g.load(a/"manifest.json")==manifest and digest(a/"manifest.json")==p["manifest_sha256"] and g.tree(a/"files")==manifest["files"],"handoff cache mismatch")
        print("SKIP verified production handoff",flush=True);return p
    # File-only interrupted attempt can be recovered exactly; never overwrite it.
    for a in sorted(d.glob("attempt-*")):
        if (a/"manifest.json").is_file() and g.load(a/"manifest.json")==manifest and g.tree(a/"files")==manifest["files"]:
            p={"identity":identity,"attempt":a.name,"manifest_sha256":digest(a/"manifest.json")};g.atomic(cur,p);print("RECOVER handoff",flush=True);return p
    need(len(list(d.glob("attempt-*")))<2,"handoff retry budget exhausted")
    a=d/("attempt-"+uuid.uuid4().hex);a.mkdir()
    for rel,(src,h) in files.items():stopped();g.copy(src,a/"files"/rel,h)
    need(g.tree(a/"files")==manifest["files"] and snapshot()==identity,"handoff changed")
    g.atomic(a/"manifest.json",manifest);stopped()
    p={"identity":identity,"attempt":a.name,"manifest_sha256":digest(a/"manifest.json")};g.atomic(cur,p)
    print("PASS production handoff",len(files),"files",flush=True);return p
def main():
    need(len(sys.argv)==1,"fixed profile, no arbitrary command")
    environment()
    with lock():
        stopped();identity=snapshot();recover(identity)
        # Reuse already accepted native GM data. Actual native GRM child executions
        # are first-time Worker orchestration; verified checkpoints skip on resume.
        print("SKIP verified GM height and satellite (immutable existing outputs)",flush=True)
        rs={k:stage(k,identity) for k in SPECS}
        p=handoff(identity,rs)
        status={"sector":"S04_03","status":"PARTIAL","identity":identity,"gm_height":"VERIFIED_EXISTING","gm_satellite":"VERIFIED_EXISTING","grm_height":"PASS","grm_satellite":"PASS","handoff":p,"tb_import_save":"VERIFIED_EXISTING","tb_render":"BLOCKED_PENDING_MAPFRAME","osm_2021":"BLOCKED_ACCESS","surfaces_roads_objects":"NOT_RUN","completed_tiles":0,"other_63":"NOT_AUTHORIZED"}
        old=ROOT/"status.json"
        if old.exists():need(g.load(old)==status,"status mismatch")
        else:g.atomic(old,status)
        print(json.dumps(status,indent=2),flush=True)
if __name__=="__main__":
    try:main()
    except (b.Blocked,OSError,ValueError,TypeError,KeyError,RuntimeError) as e:
        print("BLOCKED:",e,file=sys.stderr,flush=True);raise SystemExit(2)
