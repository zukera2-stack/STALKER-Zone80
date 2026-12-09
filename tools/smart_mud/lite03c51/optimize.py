"""Offline localization audit of actual native wheel sweeps. No runtime mesh creation."""
import sys,json,re,math,time,collections
from pathlib import Path
from shapely import constrained_delaunay_triangles,set_precision
from shapely.geometry import LineString,Polygon,Point,box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.strtree import STRtree
ROOT=Path(sys.argv[1]);RPT=Path(sys.argv[2])
text=RPT.read_text(encoding='utf-8',errors='replace')
assert 'Z80_LITE03C5_PASS' in text,'capture not complete'
rx=re.compile(r'Z80_LITE03C5_TRACE (\w+) (\d) (\[[^\]]+\]) (\[[^\]]+\])')
records=[(mode,int(w),json.loads(a),json.loads(b)) for mode,w,a,b in rx.findall(text)]
assert records
LEVELS=((.10,.003),(.13,.076),(.16,.15),(.29,.30),(.42,.15))
GRID=.00001
def polys(g):
    if g.geom_type=='Polygon':
        if g.area>1e-12:yield g
    elif hasattr(g,'geoms'):
        for p in g.geoms:yield from polys(p)
def key(p):return tuple(round(x,7) for x in p)
def bounds(i,j):return (-24+i*6,-18+j*6,-18+i*6,-12+j*6)
def tileids(a,b):
    return [(i,j) for i in range(math.floor((min(a[0],b[0])-.42+24)/6),math.floor((max(a[0],b[0])+.42+24)/6)+1) for j in range(math.floor((min(a[1],b[1])-.42+18)/6),math.floor((max(a[1],b[1])+.42+18)/6)+1)]
def chains(rows,tol):
    paths=collections.defaultdict(list)
    for m,w,a,b in rows:
        k=(m,w)
        if paths[k] and math.dist(paths[k][-1][-1],a)<1e-8:paths[k][-1].append(b)
        else:paths[k].append([a,b])
    lines=[LineString(p) for ps in paths.values() for p in ps]
    return [l.simplify(tol,preserve_topology=True) for l in lines]
def field(rows,tol):
    lines=chains(rows,tol);line=unary_union(lines)
    return line,[set_precision(line.buffer(r,quad_segs=6),GRID) for r,z in LEVELS]
def height(line,x,y):
    d=line.distance(Point(x,y))
    if d<=.10:return .003
    for (r0,z0),(r1,z1) in zip(LEVELS,LEVELS[1:]):
        if d<=r1:return z0+(z1-z0)*(d-r0)/(r1-r0)
    return .15
def tile(line,shapes,i,j):
    b=bounds(i,j);patch=set_precision(box(*b),GRID)
    rings=[s.intersection(patch,grid_size=GRID) for s in shapes]
    bands=[rings[0]]+[q.difference(p,grid_size=GRID) for p,q in zip(rings,rings[1:])]+[patch.difference(rings[-1],grid_size=GRID)]
    v=[];f=[];ids={};edges=collections.defaultdict(list)
    for k,band in enumerate(bands):
        for p in polys(band):
            for tri in polys(constrained_delaunay_triangles(p)):
                face=[]
                for x,y in list(orient(tri,sign=1).exterior.coords)[:3]:
                    xy=key((x,y))
                    if xy not in ids:ids[xy]=len(v);v.append([x,y,.003 if k==0 else height(line,x,y)])
                    face.append(ids[xy])
                if len(set(face))<3:raise AssertionError(('degenerate',i,j))
                f.append([*face,'water' if k==0 else 'mud'])
                for a,c in zip(face,face[1:]+face[:1]):edges[tuple(sorted((a,c)))].append(k)
    areas=[Polygon([v[k][:2] for k in a[:3]]) for a in f]
    merged=unary_union(areas)
    gap=patch.symmetric_difference(merged).area
    overlap=sum(a.area for a in areas)-merged.area
    wet=unary_union([a for a,t in zip(areas,f) if t[3]=='water'])
    err=wet.symmetric_difference(rings[0]).area
    assert gap<1e-6 and abs(overlap)<1e-6 and err<1e-6,(i,j,gap,overlap,err)
    border={x:[] for x in 'WESN'};bad=0
    for (a,c),es in edges.items():
        if len(es)>2:bad+=1
        if len(es)!=1:continue
        p,q=v[a],v[c];side=None
        for s,ax,target in [('W',0,b[0]),('E',0,b[2]),('S',1,b[1]),('N',1,b[3])]:
            if abs(p[ax]-target)<1e-7 and abs(q[ax]-target)<1e-7:
                side=s;break
        if side is None:bad+=1
        else:border[side].append(tuple(sorted([key(p),key(q)])))
    assert not bad,(i,j,bad)
    return dict(vertices=v,faces=f,border={s:sorted(a) for s,a in border.items()},triangles=len(f),gap=gap,overlap=overlap)
