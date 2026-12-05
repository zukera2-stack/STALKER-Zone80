"""Synthetic v14-like 23-chunk shore: no real map data."""
import tempfile, pathlib, struct, json, math, hashlib
from shapely import union_all, set_precision
from shapely.geometry import Polygon, box
from shapely.affinity import translate
from shore_lod15 import *

def fixture(root):
    root.mkdir(); (root/'raw').mkdir()
    mat=(0,'test.paa','test.rvmat'); rows=[]
    # 23 adjacent 8m cells along a long sinuous waterline, with a dry hole every 3 cells.
    a=Polygon([(0,-3)]+[(i/8,1.15+.6*math.sin(i/23)+.2*math.cos(i/11)) for i in range(23*64+1)]+[(184,-3)])
    holes=[box(8*i+2,-1.7,8*i+3,-.6) for i in range(0,23,3)]
    a=set_precision(a.difference(union_all(holes)),GRID)
    for i in range(23):
        g=translate(a.intersection(box(8*i,-4,8*i+8,4)),xoff=-8*i-4)
        # Construct fragmented meshes as in previous implementation, using 1/8 m cells.
        ts=[]; full=set()
        for ix in range(-32,32):
            for iy in range(-32,32):
                c=g.intersection(box(ix/8,iy/8,(ix+1)/8,(iy+1)/8))
                if abs(c.area-1/64)<1e-12:
                    full.add((ix,iy))
                elif c.area>1e-10:
                    ts.extend(triangles(c))
        while full:
            x,y=min(full); X=x+1; Y=y+1
            while (X,y) in full:X+=1
            while all((xx,Y) in full for xx in range(x,X)):Y+=1
            for yy in range(y,Y):
                for xx in range(x,X):full.remove((xx,yy))
            ts.extend(triangles(box(x/8,y/8,X/8,Y/8)))
        name=f'shore_synthetic_{i:02}'; path=root/'raw'/f'{name}.p3d'
        path.write_bytes(b'MLOD'+struct.pack('<II',257,1)+lod_bytes(ts,mat,1.))
        rows.append([name,i*8+4,0,len(ts),len({v for t in ts for v in t})])
    (root/'layout.json').write_text(json.dumps(rows))

def main():
    with tempfile.TemporaryDirectory() as t:
        t=pathlib.Path(t); old=t/'v14';fixture(old)
        pins={p.name:sha(p) for p in (old/'raw').glob('*.p3d')}
        run(old,t/'v15'); r=json.loads((t/'v15'/'report.json').read_text())
        assert len(r['chunks'])==23 and all(q['pass_qc'] for row in r['chunks'] for q in row['lods'])
        assert pins=={p.name:sha(p) for p in (old/'raw').glob('*.p3d')}
        print(json.dumps({'fixture':'synthetic 23 adjacent sections','chunks':len(r['chunks']),'old_triangles':r['old_triangles'],'lod_triangles':r['lod_triangles'],'max_dry_m2':max(q['dry_m2'] for row in r['chunks'] for q in row['lods']),'max_seam_delta_m2':max(q['seam_delta_m2'] for row in r['chunks'] for q in row['lods'])},indent=2))
if __name__=='__main__':main()
