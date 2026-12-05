"""Bounded v04 natural mask candidate, existing Worker Job Object and QC."""
import collections,hashlib,json,os,re,struct,time,zlib
from pathlib import Path
from v04_migration import need,sha,load,identity,pinned,LEGACY_PINS,OLD,PROFILE_SHA,MODEL_SHA,H_SHA,S_SHA,RAW_SHA
N=1024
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


def qc(out,profile,baseline):
    need({p.name for p in out.iterdir()}=={"idmap.rgba","idmap.png","result.json"},"exact output files")
    r=load(out/"result.json")
    need(r["status"]=="PASS_V04_NATIVE_NATURAL_CANDIDATE" and r["width"]==r["height"]==1024 and r["pixel_m"]==10 and r["placement"] is False and r["full_geography"] is False,"candidate scope")
    need((r["roots"],r["filtered_nodes"],r["filtered_ways"],r["filtered_relations"])==(323,7355,332,2),"native natural scope")
    need(r["builder_calls"]==baseline["builder_calls"] and len(r["builder_calls"])==24 and set(r["builder_calls"].values())=={1},"24 native builder calls")
    need(r["height_sha256"]==H_SHA and r["satmap_sha256"]==S_SHA,"GM source parity")
    raw=(out/"idmap.rgba").read_bytes()
    need(len(raw)==N*N*4 and hashlib.sha256(raw).hexdigest()==r["idmap_sha256"],"raw mask hash")
    defs=load(profile)["Materials"]["Definitions"];palette={bytes.fromhex(m["Material"]["Id"]) for m in defs}
    need(len(palette)==11,"palette size")
    counts=collections.Counter()
    for rgba in struct.iter_unpack("4B",raw):
        need(rgba[3]==255 and bytes(rgba) in palette,"opaque reviewed palette")
        counts[",".join(map(str,rgba[:3]))]+=1
    need(dict(counts)==r["colors"] and len(counts)>1 and r["ice_pixels"]==0 and "195,230,255" not in counts,"color count/ice")
    need(png_rgba(out/"idmap.png")==raw,"PNG decoded byte parity")
    return {"pixels":N*N,"colors":dict(counts),"native_builders":24,"png_parity":"PASS","opaque":True,"height_sha256":H_SHA,"satellite_sha256":S_SHA,"idmap_sha256":r["idmap_sha256"],"ice_pixels":0}

