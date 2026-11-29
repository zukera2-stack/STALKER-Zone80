"""Natural surface candidate and vegetation eligibility stage on existing Zone80 Worker."""
import collections, hashlib, json, math, re, struct, subprocess, sys, time, uuid, zlib
from pathlib import Path
import production_resume as worker
import modern_run as modern
import stage2_run as assets
import source_cache_run as cache
import pipeline_gate as g
ROOT=worker.ROOT
D=ROOT/"surface-stage"
NATIVE=ROOT/"surface-native"
EXE=NATIVE/"bin/Debug/net11.0/NativeSurface.dll"
EXE_SHA="c8b59fb0d007640462340dcfb1c08325dbb79492cc9a169791b27b75b4a4d541"
CS_SHA="797397d0e339a6b0d56c62245e0e6c4e40ebb6595a19755ca969acd534472d47"
CAND=modern.D/"candidate-r2/natural-cover-candidate.json"
N=1024
PIX=N*N
POLICY=[("farmland",1,"FarmLand",0),("grass",2,"Grass",3),("heath",3,"Grass",3),("scrub",4,"Grass",2),("forest",5,"ForestGround",1),("sand",6,"Sand",0),("wetland",7,None,0)]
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
def point_ring(x,y,r):
    inside=False;near=False
    for (ax,ay),(bx,by) in zip(r,r[1:]):
        if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax:inside=not inside
        if min(ax,bx)-8<=x<=max(ax,bx)+8 and min(ay,by)-8<=y<=max(ay,by)+8:
            dx=bx-ax;dy=by-ay;d=dx*dx+dy*dy
            t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/d)) if d else 0
            if (x-ax-t*dx)**2+(y-ay-t*dy)**2<=64:near=True
    return inside,near
def geometry_sample(bits):
    # Independent ray parity, actual tile polygons; samples near 10m raster
    # boundaries excluded explicitly. No acceptance tolerance on remaining samples.
    features=[]
    ids={c:i for c,i,_,_ in POLICY}
    for f in g.load(CAND)["features"]:
        ring=f["shell"];xs=[p[0] for p in ring];ys=[p[1] for p in ring]
        features.append((ids[f["category"]],ring,f["holes"],(min(xs)-8,min(ys)-8,max(xs)+8,max(ys)+8)))
    checked=excluded=nonzero=0
    for row in range(8,N,16):
        for col in range(8,N,16):
            x=(col+.5)*10;y=(N-row-.5)*10
            expected=0;near=False
            for ident,r,holes,bb in features:
                if not(bb[0]<=x<=bb[2] and bb[1]<=y<=bb[3]):continue
                inside,close=point_ring(x,y,r);near|=close
                for h in holes:
                    inh,close=point_ring(x,y,h);near|=close
                    if inh:inside=False
                if inside:expected|=1<<(ident-1)
            if near:excluded+=1;continue
            need(bits[row*N+col]==expected,"independent interior geometry sample mismatch")
            checked+=1;nonzero+=bool(expected)
    need(checked>=3500 and nonzero>=100,"geometry sample coverage")
    return {"sample_checked":checked,"sample_boundary_excluded":excluded,"sample_nonzero":nonzero,"sample_mismatches":0}
def qc(a):
    out=a/"output"
    native=g.load(out/"native-result.json")
    need(native["status"]=="NATURAL_MASK_CANDIDATE" and native["source_sha256"]==g.hashed(CAND) and native["width"]==native["height"]==N and native["pixel_m"]==10 and native["placement"] is False and native["full_idmap"] is False,"native result")
    need(native["policy"]==[dict(category=c,id=i,usage=u,vegetation=v) for c,i,u,v in POLICY],"policy")
    palette={u:tuple(m["rgb"]) for m in assets.native_catalog()["materials"] for u in m["usages"]}
    bits=(out/"category-bits.u8").read_bytes();sem=(out/"semantic.u8").read_bytes();veg=(out/"vegetation-eligibility.u8").read_bytes();rgba=(out/"material.rgba").read_bytes()
    need(len(bits)==len(sem)==len(veg)==PIX and len(rgba)==PIX*4,"raster lengths")
    lut={0:(bytes(4),0)}
    for _,ident,usage,v in POLICY:lut[ident]=(bytes((*palette[usage],255)) if usage else bytes(4),v)
    count=collections.Counter();raw=collections.Counter();overlap=known=eligible=0
    for i,b in enumerate(bits):
        need(b<128,"unexpected source bit")
        final=b.bit_length()
        need(sem[i]==final and veg[i]==lut[final][1] and rgba[4*i:4*i+4]==lut[final][0],"material or precedence mismatch")
        count[final]+=1;overlap+=bool(b&(b-1));known+=bool(rgba[4*i+3]);eligible+=bool(veg[i])
        raw[b]+=1
    raw_counts={c:sum(n for b,n in raw.items() if b&(1<<(ident-1))) for c,ident,_,_ in POLICY}
    final_counts={c:count[ident] for c,ident,_,_ in POLICY}
    need(raw_counts==native["raw_pixels"] and final_counts==native["final_pixels"] and (count[0],overlap,known,count[7],eligible)==(native["unknown"],native["overlap"],native["material_pixels"],native["held_wetland"],native["vegetation_pixels"]),"independent counts")
    need(png_rgba(out/"material-candidate.png")==rgba,"PNG raw parity")
    sample=geometry_sample(bits)
    return {"pixels":PIX,"material_pixels":known,"unclassified":count[0],"wetland_held":count[7],"overlap_pixels":overlap,"vegetation_candidate_pixels":eligible,"final_class_pixels":final_counts,"all_pixel_palette_priority":"PASS","png_crc_raw_parity":"PASS",**sample}
