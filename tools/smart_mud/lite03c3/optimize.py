import sys,math,time,json
from pathlib import Path
import numpy as np
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from shapely.strtree import STRtree
from contour_reference import mesh,cases,LEVELS,polygons
root=Path(sys.argv[1])
def candidate(paths,bounds,tol,q):
    patch=box(*bounds)
    line=unary_union([LineString(p).simplify(tol,preserve_topology=True) for p in paths])
    shapes=[line.buffer(r,quad_segs=q).intersection(patch) for r,z in LEVELS]
    # The outermost contour is at the surrounding ground level.
    bands=[shapes[0]]+[b.difference(a) for a,b in zip(shapes,shapes[1:])]+[patch.difference(shapes[-1])]
    def height(x,y):
        d=line.distance(Point(x,y))
        if d<=.10:return .003
        for (r0,z0),(r1,z1) in zip(LEVELS,LEVELS[1:]):
            if d<=r1:return z0+(z1-z0)*(d-r0)/(r1-r0)
        return .15
    vs=[];fs=[];ids={}
    for i,b in enumerate(bands):
        for p in polygons(b):
            for tri in polygons(constrained_delaunay_triangles(p)):
                f=[]
                for x,y in list(orient(tri,sign=1).exterior.coords)[:3]:
                    key=(round(x,9),round(y,9))
                    if key not in ids:
                        ids[key]=len(vs);vs.append([x,y,.003 if i==0 else height(x,y)])
                    f.append(ids[key])
                assert len(set(f))==3
                fs.append([*f,'water' if i==0 else 'mud'])
    return vs,fs
def topology(vs,fs,bounds):
    p=[Polygon([vs[k][:2] for k in f[:3]]) for f in fs];assert all(t.is_valid and t.area>0 for t in p)
    e={}
    for a,b,c,m in fs:
        for j,k in ((a,b),(b,c),(c,a)):
            key=tuple(sorted((j,k)));e[key]=e.get(key,0)+1
    outer=box(*bounds);u=unary_union(p);wet=unary_union([t for t,f in zip(p,fs) if f[3]=='water'])
    gap=outer.symmetric_difference(u).area;overlap=sum(t.area for t in p)-u.area
    bad=sum(n>2 for n in e.values());op=sum(n==1 and not outer.boundary.buffer(1e-7).covers(LineString([vs[a][:2],vs[b][:2]])) for (a,b),n in e.items())
    assert gap<1e-6 and abs(overlap)<1e-6 and bad==0 and op==0,(gap,overlap,bad,op)
    return dict(gap_m2=gap,overlap_m2=overlap,nonmanifold=bad,internal_open=op),wet,p
def interp(vs,fs,polys,xy):
    tree=STRtree(polys);p=Point(*xy);hit=tree.query(p,predicate='intersects')
    if not len(hit):hit=[int(tree.nearest(p))]
    a,b,c,_=fs[int(hit[0])];v=np.array([vs[a],vs[b],vs[c]])
    q=v[1,:2]-v[0,:2];r=v[2,:2]-v[0,:2];s=np.array(xy)-v[0,:2]
    d=q[0]*r[1]-q[1]*r[0]
    t=(s[0]*r[1]-s[1]*r[0])/d;u=(q[0]*s[1]-q[1]*s[0])/d
    return v[0,2]+t*(v[1,2]-v[0,2])+u*(v[2,2]-v[0,2])
def sampler(vs,fs,polys,points):
    tree=STRtree(polys);out=[]
    for xy in points:
        p=Point(*xy);hit=tree.query(p,predicate='intersects')
        if not len(hit):hit=[int(tree.nearest(p))]
        a,b,c,_=fs[int(hit[0])];x,y,z=vs[a];qx,qy,qz=[vs[b][i]-vs[a][i] for i in range(3)];rx,ry,rz=[vs[c][i]-vs[a][i] for i in range(3)]
        sx,sy=xy[0]-x,xy[1]-y;d=qx*ry-qy*rx;t=(sx*ry-sy*rx)/d;u=(qx*sy-qy*sx)/d
        out.append(z+t*qz+u*rz)
    return np.array(out)
reports=[];exports={}
for name,paths,bounds in cases():
    if name not in ('cross90','oblique','circle_eight_synthetic'):continue
    report,v0,f0=mesh(paths,bounds);_,w0,p0=topology(v0,f0,bounds)
    # Include every reference vertex plus deterministic 0.125m grid; compare both mesh surfaces.
    pts=[p[:2] for p in v0]+[(float(x),float(y)) for x in np.arange(bounds[0]+.0625,bounds[2],.125) for y in np.arange(bounds[1]+.0625,bounds[3],.125)]
    z0=sampler(v0,f0,p0,pts)
    for tol,q in ((.002,6),(.005,4),(.01,3),(.02,2)):
        t=time.perf_counter();v,f=candidate(paths,bounds,tol,q);qa,w,p=topology(v,f,bounds)
        z=sampler(v,f,p,pts);err=np.abs(z-z0)
        # Reverse sample at every candidate vertex protects against new peaks.
        rev=np.abs(np.array([a[2] for a in v])-sampler(v0,f0,p0,[a[:2] for a in v]))
        entry=dict(case=name,tolerance_m=tol,quad_segs=q,reference_triangles=len(f0),triangles=len(f),reduction=1-len(f)/len(f0),rms_mm=float(np.sqrt(np.mean(err**2))*1000),p95_mm=float(np.percentile(err,95)*1000),max_mm=float(max(err.max(),rev.max())*1000),water_symdiff_m2=w.symmetric_difference(w0).area,water_area_m2=w0.area,water_boundary_hausdorff_mm=w.boundary.hausdorff_distance(w0.boundary)*1000,samples=len(pts)+len(v),**qa)
        entry['seconds']=round(time.perf_counter()-t,3)
        # Candidate gates are proposed engineering limits, not owner-approved.
        entry['eligible']=entry['rms_mm']<=5 and entry['max_mm']<=40 and entry['water_boundary_hausdorff_mm']<=15 and entry['water_symdiff_m2']<=.03*w0.area
        reports.append(entry);print(json.dumps(entry),flush=True)
        if entry['eligible']:exports[name]=(v,f,entry)
    if name not in exports:exports[name]=(v0,f0,dict(case=name,eligible=False,triangles=len(f0),reduction=0,reason='reference fallback'))
(root/'optimization_report.json').write_text(json.dumps(reports,indent=2))
(root/'selected_meshes.json').write_text(json.dumps({k:dict(vertices=v,faces=f,report=e) for k,(v,f,e) in exports.items()},separators=(',',':')))
print('SELECTED',json.dumps({k:e for k,(v,f,e) in exports.items()}),flush=True)
