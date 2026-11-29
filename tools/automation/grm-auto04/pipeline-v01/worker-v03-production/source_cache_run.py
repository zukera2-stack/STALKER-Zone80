"""Shared source-cache index and CC03 read-only world queue; no acquisition/export."""
import hashlib, json, os, re, sys, struct
from decimal import Decimal
from pathlib import Path
import production_resume as worker
import pipeline_gate as g
import sector_manager as sm
ROOT=worker.ROOT
DATA=worker.DATA
ZONE=DATA.parent.parent
HEIGHT=worker.HEIGHT
SAT=worker.SAT
SRC=[
 ("copdem-glo30-public-2021-n51e029",HEIGHT/"N51E029.tif",30918029,"d836cb4dad8295a02e4c8cf486233a48f55642564e794bd87252fad7a6626ac2",4326,2,(2400,3600),(29.,52.),"GLO30 EGM2008 DSM"),
 ("copdem-glo30-public-2021-n51e030",ZONE/"P01_COPDEM_be0c722e9cd84473b9faa6e99cb66e8b"/"source.tif",30150198,"8c36a00f0dee9b5092ace65aefff6888d32f978a8b6f582e949b31c070970380",4326,2,(2400,3600),(30.,52.),"GLO30 EGM2008 DSM"),
 ("sentinel2-s2b-t35uqt-20210815-tci",SAT/"TCI.tif",296149381,"7f6bd8d257daf58f521e59421c372b6c57119ede5c772af976024b574297e53b",32635,1,(10980,10980),(699960.,5800020.),"Sentinel-2 working RGB 2021-08-15"),
 ("sentinel2-s2b-t35uqt-20210815-scl",SAT/"SCL.tif",2334822,"ad674e5a99fc5a9c8e4005b7162b07653705fbf958aaf4e28a9251f34813e5bc",32635,1,(5490,5490),(699960.,5800020.),"Sentinel-2 classification 2021-08-15")]
def need(ok,msg):worker.need(ok,msg)
def source(row):
    name,p,size,expected,epsg,raster_type,dims,origin,description=row
    p=g.safe(p);need(p.is_file() and p.stat().st_size==size,"source size "+name)
    # Stream exact original bytes, including the 296 MB COG; no source copies.
    sha=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):sha.update(chunk)
    need(sha.hexdigest()==expected,"source SHA "+name)
    with p.open("rb") as f:
        def read_at(off,n):
            need(0<=off<=size and 0<=n<=65536 and off+n<=size,"TIFF offset")
            f.seek(off);x=f.read(n);need(len(x)==n,"TIFF truncated");return x
        h=read_at(0,8)
        need(h[:2] in (b"II",b"MM"),"TIFF byte order")
        bo="<" if h[:2]==b"II" else ">"
        magic,off=struct.unpack(bo+"HI",h[2:]);need(magic==42,"classic TIFF")
        n=struct.unpack(bo+"H",read_at(off,2))[0];need(n<=100,"IFD entries")
        tags={}
        for i in range(n):
            entry=read_at(off+2+i*12,12);k,ty,c,v=struct.unpack(bo+"HHII",entry)
            if k not in (256,257,33550,33922,34735):continue
            fmt={3:"H",4:"I",12:"d"}.get(ty)
            need(fmt is not None and 0<c<=1000,"tag shape")
            sz=struct.calcsize(bo+str(c)+fmt)
            tags[k]=struct.unpack(bo+str(c)+fmt,entry[8:8+sz] if sz<=4 else read_at(v,sz))
        need(tags[256]+tags[257]==dims,"native dimensions "+name)
        keys=tags[34735];geo={k:v for k,l,c,v in zip(keys[4::4],keys[5::4],keys[6::4],keys[7::4]) if l==0 and c==1}
        need(geo.get(1025)==raster_type and geo.get(2048 if epsg==4326 else 3072)==epsg,"source CRS/type "+name)
        tie=tags[33922];scale=tags[33550]
        need(tie[:5]==(0.,0.,0.,*origin),"native origin "+name)
        if epsg==32635:
            step=10 if "tci" in name else 20
            need(scale[:2]==(float(step),float(step)),"source pixel scale")
        else:
            need(abs(scale[0]-1/2400)<1e-10 and abs(scale[1]-1/3600)<1e-10,"source angular grid")
    return {"id":name,"local_path":p.relative_to(ZONE).as_posix(),"bytes":size,"sha256":expected,"crs":"EPSG:"+str(epsg),"pixel_type":"Point" if raster_type==2 else "Area","dimensions":list(dims),"tiepoint":list(origin),"pixel_scale":list(scale[:2]),"description":description}
def publish(path,value):
    if path.exists():need(g.load(path)==value,"existing index differs; review")
    else:g.atomic(path,value)
