"""Offline geometric candidate. No runtime mesh modification or engine claims."""
import math, json, time
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, box, Point, Polygon
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
LEVELS=((.10,.003),(.13,.076),(.16,.15),(.29,.30),(.42,.15))

def polygons(g):
    if g.geom_type=='Polygon':
        if g.area>1e-12: yield g
    elif hasattr(g,'geoms'):
        for p in g.geoms: yield from polygons(p)

def mesh(paths,bounds):
    line=unary_union([LineString(p) for p in paths]); patch=box(*bounds)
    shapes=[line.buffer(r,quad_segs=6).intersection(patch) for r,z in LEVELS]
    bands=[shapes[0]]+[b.difference(a) for a,b in zip(shapes,shapes[1:])]+[patch.difference(shapes[-1])]
    def height(x,y):
        d=line.distance(Point(x,y))
        if d<=LEVELS[0][0]:return LEVELS[0][1]
        for (r0,z0),(r1,z1) in zip(LEVELS,LEVELS[1:]):
            if d<=r1:return z0+(z1-z0)*(d-r0)/(r1-r0)
        return LEVELS[-1][1]
    vs=[];fs=[];ids={}
    for i,band in enumerate(bands):
        for p in polygons(band):
            for tri in polygons(constrained_delaunay_triangles(p)):
                coords=list(orient(tri,sign=1).exterior.coords)[:3]
                face=[]
                for x,y in coords:
                    key=(round(x,9),round(y,9))
                    if key not in ids:
                        ids[key]=len(vs);vs.append([x,y,.003 if i==0 else height(x,y)])
                    face.append(ids[key])
                assert len(set(face))==3
                fs.append([*face,'water' if i==0 else 'mud'])
    areas=[];wet=[];edges={}
    for a,b,c,m in fs:
        poly=Polygon([vs[k][:2] for k in (a,b,c)])
        assert poly.is_valid and poly.area>0
        areas.append(poly)
        if m=='water':wet.append(poly);assert all(abs(vs[k][2]-.003)<1e-7 for k in (a,b,c))
        for j,k in ((a,b),(b,c),(c,a)):
            edge=tuple(sorted((j,k)));edges[edge]=edges.get(edge,0)+1
    merged=unary_union(areas);wet_union=unary_union(wet)
    overlap=sum(p.area for p in areas)-merged.area
    gap=patch.symmetric_difference(merged).area
    water_error=shapes[0].symmetric_difference(wet_union).area
    nonmanifold=sum(n>2 for n in edges.values())
    internal_open=sum(n==1 and not patch.boundary.buffer(1e-7).covers(LineString([vs[a][:2],vs[b][:2]])) for (a,b),n in edges.items())
    assert overlap<1e-6 and gap<1e-6 and water_error<1e-6 and nonmanifold==0 and internal_open==0,(overlap,gap,water_error,nonmanifold,internal_open)
    return {'vertices':len(vs),'triangles':len(fs),'water_triangles':len(wet),'water_area_m2':shapes[0].area,'overlap_m2':overlap,'gap_m2':gap,'water_error_m2':water_error,'nonmanifold_edges':nonmanifold,'internal_open_edges':internal_open},vs,fs

def cases():
    cross=[[(-2,0),(2,0)],[(0,-2),(0,2)]]
    oblique=[[(-2,-.4),(2,.4)],[(-1,-2),(1,2)]]
    circle=[(8*math.cos(t*math.pi/90),8*math.sin(t*math.pi/90)) for t in range(181)]
    eight=[(9*math.sin(t*math.pi/180),4.5*math.sin(t*math.pi/90)) for t in range(361)]
    tracks=[]
    for p in [circle,eight]:
        for shift in (-.9,.9):
            tracks.append([(x+shift,y) for x,y in p])
    return [('cross90',cross,(-3,-3,3,3)),('oblique',oblique,(-3,-3,3,3)),('replay',cross+cross[::-1],(-3,-3,3,3)),('circle_eight_synthetic',tracks,(-12,-12,12,12))]
if __name__=='__main__':
    out={}
    for name,p,b in cases():
        t=time.perf_counter();report,vs,fs=mesh(p,b);report['seconds']=round(time.perf_counter()-t,4);out[name]=report
        print(name,json.dumps(report))
    assert abs(out['cross90']['water_area_m2']-out['replay']['water_area_m2'])<1e-9
    open('contour_report.json','w').write(json.dumps(out,indent=2))
