"""Single supported entry for S04_03 stock native GRM render.
No custom surface rendering, no historical inbox, no raw OSM handoff or placement.
Keep earlier measured receipts immutable. Only native renderer and reviewed builders.
"""
import hashlib, json, re, sys, struct, collections, zlib
from pathlib import Path
# New v04 input migration is a mode of this Worker entrypoint, not another scheduler.
if __name__=="__main__" and len(sys.argv)>1 and sys.argv[1]=="--prepare-v04":
    from v04_migration import main as migration_main
    raise SystemExit(migration_main(sys.argv[2:]))
import production_resume as worker
import source_cache_run as cache
import stage1_geodata as gis
import stage2_run as assets
import pipeline_gate as g

ROOT=worker.ROOT
D=ROOT/"osm-current"
RAW_SHA="9a2dadfff721dc236d48ded1a88a569aeec1e69ae8775f29a6def3ccd0221db3"
def need(ok,msg):worker.need(ok,msg)
def png_rgba(p):
    data=p.read_bytes();need(data[:8]==b"\x89PNG\r\n\x1a\n","PNG signature");off=8;chunks=[];seen=False;done=False
    while off<len(data):
        size=struct.unpack_from(">I",data,off)[0];t=data[off+4:off+8];payload=data[off+8:off+8+size]
        need(off+12+size<=len(data) and zlib.crc32(t+payload)&0xffffffff==struct.unpack_from(">I",data,off+8+size)[0],"PNG CRC")
        if t==b"IHDR":
            need(not seen and struct.unpack(">IIBBBBB",payload)==(N,N,8,6,0,0,0),"PNG format");seen=True
        elif t==b"IDAT":chunks.append(payload)
        elif t==b"IEND":done=True;break
        off+=12+size
    need(seen and done and chunks,"PNG chunks")
    raw=zlib.decompress(b"".join(chunks));stride=N*4
    need(len(raw)==N*(stride+1),"PNG decoded size")
    prev=bytearray(stride);out=bytearray()
    for y in range(N):
        f=raw[y*(stride+1)];row=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
        need(f in range(5),"PNG filter")
        for i in range(stride):
            a=row[i-4] if i>=4 else 0;b=prev[i];c=prev[i-4] if i>=4 else 0
            if f==1:v=a
            elif f==2:v=b
            elif f==3:v=(a+b)//2
            elif f==4:
                p=a+b-c;pa,pb,pc=abs(p-a),abs(p-b),abs(p-c)
                v=a if pa<=pb and pa<=pc else b if pb<=pc else c
            else:v=0
            row[i]=(row[i]+v)&255
        out.extend(row);prev=row
    return bytes(out)

N=1024
RENDER=ROOT/"native-render"
EXE=RENDER/"bin/Debug/net11.0/NativeRender.dll"
NATIVE_SHA="cb618c7d2854de666238a167452f43a480876b48679ef13e12e3e407c999f142"
CS_SHA="a5f4083cd483f8293f86c9ef402640b036493a7d243dd5ffddb48e3cffe30046"
H_SHA="e3e237f8a02ad5c8b805f3882dcbec03224ded333ed016daddd634a6dc3053b8"
S_SHA="ff926e676f0302a5b255b4323c4c47c15084eb68556d5d66108068e27924afa1"
def native_input(key,name,sha):
    d=ROOT/key;p=g.load(d/"current.json")
    need(re.fullmatch("attempt-[0-9a-f]{32}",p["attempt"]),"native input pointer")
    a=d/p["attempt"]
    need(g.tree(a/"output")==p["files"] and p["files"][name]==sha and g.hashed(a/"execution.json")==p["execution_sha256"],"native input receipt")
    return a/"output"/name
def render_qc(out,cat):
    result=g.load(out/"result.json")
    need(result["status"]=="PASS_STOCK_RENDERER_NATURAL_SCOPE" and result["width"]==result["height"]==N and result["pixel_m"]==10 and result["full_geography"] is False and result["placement"] is False,"native render contract")
    raw=(out/"idmap.rgba").read_bytes()
    need(len(raw)==N*N*4 and hashlib.sha256(raw).hexdigest()==result["idmap_sha256"],"native mask identity")
    palette={tuple(m["rgb"]) for m in cat["materials"]}
    counts=collections.Counter()
    for r,gr,b,a in struct.iter_unpack("4B",raw):
        need(a==255 and (r,gr,b) in palette,"native opaque palette")
        counts[f"{r},{gr},{b}"]+=1
    need(dict(counts)==result["colors"] and len(counts)>1 and result["ice_pixels"]==0 and "195,230,255" not in counts,"native count/ice")
    need(png_rgba(out/"idmap.png")==raw,"PNG raw parity")
    need(result["height_sha256"]==H_SHA and result["satmap_sha256"]==S_SHA,"native source parity")
    need(len(result["builder_calls"])==24 and set(result["builder_calls"].values())=={1} and "ElevationWithLakesData" in result["builder_calls"],"native builders")
    need(result["roots"]==323 and result["filtered_nodes"]==7355 and result["filtered_ways"]==332 and result["filtered_relations"]==2,"filtered input counts")
    return {"pixels":N*N,"colors":dict(counts),"native_builders":24,"full_geography":False,"png_parity":"PASS","height_sha256":H_SHA,"satellite_sha256":S_SHA,"idmap_sha256":result["idmap_sha256"]}
