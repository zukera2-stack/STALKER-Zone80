"""Stage 1 single entry: reuse verified GIS; restore only known originals; intake authorized historical XML."""
import datetime as dt, json, os, re, subprocess, sys, time, uuid
from pathlib import Path
import xml.etree.ElementTree as ET
import production_resume as worker
import source_cache_run as cache
import stage1_geodata as gis
import pipeline_gate as g
ROOT=worker.ROOT
INBOX=ROOT/"OSM_2021_INBOX"
EPOCH="2021-08-15T00:00:00Z"
URLS={
"copdem-glo30-public-2021-n51e029":"https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N51_00_E029_00_DEM/Copernicus_DSM_COG_10_N51_00_E029_00_DEM.tif",
"copdem-glo30-public-2021-n51e030":"https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N51_00_E030_00_DEM/Copernicus_DSM_COG_10_N51_00_E030_00_DEM.tif",
"sentinel2-s2b-t35uqt-20210815-tci":"https://e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com/sentinel-2-c1-l2a/35/U/QT/2021/8/S2B_T35UQT_20210815T085845_L2A/TCI.tif",
"sentinel2-s2b-t35uqt-20210815-scl":"https://e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com/sentinel-2-c1-l2a/35/U/QT/2021/8/S2B_T35UQT_20210815T085845_L2A/SCL.tif"}
def need(ok,msg):worker.need(ok,msg)
def restore_known():
    with worker.lock():
        worker.stopped();worker.environment()
        need(g.hashed(gis.GM)==gis.GM_SHA,"GM pin")
        for row in cache.SRC:
            name,p,size,*_=row
            p=g.safe(p)
            if p.exists():
                cache.source(row);print("SOURCE HIT",name,flush=True);continue
            # Only original exact owner-approved sources; no discovery or arbitrary URL.
            d=ROOT/"source-recovery"/name;d.mkdir(parents=True,exist_ok=True)
            need(not list(d.glob("attempt-*")),"previous acquisition unresolved; no blind replay "+name)
            before=gis.gm_processes();need(len(before)==1 and before[0].endswith("|True"),"owner GM")
            need(p.parent.is_dir(),"original directory absent; review")
            a=d/("attempt-"+uuid.uuid4().hex);a.mkdir()
            candidate=a/"original.tif"
            script=a/"acquire.gms"
            text="\n".join(["GLOBAL_MAPPER_SCRIPT VERSION=1.00 LOG_ERRLOG_MESSAGES=YES","SET_LOG_FILE FILENAME="+gis.quote(a/"gm.log")+" APPEND_TO_FILE=NO","IMPORT FILENAME="+gis.quote(candidate)+' SOURCE_URL="'+URLS[name]+'" TYPE=GEOTIFF',"LOG_MESSAGE SOURCE_RECOVERY_END",""])
            script.write_text(text,encoding="ascii")
            g.atomic(a/"intent.json",{"source":name,"sha256":row[3],"bytes":size,"worker_pid":os.getpid(),"owner":before})
            with (a/"process.log").open("xb") as log:
                proc=subprocess.Popen([str(gis.GM),str(script)],cwd=a,stdout=log,stderr=subprocess.STDOUT)
                need(str(proc.pid)!=before[0].split("|")[0],"batch identity")
                g.atomic(a/"child.json",{"pid":proc.pid})
                rc=proc.wait(timeout=180)
            need(rc==0 and gis.gm_processes()==before,"acquisition exit/owner")
            need("SOURCE_RECOVERY_END" in (a/"gm.log").read_text(encoding="utf-8-sig",errors="replace"),"native end marker")
            candidate_row=(name,candidate,*row[2:])
            cache.source(candidate_row)
            worker.stopped();need(not p.exists(),"source appeared")
            os.rename(candidate,p) # same drive; Windows fails if destination exists
            cache.source(row)
            g.atomic(a/"restored.json",{"source":name,"sha256":row[3],"bytes":size,"pid":proc.pid})
            print("RESTORED verified original",name,flush=True)
def parse_time(s):
    v=dt.datetime.fromisoformat(s.replace("Z","+00:00"));need(v.tzinfo is not None,"timestamp offset required");return v
def xml_validate(p,m):
    need(g.hashed(p)==m["sha256"] and p.stat().st_size<=30_000_000,"OSM XML identity/size")
    data=p.read_bytes().decode("utf-8-sig",errors="strict")
    # No DTD/entity declarations, no external resolution, no compressed or current data.
    need("<!DOCTYPE" not in data.upper() and "<!ENTITY" not in data.upper(),"unsafe XML")
    root=ET.fromstring(data);need(root.tag=="osm" and root.get("version")=="0.6","OSM 0.6 XML required")
    counts={"node":0,"way":0,"relation":0};ids=set();refs=[];epoch=parse_time(EPOCH)
    for x in root:
        if x.tag=="bounds":continue
        need(x.tag in counts,"unexpected OSM element "+x.tag)
        oid=x.get("id","");need(re.fullmatch("[1-9][0-9]{0,18}",oid) is not None,"original positive OSM ID")
        key=(x.tag,oid);need(key not in ids,"duplicate OSM ID");ids.add(key);counts[x.tag]+=1
        need(x.get("visible","true")=="true" and re.fullmatch("[1-9][0-9]*",x.get("version","")) is not None,"not a visible version")
        need(x.get("timestamp") and parse_time(x.get("timestamp"))<=epoch,"missing or post-epoch version")
        if x.tag=="node":
            lat=float(x.get("lat","nan"));lon=float(x.get("lon","nan"))
            need(-90<=lat<=90 and -180<=lon<=180,"node coordinate")
        if x.tag=="way":
            nd=x.findall("nd");need(len(nd)>=2,"degenerate way")
            refs.extend(("node",z.get("ref")) for z in nd)
        if x.tag=="relation":
            members=x.findall("member");need(bool(members),"empty relation")
            for z in members:
                need(z.get("type") in counts and z.get("role") is not None,"relation member/role")
                refs.append((z.get("type"),z.get("ref")))
        tags=[z.get("k") for z in x.findall("tag")]
        need(None not in tags and len(set(tags))==len(tags) and all(z.get("v") is not None for z in x.findall("tag")),"tag fields")
    need(counts["node"]>0 and counts["way"]>0 and all(r in ids for r in refs),"missing OSM dependencies")
    need(g.hashed(p)==m["sha256"],"source changed")
    return counts
