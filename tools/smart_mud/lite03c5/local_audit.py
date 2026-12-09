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
# Audit actual swept area versus simplified candidate; retain actual centerlines, no lane labels in geometry.
full=set(k for _,_,a,b in records for k in tileids(a,b))
first=[r for r in records if r[0]=='circle'];second=[r for r in records if r[0]=='eight']
assert first and second and len(first)+len(second)==len(records)
# Exact sweep union from raw recorded segments; chain simplification cannot invent missing jumps.
raw,raw_shapes=field(records,0)
rows=[];selected=None
for tol in (.001,.003,.005):
    t=time.perf_counter();line,shapes=field(records,tol)
    delta=shapes[0].symmetric_difference(raw_shapes[0]).area
    area=raw_shapes[0].area
    hd=shapes[0].boundary.hausdorff_distance(raw_shapes[0].boundary)
    report=dict(tolerance_m=tol,water_area_m2=area,water_symdiff_m2=delta,water_boundary_hausdorff_mm=hd*1000,seconds=round(time.perf_counter()-t,3))
    report['eligible']=delta<=area*.03 and hd<=.015
    rows.append(report);print('SIMPLIFY',json.dumps(report),flush=True)
    if report['eligible']:selected=tol
if selected is None:selected=0
# Fixed tile domain including untouched neighbors; use same grid as runtime.
alltiles=set(full)
for i,j in list(full):
    for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):alltiles.add((i+di,j+dj))
snapshots=[];prev_rows=[];prev_models=None;report=[]
for name,stage in [('circle',first),('eight_half',first+second[:len(second)//2]),('final',records)]:
    t=time.perf_counter()
    changed=stage[len(prev_rows):]
    dirty=set(k for _,_,a,b in changed for k in tileids(a,b))
    try:
        # Regenerate all as independent reference, then compare untouched tiles and adjacent boundaries.
        models,shapes=snapshot(stage,alltiles,selected)
        mismatches=[];pairs=0
        for (i,j),m in models.items():
            for di,dj,sa,sb in [(1,0,'E','W'),(0,1,'N','S')]:
                if (i+di,j+dj) in models:
                    pairs+=1
                    if m['border'][sa]!=models[i+di,j+dj]['border'][sb]:mismatches.append([i,j,sa])
        unchanged=0;outside=[]
        if prev_models is not None:
            for k,m in models.items():
                if k not in dirty:
                    if m['vertices']==prev_models[k]['vertices'] and m['faces']==prev_models[k]['faces']:unchanged+=1
                    else:outside.append(k)
        a=dict(name=name,samples=len(stage),dirty_tiles=len(dirty),domain_tiles=len(models),triangles=sum(m['triangles'] for m in models.values()),max_tile_triangles=max(m['triangles'] for m in models.values()),seam_pairs=pairs,seam_mismatches=mismatches,unchanged_outside_dirty=unchanged,changed_outside_dirty=outside,seconds=round(time.perf_counter()-t,3))
        a['eligible']=not mismatches and not outside
        snapshots.append(dict(name=name,models={f'{i}:{j}':m for (i,j),m in models.items()}))
        prev_models=models
    except Exception as e:
        a=dict(name=name,samples=len(stage),dirty_tiles=len(dirty),error=str(e),eligible=False)
    report.append(a);prev_rows=stage;print('SNAPSHOT',json.dumps(a),flush=True)
out=dict(segments=len(records),unique_dirty_tiles=len(full),selected_tolerance=selected,simplification=rows,snapshots=report)
(ROOT/'local_audit.json').write_text(json.dumps(out,indent=2))
if snapshots:(ROOT/'snapshot_meshes.json').write_text(json.dumps(snapshots,separators=(',',':')))
print('OFFLINE_AUDIT_COMPLETE',flush=True)