def native_stage(cat,p):
    from ctypes import byref,set_last_error,get_last_error,sizeof
    from ctypes import wintypes as W
    import os,msvcrt,time,uuid
    j,jo=worker.j,worker.jo
    need(g.hashed(EXE)==NATIVE_SHA and g.hashed(RENDER/"Program.cs")==CS_SHA,"native renderer pin")
    runtime=g.load(RENDER/"runtime-pins.json")
    need(g.tree(EXE.parent)==runtime,"native runtime")
    h=native_input("grm-height","height_grm_native.f32",H_SHA)
    s=native_input("grm-satellite","satellite_grm.rgba",S_SHA)
    ident=worker.b.digest(worker.b.canonical({"code":g.hashed(Path(__file__)),"native":NATIVE_SHA,"runtime":g.hashed(RENDER/"runtime-pins.json"),"config":assets.CFG_SHA,"modelinfo":assets.MODEL_SHA,"source":RAW_SHA,"height":H_SHA,"sat":S_SHA}))
    # Keep manual native result as independent baseline, not a production pointer.
    baseline=render_qc(RENDER/"actual-r1",cat)
    d=RENDER/"worker";d.mkdir(exist_ok=True);cur=d/"current.json";marker=d/"inflight.json"
    need(not marker.exists(),"unresolved native render intent")
    if cur.exists():
        r=g.load(cur);need(r["identity"]==ident and re.fullmatch("attempt-[0-9a-f]{32}",r["attempt"]),"render pointer")
        a=d/r["attempt"]
        need(g.tree(a/"output")==r["files"] and g.hashed(a/"execution.json")==r["execution_sha256"] and render_qc(a/"output",cat)==r["qc"]==baseline,"cached native render")
        print("SKIP verified stock native renderer",flush=True);return r
    need(not list(d.glob("attempt-*")),"unresolved render attempt; review")
    need(g.available_ram()>=4*1024**3,"low available RAM")
    a=d/("attempt-"+uuid.uuid4().hex);a.mkdir()
    rec={"protocol":"production-win-job-v1","stage":"native-render","identity":ident,"attempt":a.name,"owner_pid":os.getpid(),"owner_birth":j.birth(j.current()),"job":jo.name(a.name)}
    g.atomic(marker,rec);job=pi=None;start=time.monotonic()
    try:
        set_last_error(0);job=j.create_job(None,rec["job"]);j.checked(job,"CreateJobObject")
        need(get_last_error()!=183,"job collision")
        lim=j.EXT();lim.basic.flags=0x2000;j.checked(j.set_job(job,9,byref(lim),sizeof(lim)),"SetInformationJobObject")
        argv=[str(worker.DOTNET),str(EXE),str(assets.CFG),str(assets.MODEL),str(p),str(h),str(s),str(a/"output")]
        with open(os.devnull,"rb") as i,(a/"stdout.log").open("xb") as o,(a/"stderr.log").open("xb") as e:
            handles=[msvcrt.get_osfhandle(f.fileno()) for f in (i,o,e)]
            try:
                for x in handles:os.set_handle_inheritable(x,True)
                pi=jo.create_child(job,argv,a,handles)
            finally:
                for x in handles:os.set_handle_inheritable(x,False)
            inside=W.BOOL();j.checked(j.in_job(pi.process,job,byref(inside)),"IsProcessInJob")
            need(inside.value and jo.active(job)==1,"membership")
            rec.update(pid=int(pi.pid),birth=j.birth(pi.process));g.atomic(marker,rec)
            need(j.resume(pi.thread)==1,"resume")
            while True:
                w=j.wait(pi.process,50)
                if w==0:break
                need(w==258 and time.monotonic()-start<90,"native wait timeout");worker.stopped()
            ec=j.D();j.checked(j.get_exit(pi.process,byref(ec)),"GetExitCodeProcess")
            need(jo.active(job)==0,"descendant running");rc=ec.value
    finally:
        if job:j.close(job)
        if pi:j.close(pi.thread);j.close(pi.process)
    jo.wait_absent(rec["job"]);need(rc==0,"native nonzero exit "+str(rc))
    qc=render_qc(a/"output",cat);need(qc==baseline,"native result differs from baseline")
    need(g.hashed(h)==H_SHA and g.hashed(s)==S_SHA and g.hashed(p)==RAW_SHA and g.tree(EXE.parent)==runtime,"native inputs changed")
    g.atomic(a/"execution.json",{"identity":ident,"pid":rec["pid"],"exit_code":rc,"wall_seconds":time.monotonic()-start})
    r={"identity":ident,"attempt":a.name,"files":g.tree(a/"output"),"execution_sha256":g.hashed(a/"execution.json"),"qc":qc}
    worker.stopped();g.atomic(cur,r);jo.archive(g,marker,"completed")
    print("PASS stock native renderer via existing Job Object",flush=True);return r

def main():
    # The retired surface_run.py used to invoke modern.main(). Stop that route,
    # without editing its code, accepted output or historical identity.
    need(__name__=="__main__","review-only caller retired; run modern_run.py directly")
    need(len(sys.argv)==1,"one authorized tile; native render only")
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
        r=native_stage(cat,p)
        report={"status":"PASS_STOCK_NATIVE_RENDERER_NATURAL_SCOPE","sector":"S04_03","raster_inputs":"VERIFIED_EXISTING","osm":"NATURAL_ONLY_FILTERED","assets":"EXACT_EDITOR_ONLY_V03_VERIFIED","missing_loose_count":2,"native_render":r,"full_geography":False,"runtime_release":"NOT_RUN","placement":"NOT_AUTHORIZED","other_63":"NOT_AUTHORIZED"}
        cache.publish(ROOT/"native-render-current.json",report)
        print(json.dumps(report,indent=2),flush=True)
if __name__=="__main__":
    try:main()
    except (worker.b.Blocked,OSError,ValueError,TypeError,KeyError,RuntimeError) as e:
        print("BLOCKED:",e,file=sys.stderr,flush=True);raise SystemExit(2)
