import sys,json,hashlib,math,struct,time
from pathlib import Path
from contour import mesh,cases
root=Path(sys.argv[1]);c=Path(sys.argv[2]);dst=root/'source/z80_mud_lite03c2r1'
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

# Ordered fixed crossing prototypes; visual geometry only.
from shapely.geometry import LineString,Point,Polygon,box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from shapely import constrained_delaunay_triangles
from contour import LEVELS,polygons
from collections import Counter
import numpy as np
B=(-2.,-2.,2.,2.)
A=[(0,-3),(0,3)];BPATH=[(-3,0),(3,0)]
def profile(d):
    if d<=.10:return .003
    for (a,z),(b,Z) in zip(LEVELS,LEVELS[1:]):
        if d<=b:return z+(Z-z)*(d-a)/(b-a)
    return .15
def ordered(latest,lip_height=.04):
    patch=box(*B);line=unary_union([LineString(A),LineString(BPATH)])
    shapes=[line.buffer(r,quad_segs=6).intersection(patch) for r,z in LEVELS]
    # Two tapered deposits fill the older rut on either side of the newest core.
    # Rotate 90 degrees when the vertical rut is re-cut.
    from shapely.affinity import rotate
    outer=[box(-.095,s*.25-.08,.095,s*.25+.08) for s in (-1,1)]
    inner=[box(-.065,s*.25-.025,.065,s*.25+.025) for s in (-1,1)]
    if latest=='A':
        outer=[rotate(p,90,origin=(0,0)) for p in outer]
        inner=[rotate(p,90,origin=(0,0)) for p in inner]
    O=unary_union(outer);I=unary_union(inner)
    assert O.difference(shapes[0]).area<1e-10
    new=LineString(A if latest=='A' else BPATH)
    assert O.intersection(new.buffer(.10)).area<1e-10
    bands=[(shapes[0].difference(O),'water',0),(O.difference(I),'mud',1),(I,'mud',2)]
    bands += [(q.difference(p),'mud',0) for p,q in zip(shapes,shapes[1:])]
    bands += [(patch.difference(shapes[-1]),'mud',0)]
    vs=[];fs=[];ids={};edges=Counter();areas=[];water=[];deposited=0.
    # Node every shared planar boundary before triangulation, including the
    # lip ends where they meet the existing rut wall.
    from shapely.ops import polygonize
    regions=list(polygonize(unary_union([b.boundary for b,_,_ in bands])))
    for region in regions:
        probe=region.representative_point()
        matches=[(mat,lip) for band,mat,lip in bands if band.covers(probe)]
        assert len(matches)==1
        mat,lip=matches[0]
        for p in [region]:
            for tri in polygons(constrained_delaunay_triangles(p)):
                coords=list(orient(tri,sign=1).exterior.coords)[:3];face=[]
                for x,y in coords:
                    k=(round(x,9),round(y,9))
                    # Inner rectangle has flat top; outer footprint tapers to water height.
                    z=.003+lip_height if I.distance(Point(x,y))<1e-9 else profile(line.distance(Point(x,y)))
                    if k not in ids:ids[k]=len(vs);vs.append([x,y,z])
                    assert abs(vs[ids[k]][2]-z)<1e-8
                    face.append(ids[k])
                assert len(set(face))==3
                fs.append([*face,mat]);areas.append(tri)
                if mat=='water':
                    water.append(tri);assert all(abs(vs[k][2]-.003)<1e-8 for k in face)
                if lip:
                    deposited+=tri.area*sum(vs[k][2]-.003 for k in face)/3
                for a,b in zip(face,face[1:]+face[:1]):edges[tuple(sorted((a,b)))]+=1
    union=unary_union(areas);wet=unary_union(water)
    gap=union.symmetric_difference(patch).area;overlap=sum(t.area for t in areas)-union.area
    bad=sum(n>2 or (n==1 and not patch.boundary.buffer(1e-8).covers(LineString([vs[a][:2],vs[b][:2]]))) for (a,b),n in edges.items())
    assert gap<1e-8 and abs(overlap)<1e-8 and bad==0,(gap,overlap,bad)
    assert wet.intersection(O).area<1e-10
    assert new.buffer(.10).intersection(patch).difference(wet).area<1e-8
    return dict(triangles=len(fs),gap=gap,overlap=overlap,bad_edges=bad,water_area=wet.area,lip_height=lip_height,deposit_m3=deposited,lip_area=O.area),vs,fs
# Numerical accounting of the old berm removed within the new contact core.
# This is a geometric volume proxy, not a physical soil simulation.
ds=.001
xx=np.arange(-.42+ds/2,.42,ds);yy=np.arange(-.10+ds/2,.10,ds)
removed=sum(max(0,profile(abs(x))-.003) for x in xx)*len(yy)*ds**2
q0,v0,f0=mesh([A],B)
q1,v1,f1=ordered('B')
q2,v2,f2=ordered('A')
assert q1['deposit_m3']<=removed
assert q2['deposit_m3']<=q1['deposit_m3']+1e-10 # transferred former deposits, no accumulation
# Repeated same physical direction is geometrically idempotent for this prototype.
assert ordered('A')==(q2,v2,f2)
# Confirm the former lip is now entirely clear water after A re-cut.
def water_at(v,f,p):
    return any(m=='water' and Polygon([v[k][:2] for k in (a,b,c)]).covers(Point(*p)) for a,b,c,m in f)
for p in [(0,-.25),(0,.25)]:
    assert not water_at(v1,f1,p) and water_at(v2,f2,p)
for p in [(-.25,0),(.25,0)]:
    assert water_at(v1,f1,p) and not water_at(v2,f2,p)
out=[]
for name,q,v,f,origin in [('old',q0,v0,f0,(3988,3986)),('cross',q1,v1,f1,(3994,3986)),('recut',q2,v2,f2,(4000,3986))]:
    out.append(dict(topology=q,export=export(name,v,f,origin,MAT)))
# Same-place prebuilt revisions of the three states, matching UV phase.
for name,v,f in [('old',v0,f0),('cross',v1,f1),('recut',v2,f2)]:
    out.append(dict(export=export('rev_'+name,v,f,(3994,3993),MAT)))
(root/'report.json').write_text(json.dumps(dict(removed_core_volume_proxy_m3=removed,models=out,repeat_identical=True,old_lips_crushed=True),indent=2))
(dst/'config.cpp').write_text('class CfgPatches {class Z80_MudLite03C2R1 {units[]={};weapons[]={};requiredVersion=2.10;requiredAddons[]={"A3_Map_Data","Z80_MudLite03C1W"};};};',encoding='ascii')
print('EXPORT_OK',json.dumps(dict(removed=removed,old=q0,cross=q1,recut=q2)),flush=True)