def execute(worker,root,attempt,dll,profile,model,osm,h,sat,id_inputs,r,prior):
    import ctypes as C,msvcrt
    from ctypes import wintypes as W
    g,j,jo=worker.g,worker.j,worker.jo
    need(not (root/"inflight.json").exists() and not (root/"current.json").exists() and not list(root.glob("attempt-*")),"existing result or uncertain attempt; review")
    # Explicit bounded owner-approved candidate only; never publish production.
    id_inputs=dict(id_inputs,mode="S04_03_V04_NATURAL_CANDIDATE",migration_identity=prior["identity"],qc_source=sha(Path(__file__)))
    ident=identity(id_inputs)
    need(ident!=prior["identity"] and ident!=load(OLD/"native-render-current.json")["native_render"]["identity"],"identity collision")
    need(g.available_ram()>=8*1024**3,"8 GiB start reserve")
    attempt.mkdir()
    marker=root/"inflight.json"
    rec={"protocol":"production-win-job-v1","stage":"v04-natural-candidate","identity":ident,"attempt":attempt.name,"owner_pid":os.getpid(),"owner_birth":j.birth(j.current()),"job":jo.name(attempt.name)}
    g.atomic(marker,rec)
    job=pi=None;start=time.monotonic();min_ram=g.available_ram()
    try:
        C.set_last_error(0);job=j.create_job(None,rec["job"]);j.checked(job,"CreateJobObject")
        need(C.get_last_error()!=183,"job collision")
        lim=j.EXT()
        # KILL_ON_JOB_CLOSE | JOB_MEMORY; no breakaway, 4 GiB total commit budget.
        lim.basic.flags=0x2000|0x200;lim.job_memory=4*1024**3
        j.checked(j.set_job(job,9,C.byref(lim),C.sizeof(lim)),"SetInformationJobObject")
        argv=[str(worker.DOTNET),str(dll),"--render-v04-natural",str(profile),str(model),str(osm),str(h),str(sat),str(attempt/"output")]
        with open(os.devnull,"rb") as i,(attempt/"stdout.log").open("xb") as o,(attempt/"stderr.log").open("xb") as e:
            handles=[msvcrt.get_osfhandle(f.fileno()) for f in (i,o,e)]
            try:
                for x in handles:os.set_handle_inheritable(x,True)
                pi=jo.create_child(job,argv,attempt,handles)
            finally:
                for x in handles:os.set_handle_inheritable(x,False)
            inside=W.BOOL();j.checked(j.in_job(pi.process,job,C.byref(inside)),"IsProcessInJob")
            need(inside.value and jo.active(job)==1,"membership before resume")
            rec.update(pid=int(pi.pid),birth=j.birth(pi.process));g.atomic(marker,rec)
            need(j.resume(pi.thread)==1,"resume")
            while True:
                w=j.wait(pi.process,50)
                if w==0:break
                need(w==258 and time.monotonic()-start<90,"native wait timeout")
                worker.stopped();mem=g.available_ram();min_ram=min(mem,min_ram)
                need(mem>=4*1024**3,"low host RAM; stop own job")
            ec=j.D();j.checked(j.get_exit(pi.process,C.byref(ec)),"GetExitCodeProcess")
            need(jo.active(job)==0,"descendant running");rc=ec.value
            peak=j.EXT()
            j.checked(jo.query(job,9,C.byref(peak),C.sizeof(peak),None),"QueryInformationJobObject")
            peak_commit=int(peak.peak_job)
    finally:
        if job:j.close(job)
        if pi:j.close(pi.thread);j.close(pi.process)
    jo.wait_absent(rec["job"]);need(rc==0,"native nonzero exit "+str(rc))
    base=load(OLD/"native-render-current.json")["native_render"]
    a=OLD/"native-render/worker"/base["attempt"]
    need(g.tree(a/"output")==base["files"] and sha(a/"execution.json")==base["execution_sha256"],"old baseline evidence")
    old=load(a/"output/result.json")
    result=qc(attempt/"output",profile,old)
    for p,d in [(profile,PROFILE_SHA),(model,MODEL_SHA),(osm,RAW_SHA),(h,H_SHA),(sat,S_SHA)]:pinned(p,d)
    need({p.name:sha(p) for p in dll.parent.iterdir() if p.is_file()}==r["files"],"native runtime unchanged")
    for n,d in LEGACY_PINS.items():pinned(OLD/n,d)
    worker.stopped()
    execution={"identity":ident,"pid":rec["pid"],"exit_code":rc,"wall_seconds":round(time.monotonic()-start,3),"job_absent":True,"job_limit_bytes":4*1024**3,"peak_job_commit_bytes":peak_commit,"min_host_free_bytes":min_ram}
    g.atomic(attempt/"execution.json",execution)
    receipt={"status":"PASS_V04_NATIVE_NATURAL_CANDIDATE","approved_for_generation":False,"sector":"S04_03","identity":ident,"identity_inputs":id_inputs,"attempt":attempt.name,"files":g.tree(attempt/"output"),"execution_sha256":sha(attempt/"execution.json"),"execution":execution,"qc":result,"legacy_unchanged":True,"v03_mask_equal":result["idmap_sha256"]==base["qc"]["idmap_sha256"],"placement":False,"full_geography":False,"production_release":False,"remaining":["roads and hydrography admission","visual clutter","entitlement","residual Binarize diagnostics","real placement","TB combined QA"]}
    g.atomic(attempt/"receipt.json",receipt)
    worker.stopped()
    # Candidate-only pointer in isolated root, never deployed v03 or production pointer.
    g.atomic(root/"current.json",{"status":"CANDIDATE_ONLY","identity":ident,"attempt":attempt.name,"receipt_sha256":sha(attempt/"receipt.json")})
    jo.archive(g,marker,"completed")
    return receipt