NATIVE_SHA="57c375c834cfd8598082d2265e8f5e70fda673430b78f7fa7d2a0a8000e79a24"
def intake():
    manifest=INBOX/"manifest.json";p=INBOX/"archive.xml"
    if not manifest.exists() and not p.exists():
        return {"status":"BLOCKED_ARCHIVE_MISSING","epoch":EPOCH,"reason":"Approved historical extract absent; no denied endpoint replay"}
    need(manifest.is_file() and p.is_file(),"incomplete OSM inbox")
    m=g.load(manifest)
    need(set(m)=={"schema","sector","snapshot_utc","format","crs","license","source","sha256","coverage_wgs84","coverage_evidence"},"manifest keys")
    need(m["schema"]==1 and m["sector"]=="S04_03" and m["snapshot_utc"]==EPOCH and m["format"]=="OSM_XML_0.6" and m["crs"]=="EPSG:4326" and m["license"]=="ODbL-1.0","archive contract")
    need(re.fullmatch("[0-9a-f]{64}",m["sha256"]) is not None and isinstance(m["source"],str) and len(m["source"].strip())>=8 and isinstance(m["coverage_evidence"],str) and len(m["coverage_evidence"].strip())>=12,"provenance")
    box=m["coverage_wgs84"];need(isinstance(box,list) and len(box)==4 and all(type(v) in (float,int) for v in box),"coverage bounds")
    need(-180<=box[0]<=29.90 and -90<=box[1]<=51.39 and 30.08<=box[2]<=180 and 51.51<=box[3]<=90,"coverage declaration")
    counts=xml_validate(p,m)
    # Native readback is a consumer check, not a reconstruction or proof of historical completeness.
    exe=ROOT/"osm-native"/"bin/Debug/net11.0/NativeOsm.dll"
    need(g.hashed(exe)==NATIVE_SHA and g.hashed(exe.parent/"GameRealisticMap.dll")=="f67cfc494ceb636294e93246471518ab2cdceb8effd46322c0065c574d70bd4e","native loader pin")
    need(g.tree(exe.parent)==g.load(ROOT/"osm-native"/"runtime-pins.json"),"native runtime changed")
    r=subprocess.run([str(worker.DOTNET),str(exe),str(p),m["sha256"]],capture_output=True,timeout=60,check=True)
    native=json.loads(r.stdout)
    need(native=={"nodes":counts["node"],"ways":counts["way"],"relations":counts["relation"],"sha256":m["sha256"]},"native OSM count mismatch")
    return {"status":"VALIDATED_XML_NATIVE_READBACK_COVERAGE_REVIEW_REQUIRED","epoch":EPOCH,"source_sha256":m["sha256"],"manifest_sha256":g.hashed(manifest),"counts":counts,"attribution":"© OpenStreetMap contributors, ODbL 1.0","coverage":"provider declaration checked; actual completeness requires source review"}
def main():
    need(len(sys.argv)==1,"one authorized sector only")
    restore_known()
    gis.main()
    with worker.lock():
        worker.stopped();r=intake();base=g.load(ROOT/"stage1-status.json")
        # New receipt is immutable per input identity, not a rewrite of earlier status.
        v={"stage":"1_GEODATA","sector":"S04_03","raster":"PASS","osm":r,"status":"PARTIAL","prior_stage_sha256":g.hashed(ROOT/"stage1-status.json"),"other_63":"NOT_AUTHORIZED"}
        d=ROOT/"stage1-intake";d.mkdir(exist_ok=True)
        key=worker.b.digest(worker.b.canonical(v))
        cache.publish(d/(key+".json"),v)
        pointer=ROOT/"stage1-current.json"
        current={"receipt":key+".json","sha256":g.hashed(d/(key+".json"))}
        if not pointer.exists() or g.load(pointer)!=current:g.atomic(pointer,current)
        print(json.dumps(v,indent=2),flush=True)
if __name__=="__main__":
    try:main()
    except (worker.b.Blocked,OSError,ValueError,TypeError,KeyError,RuntimeError,ET.ParseError,subprocess.SubprocessError) as e:
        print("BLOCKED:",e,file=sys.stderr,flush=True);raise SystemExit(2)
