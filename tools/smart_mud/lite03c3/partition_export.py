import sys,json,hashlib,math,struct,time,collections
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,box,LineString
from shapely.ops import unary_union
root=Path(sys.argv[1]);c=Path(sys.argv[2]);dst=root/'source/z80_mud_lite03c3'
sys.path[:0]=[str(c/'constructor/master'),str(c/'qa/lod_audit')]
from mlod_codec import encode,pack
from lod_mesh import parse,cross,sub,norm
from contour_reference import mesh
MUD=br'a3\map_data\gdt_mud_co.paa'
WATER=br'z80_mud_lite03c1w\data\water_macro_co.paa'
MAT=br'z80_mud_lite03c1w\data\water_local.rvmat'
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
def prop(k,v):return k.encode().ljust(64,b'\0')+v.encode().ljust(64,b'\0')
def unit(n):
    l=math.sqrt(sum(x*x for x in n));return tuple(x/l for x in n)
def normals(v,f):
    acc=collections.defaultdict(lambda:[0.,0.,0.])
    for a,b,c,m in f:
        n=cross(sub(v[b],v[a]),sub(v[c],v[a]))
        if m=='mud':
            for k in (a,b,c):
                for i in range(3):acc[k][i]+=n[i]
    return {k:unit(n) for k,n in acc.items()}
def clip(poly,axis,k,sign):
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        ai=sign*(a[axis]-k)>=0;bi=sign*(b[axis]-k)>=0
        if ai:out.append(a)
        if ai!=bi:
            t=(k-a[axis])/(b[axis]-a[axis]);p=[a[j]+t*(b[j]-a[j]) for j in range(6)];p[axis]=k;out.append(tuple(p))
    return out
def key(p):return tuple(round(x,9) for x in p[:3])
def partition(v,faces,step):
    ns=normals(v,faces);tiles=collections.defaultdict(list);N=24//step
    for a,b,c,m in faces:
        base=[tuple(v[k])+((0.,0.,1.) if m=='water' else ns[k]) for k in (a,b,c)]
        x0=max(0,min(N-1,math.floor((min(p[0] for p in base)+12)/step)))
        x1=max(0,min(N-1,math.floor((max(p[0] for p in base)+12)/step)))
        y0=max(0,min(N-1,math.floor((min(p[1] for p in base)+12)/step)))
        y1=max(0,min(N-1,math.floor((max(p[1] for p in base)+12)/step)))
        for x in range(x0,x1+1):
            for y in range(y0,y1+1):
                lo=-12+x*step;bot=-12+y*step;p=base
                for ax,k,s in ((0,lo,1),(0,lo+step,-1),(1,bot,1),(1,bot+step,-1)):
                    if len(p)<3:break
                    p=clip(p,ax,k,s)
                if len(p)<3:continue
                clean=[]
                for pt in p:
                    if not clean or key(pt)!=key(clean[-1]):clean.append(pt)
                if len(clean)>2 and key(clean[0])==key(clean[-1]):clean.pop()
                for j in range(1,len(clean)-1):
                    tri=[clean[0],clean[j],clean[j+1]]
                    ar=cross(sub(tri[1][:3],tri[0][:3]),sub(tri[2][:3],tri[0][:3]))[2]
                    if ar>1e-12:tiles[x,y].append((tri,m))
    assert len(tiles)==N*N
    return tiles
def audit(tiles,step):
    N=24//step;seams=0;bad=0;max_z=0;max_normal=0;max_pos=0;gap=0;overlap=0;area=0
    boundary={}
    for (x,y),faces in tiles.items():
        lo=-12+x*step;bot=-12+y*step;cx=lo+step/2;cy=bot+step/2
        ps=[];e=collections.defaultdict(list)
        for t,m in faces:
            tri=[(f32(p[0]-cx)+cx,f32(p[1]-cy)+cy,f32(p[2]),*p[3:]) for p in t]
            ar=cross(sub(tri[1][:3],tri[0][:3]),sub(tri[2][:3],tri[0][:3]))[2]
            assert ar>1e-13,('float32 degenerate',step,x,y,tri)
            ps.append(Polygon([p[:2] for p in tri]))
            for a,b in zip(tri,tri[1:]+tri[:1]):
                k=tuple(sorted((tuple(round(i,6) for i in a[:2]),tuple(round(i,6) for i in b[:2]))))
                e[k].append((a,b,m))
        u=unary_union(ps);target=box(lo,bot,lo+step,bot+step)
        gap+=target.symmetric_difference(u).area;overlap+=sum(p.area for p in ps)-u.area
        area+=u.area
        for k,edges in e.items():
            assert len(edges)<=2,(step,x,y,'nonmanifold',k)
            if len(edges)!=1:continue
            a,b,m=edges[0]
            is_border=any(abs(a[ax]-v)<1e-6 and abs(b[ax]-v)<1e-6 for ax,v in ((0,lo),(0,lo+step),(1,bot),(1,bot+step)))
            if not is_border:bad+=1;continue
            if any(abs(a[ax]-v)<1e-6 and abs(b[ax]-v)<1e-6 for ax,v in ((0,-12),(0,12),(1,-12),(1,12))):continue
            if a[:2]>b[:2]:a,b=b,a
            boundary.setdefault(k,[]).append((a,b,m))
    for k,e in boundary.items():
        if len(e)!=2:bad+=1;continue
        seams+=1
        for a,b in zip(e[0][:2],e[1][:2]):
            max_z=max(max_z,abs(a[2]-b[2]));max_pos=max(max_pos,math.dist(a[:2],b[:2]))
            if e[0][2]==e[1][2]:max_normal=max(max_normal,math.dist(unit(a[3:]),unit(b[3:])))
    assert bad==0 and gap<1e-3 and abs(overlap)<1e-3 and max_z<1e-6 and max_pos<1e-6 and max_normal<1e-5,(step,bad,gap,overlap,max_z,max_pos,max_normal)
    return dict(step=step,tiles=len(tiles),triangles=sum(map(len,tiles.values())),max_tile_triangles=max(map(len,tiles.values())),paired_internal_edges=seams,bad_edges=bad,gap_m2=gap,overlap_m2=overlap,max_seam_z_m=max_z,max_seam_xy_m=max_pos,max_normal_delta=max_normal)
