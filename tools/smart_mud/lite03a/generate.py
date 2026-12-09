from pathlib import Path
import math,sys,hashlib,json,bisect
root=Path(sys.argv[1]);old=Path(sys.argv[2]);src=root/'source/z80_mud_lite03a'
# Read exactly the accepted profile function, without running its output writer.
source=(old/'generate.py').read_text(encoding='utf-8-sig')
prefix=source[source.index('D=.15;'):source.index('rows=[profile')]
ns={'math':math};exec(compile(prefix,'accepted_profile','exec'),ns)
profile=ns['profile']
ys=[-4+.2*i for i in range(41)];ref=[profile(y) for y in ys]
c=Path(sys.argv[3]) # verified ZPB constructor tools directory
sys.path[:0]=[str(c/'constructor/master'),str(c/'qa/lod_audit')]
from mlod_codec import encode,pack
from lod_mesh import parse,cross,sub,norm,lodname
mud=br'a3\map_data\gdt_mud_co.paa';water=br'z80_mud_lite03a\data\water_co.paa'
def simplify_x(tol):
    # Preserve material boundaries, lip, crest, outside. Remove only intermediate profile vertices.
    keep=list(range(33))
    candidates=[3,5,7,10,12,14,18,20,22,25,27,29]
    for k in candidates:
        i=keep.index(k);a,b=keep[i-1],keep[i+1]
        err=max(abs(row[k][1]-(row[a][1]+(row[b][1]-row[a][1])*(row[k][0]-row[a][0])/(row[b][0]-row[a][0]))) for row in ref)
        if err<=tol:keep.remove(k)
    return keep
def simplify_y(keep,tol):
    sel={0,40}
    def recurse(a,b):
        err=-1;ix=None
        for i in range(a+1,b):
            t=(i-a)/(b-a)
            e=max(math.hypot(*(ref[i][k][u]-((1-t)*ref[a][k][u]+t*ref[b][k][u]) for u in (0,1))) for k in keep)
            if e>err:err=e;ix=i
        if ix is not None and err>tol:
            sel.add(ix);recurse(a,ix);recurse(ix,b)
    recurse(0,40);return sorted(sel)
def z_at(row,x):
    i=max(0,min(len(row)-2,bisect.bisect_right([v[0] for v in row],x)-1))
    a,b=row[i:i+2];return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