def main():
    need(len(sys.argv)==1,"no arbitrary source or tile")
    worker.main()
    with worker.lock():
        worker.stopped();identity=worker.snapshot()
        records=[source(r) for r in SRC]
        need(len({r["sha256"] for r in records})==len(records),"duplicate source identity")
        index={"schema":1,"scope":"local original source index, no new acquisition","identity":identity,"sources":records,"total_bytes":sum(x["bytes"] for x in records),"dem_nominal_wgs84_union":[29,51,31,52],"dem_world_geometric_coverage_candidate":True,"dem_world_nodata_verified":False,"satellite_footprint":"actual per-sector coverage and cloud QC required; not rectangular-envelope acceptance"}
        # CC03 logical queue; exact native decimal origin retained outside integer-mm logical offsets.
        grid=sm.Grid(8,10240000,(0,0),20000)
        W=Decimal("661777.1794401305");S=Decimal("5667823.728932744")
        q=[]
        for c,r in grid.sectors():
            sid=grid.id(c,r);xy=grid.bounds(c,r)
            projected=[str((W if i%2==0 else S)+Decimal(v)/1000) for i,v in enumerate(xy)]
            q.append({"id":sid,"core_local_mm":xy,"projected_core_m":projected,"neighbors":grid.neighbors(c,r),"authorized":sid=="S04_03","state":"PARTIAL" if sid=="S04_03" else "NOT_AUTHORIZED","dem_cache_candidate":[records[0]["id"],records[1]["id"]],"coverage_verified":sid=="S04_03","satellite":([records[2]["id"],records[3]["id"]] if sid=="S04_03" else None)})
        need(len(q)==64 and sum(x["authorized"] for x in q)==1 and sum(len(x["neighbors"]) for x in q)==224,"CC03 queue geometry")
        status=g.load(ROOT/"status.json")
        need(status["identity"]==identity and status["completed_tiles"]==0,"base status")
        # Previous native TB attempt was stopped before opening or changing a project.
        a=ROOT/"tb-reopen"/"attempt-ebc65a4a6d9f46989d203eae1ecd1601"
        own=g.load(a/"owned-editor.json")
        need(own["pid"]==27580 and own["ticks"]==639315632867588297 and worker.jo.owner_gone(27580),"TB attempt ownership/live")
        core=g.tree(a/"TBProject");core.pop("Dialogs_new.vdat",None)
        need(core==worker.TB_PINS,"failed TB attempt core changed")
        need(not (a/"ACTION.txt").exists() and not (a/"native-result.json").exists() and not (ROOT/"tb-reopen"/"current.json").exists(),"unexpected TB stage state")
        resolution={"status":"BLOCKED_NO_FOREGROUND","attempt":a.name,"editor_closed":True,"original_and_attempt_core_unchanged":True,"native_open":"NOT_RUN","next":"Require authorized free foreground editor, use existing UIA open route; no blind replay","evidence":{"execution_log":g.hashed(a/"execution.log"),"restore_log":g.hashed(a/"fb1ececc33d84661a23b98e7d68f1596"/"CHILD.log")}}
        queue={"schema":1,"world_crs":"EPSG:32635","world_origin_m":[str(W),str(S)],"world_size_m":81920,"logical_sectors":64,"authorized_sectors":1,"completed_sectors":0,"source_index_sha256":hashlib.sha256(worker.b.canonical(index)+b"\n").hexdigest(),"sectors":q}
        worker.stopped()
        publish(ROOT/"source-cache.json",index)
        publish(ROOT/"sector-queue.json",queue)
        publish(ROOT/"tb-reopen"/"resolution.json",resolution)
        summary={**status,"source_cache":"PASS_ORIGINAL_HASH_AND_HEADER","source_count":len(records),"queue":"64 planned / 1 authorized / 0 complete","tb_fresh_reopen":"BLOCKED_NO_FOREGROUND","tb_attempt_resolution":resolution,"source_cache_sha256":g.hashed(ROOT/"source-cache.json"),"sector_queue_sha256":g.hashed(ROOT/"sector-queue.json")}
        publish(ROOT/"production-status.json",summary)
        print("PASS original source cache",len(records),"files",index["total_bytes"],"bytes; 64 logical queue entries, one authorized",flush=True)
        print("PARTIAL TB reopen blocked, no project changed; OSM archive blocked",flush=True)
        print(json.dumps(summary,indent=2),flush=True)
if __name__=="__main__":
    try:main()
    except (worker.b.Blocked,OSError,ValueError,TypeError,KeyError,RuntimeError) as e:
        print("BLOCKED:",e,file=sys.stderr,flush=True);raise SystemExit(2)
