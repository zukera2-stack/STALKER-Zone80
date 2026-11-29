"""Stage 1 GIS production, existing Worker v03R1, only authorized S04_03."""
import json, os, re, subprocess, sys, time, uuid
from decimal import Decimal as D
from pathlib import Path
import production_resume as worker
import source_cache_run as cache
import pipeline_gate as g
ROOT=worker.ROOT
GM=Path(r"C:\Program Files\GlobalMapper26.2_64bit\global_mapper.exe")
PS=Path(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")
GM_SHA="71097e955b206db28c2b37fb3afc1c98d38ac8926c3984dccacdf224d00c89a0"
PINS={
 "height":{"height_tb.asc":"height/height_tb.asc","height_grm.asc":"height/height_grm.asc","height_tb.tif":"height/height_tb.tif","height_tb_halo.tif":"height/height_tb_halo.tif","height_tb.prj":"height/height_tb.prj","height_grm.prj":"height/height_grm.prj","height_tb_halo.prj":"height/height_tb.prj"},
 "satellite":{"satellite_10m.tif":"satellite/satellite_10m.tif","satellite_10m_halo.tif":"satellite/satellite_10m_halo.tif"},
 "rgb24":{"satellite_tb_rgb.tif":"satellite/satellite_tb_rgb.tif"}}
def need(ok,msg):worker.need(ok,msg)
def gm_processes():
    cmd="$ErrorActionPreference='Stop'; @(Get-Process -Name global_mapper -ErrorAction SilentlyContinue)|ForEach-Object { if($_.Path -ne '"+str(GM)+"'){throw 'unexpected GM process'}; '{0}|{1}|{2}' -f $_.Id,$_.StartTime.ToUniversalTime().Ticks,($_.MainWindowTitle -match 'REGISTERED') }"
    p=subprocess.run([str(PS),"-NoProfile","-NonInteractive","-Command",cmd],capture_output=True,timeout=10,check=True)
    return sorted(p.stdout.decode("ascii").strip().splitlines())
def quote(p):
    p=str(g.safe(p));need('"' not in p and '\n' not in p and '\r' not in p,"path")
    return '"'+p+'"'
def bounds(v):
    return '"'+",".join(str(x) for x in v)+'"'
def build_script(kind,folder,tile,src,upstream):
    w,s,e,n=map(D,tile["projected_core_m"])
    need(e-w==n-s==10240,"tile dimensions")
    def imp(p):return "IMPORT FILENAME="+quote(p)+" TYPE=GEOTIFF"
    def height(name,typ,bb):
        return "EXPORT_ELEVATION FILENAME="+quote(folder/name)+" TYPE="+typ+" GLOBAL_BOUNDS="+bounds(bb)+' SPATIAL_RES="20,20" ELEV_UNITS=METERS '+('SAMPLE_TYPE="F32" COMPRESSION=NONE ' if typ=="GEOTIFF" else "")+"GEN_PRJ_FILE=YES OVERWRITE_EXISTING=NO"
    def raster(name,bb,pixels,alpha,method):
        return "EXPORT_RASTER FILENAME="+quote(folder/name)+" TYPE=GEOTIFF GLOBAL_BOUNDS="+bounds(bb)+f' PIXEL_SIZE="{pixels}x{pixels}" SAMPLING_METHOD={method} COMPRESSION=NONE BG_TRANSPARENT={alpha} FILL_GAPS=NO INC_VECTOR_DATA=NO SAVE_SCALE_AND_LEGEND=NO GEN_PRJ_FILE=YES GEN_WORLD_FILE=YES OVERWRITE_EXISTING=NO SNAP_BOUNDS_TO_SPACING=NO'
    proj='LOAD_PROJECTION PROJ="EPSG:32635"'
    if kind=="height":
        bb=[w+10,s+10,e-10,n-10]
        lines=[imp(src["copdem-glo30-public-2021-n51e029"]),imp(src["copdem-glo30-public-2021-n51e030"]),proj,height("height_tb.asc","ARCASCIIGRID",bb),height("height_tb.tif","GEOTIFF",bb),height("height_grm.asc","ARCASCIIGRID",[w,s,e-20,n-20]),height("height_tb_halo.tif","GEOTIFF",[w-10,s-10,e+10,n+10])]
    elif kind=="satellite":
        lines=[imp(src["sentinel2-s2b-t35uqt-20210815-tci"]),proj,raster("satellite_10m.tif",[w,s,e,n],1024,"YES","BILINEAR"),raster("satellite_10m_halo.tif",[w-20,s-20,e+20,n+20],1028,"YES","BILINEAR")]
    else:
        need(kind=="rgb24" and upstream is not None,"rgb upstream")
        lines=[imp(upstream/"satellite_10m.tif"),proj,raster("satellite_tb_rgb.tif",[w,s,e,n],1024,"NO","NEAREST_NEIGHBOR")]
    return "\n".join(["GLOBAL_MAPPER_SCRIPT VERSION=1.00 LOG_ERRLOG_MESSAGES=YES","SET_LOG_FILE FILENAME="+quote(folder/"gm.log")+" APPEND_TO_FILE=NO","LOG_MESSAGE ZONE80_STAGE1_"+kind+"_BEGIN",*lines,"LOG_MESSAGE ZONE80_STAGE1_"+kind+"_END",""])
def verify(kind,a,identity):
    r=g.load(a/"execution.json")
    need(r["identity"]==identity and r["kind"]==kind and r["exit"]==0 and r["owner_before"]==r["owner_after"],"execution receipt")
    files={}
    for name,key in PINS[kind].items():
        h=g.hashed(a/name);need(h==worker.INPUTS[key][1],"strict reference mismatch "+name+" "+h)
        files[name]=h
    # Compare all projection and world-file sidecars against the original accepted exports.
    if kind!="height":
        base=worker.SAT if kind=="satellite" else worker.SATGRM
        for name in PINS[kind]:
            for ext in (".prj",".tfw"):
                rel=Path(name).with_suffix(ext).name
                h=g.hashed(a/rel);need(h==g.hashed(base/rel),"sidecar mismatch "+rel);files[rel]=h
    log=(a/"gm.log").read_text(encoding="utf-8-sig",errors="replace")
    need("ZONE80_STAGE1_"+kind+"_END" in log,"missing native end log")
    # Explicit error lines fail; generic informational messages are not evidence of failure.
    need(not re.search(r"(?im)^\s*(?:ERROR|FATAL)\b",log),"native error log")
    return {"kind":kind,"identity":identity,"attempt":a.name,"files":files,"execution_sha256":g.hashed(a/"execution.json"),"gms_sha256":g.hashed(a/"export.gms"),"log_sha256":g.hashed(a/"gm.log")}
def stage(kind,identity,tile,src,upstream=None):
    worker.stopped();d=ROOT/"gm-stage1"/kind;d.mkdir(parents=True,exist_ok=True)
    p=d/"current.json"
    if p.exists():
        r=g.load(p);need(re.fullmatch("attempt-[0-9a-f]{32}",r["attempt"]),"pointer")
        need(verify(kind,d/r["attempt"],identity)==r,"cached GM result mismatch")
        print("SKIP verified native GM",kind,flush=True);return d/r["attempt"],r
    need(not list(d.glob("attempt-*")),"previous GM attempt unresolved; review, no blind replay "+kind)
    before=gm_processes();need(len(before)==1 and before[0].endswith("|True"),"expected registered owner GM only")
    a=d/("attempt-"+uuid.uuid4().hex);a.mkdir()
    gms=a/"export.gms"
    with gms.open("x",encoding="ascii",newline="\n") as f:f.write(build_script(kind,a,tile,src,upstream))
    rec={"identity":identity,"kind":kind,"owner_before":before,"worker_pid":os.getpid(),"script_sha256":g.hashed(gms)}
    g.atomic(a/"intent.json",rec)
    start=time.monotonic()
    with (a/"process.log").open("xb") as log:
        proc=subprocess.Popen([str(GM),str(gms)],cwd=a,stdout=log,stderr=subprocess.STDOUT)
        need(str(proc.pid)!=before[0].split("|")[0],"batch is owner")
        g.atomic(a/"child.json",{"pid":proc.pid,"intent":rec})
        # Bounded batch wait. Timeout or interruption preserves the journal; do not kill or replay an uncertain native process.
        rc=proc.wait(timeout=90)
    after=gm_processes()
    rec.update(pid=proc.pid,exit=rc,owner_after=after,wall_seconds=time.monotonic()-start)
    g.atomic(a/"execution.json",rec)
    need(rc==0 and before==after,"GM exit/owner session")
    r=verify(kind,a,identity);worker.stopped()
    g.atomic(p,r);print("PASS native GM",kind,rec["wall_seconds"],flush=True);return a,r
def main():
    need(len(sys.argv)==1,"one authorized sector only")
    cache.main()
    with worker.lock():
        worker.stopped();base=worker.snapshot()
        need(g.hashed(GM)==GM_SHA and g.hashed(PS)=="9785001b0dcf755eddb8af294a373c0b87b2498660f724e76c4d53f9c217c7a3","host pin")
        index=g.load(ROOT/"source-cache.json");queue=g.load(ROOT/"sector-queue.json")
        need(queue["source_index_sha256"]==g.hashed(ROOT/"source-cache.json"),"queue source index")
        authorized=[t for t in queue["sectors"] if t["authorized"]]
        need(len(authorized)==1 and authorized[0]["id"]=="S04_03","scope")
        tile=authorized[0]
        # Cache verifies every source SHA and header before execution. No new download.
        src={r["id"]:g.safe(cache.ZONE/r["local_path"]) for r in index["sources"]}
        need(set(src)==set(tile["dem_cache_candidate"]+tile["satellite"]),"sources")
        identity=worker.b.digest(worker.b.canonical({"base":base,"code":g.hashed(Path(__file__)),"queue":g.hashed(ROOT/"sector-queue.json"),"source":g.hashed(ROOT/"source-cache.json"),"gm":GM_SHA}))
        _,h=stage("height",identity,tile,src)
        sat,s=stage("satellite",identity,tile,src)
        _,rgb=stage("rgb24",identity,tile,src,sat)
        need([cache.source(x) for x in cache.SRC]==index["sources"],"source changed")
        need(worker.snapshot()==base,"upstream changed")
        report={"stage":"1_GEODATA","sector":"S04_03","status":"PARTIAL_OSM_BLOCKED","identity":identity,"gm_height":h,"gm_satellite":s,"gm_rgb24":rgb,"osm":{"status":"BLOCKED_ACCESS","epoch":"2021-08-15","reason":"No authorized archive extract or API key. Prior Overpass 406/ohsome 403; no replay.","required_input":"authorized 2021 archive extract with provenance, CRS, complete bounds and topology/IDs; validate before GRM"},"source_acquisition":"REUSED_VERIFIED_CACHE","other_63":"NOT_AUTHORIZED"}
        cache.publish(ROOT/"stage1-status.json",report)
        print("PASS native GIS raster preparation; PARTIAL OSM access",flush=True)
        print(json.dumps(report,indent=2),flush=True)
if __name__=="__main__":
    try:main()
    except (worker.b.Blocked,OSError,ValueError,TypeError,KeyError,RuntimeError,subprocess.SubprocessError) as e:
        print("BLOCKED:",e,file=sys.stderr,flush=True);raise SystemExit(2)