def build(name,xtol,ytol):
    keep=simplify_x(xtol);sel=simplify_y(keep,ytol);M=len(keep);N=len(sel)-1
    rows=[[ref[i][k] for k in keep] for i in sel];verts=[(x,ys[i],z) for i,row in zip(sel,rows) for x,z in row]
    faces=[];textures=[]
    def tri(a,b,c,tex):
        va,vb,vc=[verts[i] for i in (a,b,c)]
        assert norm(cross(sub(vb,va),sub(vc,va)))>1e-10
        faces.append([a,b,c]);textures.append(tex)
    for j in range(N):
        for i in range(M-1):
            a=j*M+i;b=a+1;c=b+M;d=a+M
            tex=water if all(verts[k][2]==.003 for k in (a,b,c,d)) else mud
            tri(a,b,c,tex);tri(a,c,d,tex)
    top=len(faces)
    for j in (0,N):
        for i in range(M-1):
            a=j*M+i;b=a+1;va=verts[a];vb=verts[b];u=len(verts)
            verts.extend([(va[0],va[1],0),(vb[0],vb[1],0)])
            if j==0:tri(u,u+1,b,mud);tri(u,b,a,mud)
            else:tri(u,b,u+1,mud);tri(u,a,b,mud)
    # Outer edges are exactly straight at z=.15: one quad per side.
    for i in (0,M-1):
        a=i;b=N*M+i;va=verts[a];vb=verts[b];u=len(verts)
        verts.extend([(va[0],va[1],0),(vb[0],vb[1],0)])
        if i==0:tri(u,a,b,mud);tri(u,b,u+1,mud)
        else:tri(u,b,a,mud);tri(u,u+1,b,mud)
    acc=[[0.,0.,0.] for v in verts]
    for f in faces[:top]:
        a,b,c=[verts[i] for i in f];n=cross(sub(b,a),sub(c,a));assert n[2]>0
        for i in f:
            for k in range(3):acc[i][k]+=n[k]
    ns=[];fs=[]
    for i in range((N+1)*M):
        x,y,z=[k/norm(acc[i]) for k in acc[i]];ns.append((x,z,y))
    for j,(f,t) in enumerate(zip(faces,textures)):
        if j<top:ids=f
        else:
            a,b,c=[verts[i] for i in f];n=cross(sub(b,a),sub(c,a));x,y,z=[k/norm(n) for k in n]
            ids=[len(ns)]*3;ns.append((x,z,y))
        fs.append(([(i,ni,verts[i][0]*2,verts[i][1]*.6+verts[i][2]*2) for i,ni in zip(f,ids)],0,t,b''))
    def prop(k,v):return k.encode().ljust(64,b'\0')+v.encode().ljust(64,b'\0')
    pts=[(x,z,y,0) for x,y,z in verts]
    # Compare sampled original vertices against actual piecewise triangular surface (vertical error).
    # At each y, intersect triangles with horizontal line; interpolate z at query x.
    errors=[]
    for j,row in enumerate(ref):
        y=ys[j];k=min(N-1,max(0,bisect.bisect_right(sel,j)-1))
        ts=faces[k*2*(M-1):(k+1)*2*(M-1)]
        for x,z in row:
            hits=[]
            for f in ts:
                p,q,r=[verts[i] for i in f]
                den=(q[1]-r[1])*(p[0]-r[0])+(r[0]-q[0])*(p[1]-r[1])
                a=((q[1]-r[1])*(x-r[0])+(r[0]-q[0])*(y-r[1]))/den
                b=((r[1]-p[1])*(x-r[0])+(p[0]-r[0])*(y-r[1]))/den
                cc=1-a-b
                if min(a,b,cc)>=-1e-8:hits.append(a*p[2]+b*q[2]+cc*r[2])
            assert hits,(j,x)
            errors.append(abs(hits[0]-z))
    wfaces=[f for f,t in zip(faces,textures) if t==water]
    assert len(wfaces)==4*N and all(verts[i][2]==.003 for f in wfaces for i in f)
    out=pack('4sII',b'MLOD',257,1)+encode({'flags':0,'res':1.},pts,ns,fs,{},[prop('autocenter','0'),prop('class','house')])
    p=src/'models'/f'{name}.p3d';p.write_bytes(out);a=parse(p)
    assert len(a)==1 and len(a[0]['faces'])==len(fs) and len(a[0]['pts'])==len(pts)
    return dict(name=name,slices=N+1,profile_points=M,points=len(pts),triangles=len(fs),water_triangles=len(wfaces),lods=[lodname(l['res']) for l in a],max_sample_z_error_m=max(errors),rms_sample_z_error_m=math.sqrt(sum(e*e for e in errors)/len(errors)),samples=len(errors),reduction_pct=100*(1-len(fs)/2848),sha256=hashlib.sha256(out).hexdigest())
res=[build('near',.008,.005),build('medium',.016,.009),build('far',.026,.018)]
(root/'mesh_report.json').write_text(json.dumps(res,indent=2));print(json.dumps(res))
(src/'config.cpp').write_text(r'''class CfgPatches {class Z80_MudLite03A {units[]={"Z80_MudLite03A_Near","Z80_MudLite03A_Medium","Z80_MudLite03A_Far"};weapons[]={};requiredVersion=2.10;requiredAddons[]={"Z80_MudLite02W"};};}; class CfgVehicles {class Z80_MudLite02W_Rut;class Z80_MudLite03A_Near: Z80_MudLite02W_Rut {scope=2;scopeCurator=2;displayName="QA mud optimized near";model="\z80_mud_lite03a\models\near.p3d";};class Z80_MudLite03A_Medium: Z80_MudLite03A_Near {displayName="QA mud optimized medium";model="\z80_mud_lite03a\models\medium.p3d";};class Z80_MudLite03A_Far: Z80_MudLite03A_Near {displayName="QA mud optimized far";model="\z80_mud_lite03a\models\far.p3d";};};''',encoding='ascii')
