import sys,json,hashlib,math,struct,time
from pathlib import Path
from contour import mesh,cases
root=Path(sys.argv[1]);c=Path(sys.argv[2]);dst=root/'source/z80_mud_lite03c2'
sys.path[:0]=[str(c/'constructor/master'),str(c/'qa/lod_audit')]
from mlod_codec import encode,pack
from lod_mesh import parse,cross,sub,norm
MUD=br'a3\map_data\gdt_mud_co.paa'
WATER=br'z80_mud_lite03c1w\data\water_macro_co.paa'
MAT=br'z80_mud_lite03c1w\data\water_local.rvmat'
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
def prop(k,v):return k.encode().ljust(64,b'\0')+v.encode().ljust(64,b'\0')
def export(name,vs,fs,origin,mat):
    # Verify the actual precision written to P3D, not just double precision source.
    v=[tuple(f32(x) for x in p) for p in vs]
    nacc={};fn=[]
    for a,b,c,m in fs:
        n=cross(sub(v[b],v[a]),sub(v[c],v[a]))
        assert n[2]>0 and norm(n)>1e-12,(name,'degenerate float32',a,b,c,n)
        fn.append(n)
        if m=='mud':
            for k in (a,b,c):
                if k not in nacc:nacc[k]=[0.,0.,0.]
                for j in range(3):nacc[k][j]+=n[j]
    ns=[(0,1,0)];idx={}
    for k,n in nacc.items():
        mag=norm(n);assert mag>0
        idx[k]=len(ns);ns.append((n[0]/mag,n[2]/mag,n[1]/mag))
    faces=[];edges={}
    for a,b,c,m in fs:
        wet=m=='water';tex=WATER if wet else MUD;rv=mat if wet else b''
        scale=1/12 if wet else 2
        # Integer shifts preserve phase of repeating texture while reducing UV magnitude.
        # Water uses one offset across the entire mesh; mud per-face offset is integer.
        u0=math.floor(origin[0]*scale) if wet else round((sum(v[k][0] for k in (a,b,c))/3+origin[0])*scale)
        v0=math.floor(origin[1]*scale) if wet else round((sum(v[k][1] for k in (a,b,c))/3+origin[1])*scale)
        corners=[(k,0 if wet else idx[k],(v[k][0]+origin[0])*scale-u0,(v[k][1]+origin[1])*scale-v0) for k in (a,b,c)]
        assert all(abs(q[2])<64 and abs(q[3])<64 for q in corners)
        faces.append((corners,0,tex,rv))
        for j,k in ((a,b),(b,c),(c,a)):
            e=tuple(sorted((j,k)));edges[e]=edges.get(e,0)+1
    assert max(edges.values())<=2
    pts=[(x,z,y,0) for x,y,z in v]
    data=pack('4sII',b'MLOD',257,1)+encode({'flags':0,'res':1.},pts,ns,faces,{},[prop('autocenter','0'),prop('class','house')])
    p=dst/'models'/f'{name}.p3d';p.write_bytes(data);a=parse(p)
    assert len(a)==1 and len(a[0]['pts'])==len(pts) and len(a[0]['faces'])==len(faces)
    return dict(name=name,vertices=len(pts),triangles=len(faces),water_faces=sum(m=='water' for *_,m in fs),size=len(data),sha256=hashlib.sha256(data).hexdigest(),normal_count=len(ns),projection='baked world XY/12m, integer phase wrapped',material=mat.decode(),origin=origin)
out=[]
for case,paths,bounds in cases():
    if case=='replay':continue
    report,vs,fs=mesh(paths,bounds)
    print(case,report,flush=True)
    loc={'cross90':(3990,3982),'oblique':(3998,3982),'circle_eight_synthetic':(4000,4005)}[case]
    out.append(dict(topology=report,export=export(case,vs,fs,loc,MAT)))
    if case=='cross90':out.append(dict(topology=report,export=export('cross_plain',vs,fs,(3982,3982),b'')))
(root/'export_report.json').write_text(json.dumps(out,indent=2))
(dst/'config.cpp').write_text('class CfgPatches {class Z80_MudLite03C2 {units[]={};weapons[]={};requiredVersion=2.10;requiredAddons[]={"A3_Map_Data","Z80_MudLite03C1W"};};};',encoding='ascii')
print('EXPORT_OK',len(out),flush=True)