def snapshot(rows,tiles,tol):
    line,shapes=field(rows,tol)
    models={k:tile(line,shapes,*k) for k in sorted(tiles)}
    return models,shapes
# Freeze independent batches of contiguous measured segments. Every frozen chunk
# is immutable and indexed to all tiles touched by its conservative influence.
import numpy as np
from shapely import points as shp_points, distance as shp_distance
from shapely.geometry import GeometryCollection
source=json.loads((Path(r'D:\Zone80\SmartMudLite03C5_20261209')/'stable_local_meshes.json').read_text())
full=set(k for _,_,a,b in records for k in tileids(a,b))
alltiles=set(full)
for i,j in list(full):
    for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):alltiles.add((i+di,j+dj))
first=sum(r[0]=='circle' for r in records)
stages=[('circle',first),('eight_half',first+(len(records)-first)//2),('final',len(records))]
def flat(k):
    i,j=k;x,y,X,Y=bounds(i,j)
    v=[[x,y,.15],[X,y,.15],[X,Y,.15],[x,Y,.15]]
    return dict(vertices=v,faces=[[0,1,2,'mud'],[0,2,3,'mud']],triangles=2,border={s:[tuple(sorted([key(v[a]),key(v[b])]))] for s,a,b in [('W',0,3),('E',1,2),('S',0,1),('N',3,2)]},gap=0,overlap=0)
def chunks(rows,tol):
    # Input batches are fixed by capture order, never resimplified after publish.
    out=[]
    for p in chains(rows,0):
        c=list(p.coords)
        for i in range(0,len(c)-1,16):
            raw=LineString(c[i:i+17])
            out.append((raw,raw.simplify(tol,preserve_topology=True)))
    return out
def local(k,parts,q):
    if not parts:return flat(k)
    line=unary_union(parts)
    shapes=[set_precision(line.buffer(r,quad_segs=q),GRID) for r,z in LEVELS]
    return tile(line,shapes,*k)
def tri_data(m):
    p=np.asarray(m['vertices']);f=np.asarray([a[:3] for a in m['faces']],dtype=int);v=p[f]
    return v,[Polygon(a[:,:2]) for a in v]
def heights(m,xy):
    v,p=tri_data(m);tree=STRtree(p)
    pairs=tree.query(shp_points(xy),predicate='intersects')
    idx=np.full(len(xy),-1,dtype=int);idx[pairs[0]]=pairs[1]
    bad=np.flatnonzero(idx<0)
    if len(bad):idx[bad]=tree.nearest(shp_points(xy[bad]))
    t=v[idx];a=t[:,0];q=t[:,1]-a;r=t[:,2]-a;s=xy-a[:,:2]
    d=q[:,0]*r[:,1]-q[:,1]*r[:,0]
    return a[:,2]+(s[:,0]*r[:,1]-s[:,1]*r[:,0])/d*q[:,2]+(q[:,0]*s[:,1]-q[:,1]*s[:,0])/d*r[:,2]
def water(m):
    v=m['vertices']
    return unary_union([Polygon([v[k][:2] for k in a[:3]]) for a in m['faces'] if a[3]=='water'])
def compare(m,ref,k):
    x,y,X,Y=bounds(*k)
    xy=np.concatenate([np.asarray(ref['vertices'])[:,:2],np.asarray(m['vertices'])[:,:2],np.array([(a,b) for a in np.arange(x+.0625,X,.125) for b in np.arange(y+.0625,Y,.125)])])
    e=np.abs(heights(m,xy)-heights(ref,xy))
    w=water(m);r=water(ref)
    hd=w.boundary.hausdorff_distance(r.boundary) if not w.is_empty and not r.is_empty else (0 if w.is_empty and r.is_empty else 1)
    return float((e**2).sum()),len(e),float(e.max()),float(hd),float(w.symmetric_difference(r).area),float(r.area)
reports=[];chosen=None
# Test modest simplification and reduced circular arc resolution; reject excessive height/edge errors.
for tol,q in [(.001,4),(.002,3),(.003,2)]:
    models={k:flat(k) for k in alltiles};index=collections.defaultdict(list);prev=0;ss=[];snaps=[]
    for step,(name,n) in enumerate(stages):
        t=time.perf_counter();dirty=set()
        for raw,simple in chunks(records[prev:n],tol):
            x,y,X,Y=raw.bounds;pad=.42+tol
            for i in range(math.floor((x-pad+24)/6),math.floor((X+pad+24)/6)+1):
                for j in range(math.floor((y-pad+18)/6),math.floor((Y+pad+18)/6)+1):
                    k=(i,j)
                    if k in models:index[k].append(simple);dirty.add(k)
        before={k:models[k] for k in alltiles-dirty}
        try:
            for k in sorted(dirty):models[k]=local(k,index[k],q)
            pairs=0;bad=[]
            for (i,j),m in models.items():
                for di,dj,sa,sb in [(1,0,'E','W'),(0,1,'N','S')]:
                    if (i+di,j+dj) in models:
                        pairs+=1
                        if m['border'][sa]!=models[i+di,j+dj]['border'][sb]:bad.append([i,j,sa])
            err=[compare(m,source[step]['models'][f'{k[0]}:{k[1]}'],k) for k,m in models.items() if m['triangles']>2 or source[step]['models'][f'{k[0]}:{k[1]}']['triangles']>2]
            rms=math.sqrt(sum(e[0] for e in err)/sum(e[1] for e in err))
            maxerr=max(e[2] for e in err);hd=max(e[3] for e in err);delta=sum(e[4] for e in err);area=sum(e[5] for e in err)
            s=dict(stage=name,dirty=len(dirty),unchanged=sum(models[k] is v for k,v in before.items()),seams=pairs,mismatch=bad,triangles=sum(m['triangles'] for m in models.values()),max_tile=max(m['triangles'] for m in models.values()),rms_mm=rms*1000,max_mm=maxerr*1000,water_hd_mm=hd*1000,water_delta_pct=100*delta/area,seconds=round(time.perf_counter()-t,3))
            s['pass']=not bad and s['unchanged']==len(before) and rms<=.005 and maxerr<=.040 and hd<=.015 and delta<=.03*area and s['max_tile']<=4000
            snaps.append(dict(name=name,models={f'{i}:{j}':m for (i,j),m in models.items()}))
        except Exception as e:
            s=dict(stage=name,error=str(e),passed=False)
        ss.append(s);prev=n;print('CANDIDATE',tol,q,json.dumps(s),flush=True)
        if 'error' in s:break
    reports.append(dict(tolerance=tol,quad_segs=q,stages=ss))
    if len(ss)==3 and all(s.get('pass') for s in ss):chosen=snaps
    (ROOT/'optimization_report.json').write_text(json.dumps(reports,indent=2))
if chosen:(ROOT/'selected_meshes.json').write_text(json.dumps(chosen,separators=(',',':')))
print('OPTIMIZATION_COMPLETE',bool(chosen),flush=True)