def main():
    need(len(sys.argv)==1,"one authorized tile")
    modern.main()
    with worker.lock():
        worker.stopped()
        need(g.hashed(EXE)==EXE_SHA and g.hashed(NATIVE/"Program.cs")==CS_SHA,"native pin")
        need(g.tree(EXE.parent)==g.load(NATIVE/"runtime-pins.json"),"runtime pins")
        ident=worker.b.digest(worker.b.canonical({"modern":g.hashed(ROOT/"modern-current.json"),"config":assets.CFG_SHA,"catalog":assets.CAT_SHA,"native":EXE_SHA,"code":g.hashed(Path(__file__)),"runtime":g.hashed(NATIVE/"runtime-pins.json")}))
        D.mkdir(exist_ok=True);p=D/"current.json"
        if p.exists():
            r=g.load(p);need(r["identity"]==ident and re.fullmatch("attempt-[0-9a-f]{32}",r["attempt"]),"surface pointer")
            a=D/r["attempt"];need(g.tree(a/"output")==r["files"] and g.hashed(a/"qc.json")==r["qc_sha256"] and g.hashed(a/"execution.json")==r["execution_sha256"],"surface output changed")
            need(qc(a)==g.load(a/"qc.json"),"surface QC changed")
            print("SKIP verified native natural surface stage",flush=True)
        else:
            need(not list(D.glob("attempt-*")),"unresolved attempt; no blind replay")
            a=D/("attempt-"+uuid.uuid4().hex);a.mkdir()
            g.atomic(a/"intent.json",{"identity":ident,"worker_pid":__import__("os").getpid()})
            start=time.monotonic()
            with (a/"process.log").open("xb") as log:
                proc=subprocess.Popen([str(worker.DOTNET),str(EXE),str(assets.CFG),str(assets.MODEL),str(CAND),str(a/"output")],cwd=a,stdout=log,stderr=subprocess.STDOUT)
                g.atomic(a/"child.json",{"pid":proc.pid,"identity":ident})
                rc=proc.wait(timeout=90)
            need(rc==0,"native render exit "+str(rc))
            g.atomic(a/"execution.json",{"identity":ident,"pid":proc.pid,"exit":rc,"seconds":time.monotonic()-start})
            report=qc(a);worker.stopped()
            g.atomic(a/"qc.json",report)
            r={"identity":ident,"attempt":a.name,"files":g.tree(a/"output"),"qc_sha256":g.hashed(a/"qc.json"),"execution_sha256":g.hashed(a/"execution.json")}
            g.atomic(p,r)
            print("PASS native natural surface stage",flush=True)
        status={"schema":1,"sector":"S04_03","status":"PARTIAL","natural_surface":"PASS_CANDIDATE","vegetation":"ELIGIBILITY_ONLY_NO_PLACEMENT","qc":g.load(a/"qc.json"),"receipt":r,"unknown_policy":"transparent; wetland held; scrub/heath grass provisional; no full IdMap","roads_buildings_water":"NOT_RUN","runtime_asset_release":"NOT_RUN","placement":"NOT_AUTHORIZED","other_63":"NOT_AUTHORIZED"}
        cache.publish(ROOT/"surface-current.json",status)
        print(json.dumps(status,indent=2),flush=True)
if __name__=="__main__":
    try:main()
    except (worker.b.Blocked,OSError,ValueError,TypeError,KeyError,RuntimeError,subprocess.SubprocessError) as e:
        print("BLOCKED:",e,file=sys.stderr,flush=True);raise SystemExit(2)
