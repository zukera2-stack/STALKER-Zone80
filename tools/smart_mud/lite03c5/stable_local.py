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
# Stable tile-local raw sweep inputs. No dependence on distant path simplification.
full=set(k for _,_,a,b in records for k in tileids(a,b))
alltiles=set(full)
for i,j in list(full):
    for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):alltiles.add((i+di,j+dj))
index=collections.defaultdict(list);models={};prev=0;reports=[];snapshots=[]
first=sum(r[0]=='circle' for r in records)
def make_local(k,rows):
    if rows:
        line,shapes=field(rows,0)
        return tile(line,shapes,*k)
    i,j=k;x,y,X,Y=bounds(i,j)
    v=[[x,y,.15],[X,y,.15],[X,Y,.15],[x,Y,.15]]
    f=[[0,1,2,'mud'],[0,2,3,'mud']]
    border={s:[tuple(sorted([key(v[a]),key(v[b])]))] for s,a,b in [('W',0,3),('E',1,2),('S',0,1),('N',3,2)]}
    return dict(vertices=v,faces=f,border=border,triangles=2,gap=0,overlap=0)
for k in sorted(alltiles):models[k]=make_local(k,[])
for name,n in [('circle',first),('eight_half',first+(len(records)-first)//2),('final',len(records))]:
    t=time.perf_counter();dirty=set()
    for rec in records[prev:n]:
        for k in tileids(rec[2],rec[3]):index[k].append(rec);dirty.add(k)
    before={k:models[k] for k in alltiles-dirty}
    for k in sorted(dirty):models[k]=make_local(k,index[k])
    mismatch=[];pairs=0
    for (i,j),m in models.items():
        for di,dj,sa,sb in [(1,0,'E','W'),(0,1,'N','S')]:
            if (i+di,j+dj) in models:
                pairs+=1
                if m['border'][sa]!=models[i+di,j+dj]['border'][sb]:mismatch.append([i,j,sa])
    unchanged=sum(models[k] is v for k,v in before.items())
    a=dict(name=name,samples=n,dirty_tiles=len(dirty),domain_tiles=len(models),triangles=sum(m['triangles'] for m in models.values()),max_tile_triangles=max(m['triangles'] for m in models.values()),seam_pairs=pairs,seam_mismatches=mismatch,unchanged_outside_dirty=unchanged,seconds=round(time.perf_counter()-t,3))
    a['eligible']=not mismatch and unchanged==len(before)
    reports.append(a);prev=n;print('LOCAL',json.dumps(a),flush=True)
    snapshots.append(dict(name=name,models={f'{i}:{j}':m for (i,j),m in models.items()}))
(ROOT/'stable_local_report.json').write_text(json.dumps(dict(segments=len(records),snapshots=reports),indent=2))
(ROOT/'stable_local_meshes.json').write_text(json.dumps(snapshots,separators=(',',':')))
print('STABLE_LOCAL_COMPLETE',flush=True)