def export(name,triangles,center,origin):
    pts=[];ns=[];fs=[];ids={};nids={}
    for tri,m in triangles:
        wet=m=='water';tex=WATER if wet else MUD;rv=MAT if wet else b''
        scale=1/12 if wet else 2
        corners=[]
        for p in tri:
            x,y,z=p[:3];lp=(f32(x-center[0]),f32(y-center[1]),f32(z))
            if lp not in ids:ids[lp]=len(pts);pts.append((lp[0],lp[2],lp[1],0))
            n=unit(p[3:]);nk=tuple(f32(v) for v in (n[0],n[2],n[1]))
            if nk not in nids:nids[nk]=len(ns);ns.append(nk)
            # All tiles share the same projection origin and integer phase.
            uv=((x+origin[0])*scale-math.floor(origin[0]*scale),(y+origin[1])*scale-math.floor(origin[1]*scale))
            assert max(map(abs,uv))<64
            corners.append((ids[lp],nids[nk],*uv))
        assert len({k[0] for k in corners})==3
        fs.append((corners,0,tex,rv))
    data=pack('4sII',b'MLOD',257,1)+encode({'flags':0,'res':1.},pts,ns,fs,{},[prop('autocenter','0'),prop('class','house')])
    p=dst/'models'/f'{name}.p3d';p.write_bytes(data);a=parse(p);assert len(a)==1 and len(a[0]['pts'])==len(pts) and len(a[0]['faces'])==len(fs)
    return dict(name=name,center=center,origin=origin,faces=len(fs),vertices=len(pts),size=len(data),sha256=hashlib.sha256(data).hexdigest())
def triangles(v,f):
    n=normals(v,f);return [([tuple(v[k])+((0.,0.,1.) if m=='water' else n[k]) for k in (a,b,c)],m) for a,b,c,m in f]
selected=json.loads((root/'selected_meshes.json').read_text())
big=selected['circle_eight_synthetic'];v=big['vertices'];f=big['faces']
reports=[];choices={}
for step in (4,6,8):
    try:
        t=partition(v,f,step);a=audit(t,step);reports.append(a);choices[step]=t;print('PARTITION',json.dumps(a),flush=True)
    except AssertionError as e:
        reports.append(dict(step=step,error=str(e)));print('REJECT',step,str(e)[:500],flush=True)
assert choices,'no valid partitions'
# Prefer largest section with at most 4000 triangles; otherwise smallest max geometry.
step=min(choices,key=lambda s:(max(map(len,choices[s].values()))>4000,-s if max(map(len,choices[s].values()))<=4000 else max(map(len,choices[s].values()))))
tiles=choices[step];out=[]
for (x,y),faces in sorted(tiles.items()):
    center=(-12+(x+.5)*step,-12+(y+.5)*step)
    out.append(export(f'tile_{x}_{y}',faces,center,(4000,4005)))
for name,loc in (('cross90',(3990,3982)),('oblique',(3998,3982))):
    obj=selected[name];out.append(export(name,triangles(obj['vertices'],obj['faces']),(0,0),loc))
# Prebuilt revisions of the same isolated 6m crossing; all boundary vertices are flat .15.
_,v0,f0=mesh([[(-2,0),(2,0)]],(-3,-3,3,3))
out.append(export('rev_single',triangles(v0,f0),(0,0),(3982,3982)))
obj=selected['cross90'];out.append(export('rev_cross',triangles(obj['vertices'],obj['faces']),(0,0),(3982,3982)))
(root/'partition_report.json').write_text(json.dumps(dict(candidates=reports,selected_step=step,models=out),indent=2))
(dst/'config.cpp').write_text('class CfgPatches {class Z80_MudLite03C3 {units[]={};weapons[]={};requiredVersion=2.10;requiredAddons[]={"A3_Map_Data","Z80_MudLite03C1W"};};};',encoding='ascii')
print('EXPORT_OK',step,len(out),flush=True)
