import math,collections
from shapely import constrained_delaunay_triangles,set_precision
from shapely.geometry import LineString,Polygon,Point,box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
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
