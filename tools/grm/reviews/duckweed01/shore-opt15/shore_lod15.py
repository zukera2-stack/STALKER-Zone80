"""D12-DW v15 experimental contour/LOD geometry, no placement or packing.
Requires Shapely >= 2.1 (GEOS >= 3.10). Output directory must not exist.
Reuse v14's exact UV convention and original material; no source mutation.
"""
import argparse, hashlib, json, math, pathlib, struct
from shapely import constrained_delaunay_triangles, union_all, set_precision
from shapely.geometry import Polygon, box, GeometryCollection
from shapely.geometry.polygon import orient

GRID=1e-6
EPS=2e-5 # numerical area tolerance per 8m chunk, not a physical dry allowance
LIMITS=((1.,0.,0.),(4.,.01,.05),(12.,.03,.15)) # resolution, max relative area loss, max contour shift m
COLLAR=.15

def polygons(g):
    if g.geom_type=='Polygon':
        if not g.is_empty: yield g
    elif hasattr(g,'geoms'):
        for p in g.geoms: yield from polygons(p)

def f32(v): return struct.unpack('<f',struct.pack('<f',v))[0]

def read_model(path):
    b=path.read_bytes(); o=0
    def raw(n):
        nonlocal o
        a=b[o:o+n];o+=n
        if len(a)!=n: raise ValueError('truncated model')
        return a
    def p(f):return struct.unpack('<'+f,raw(struct.calcsize('<'+f)))
    def c():
        nonlocal o
        e=b.index(0,o);s=b[o:e].decode('ascii');o=e+1;return s
    if raw(4)!=b'MLOD' or p('II')!=(257,1) or raw(4)!=b'P3DM': raise ValueError('not v14 single LOD')
    a,z,nv,nn,nf,fl=p('IIIIII')
    if (a,z,nn,fl)!=(28,256,1,0): raise ValueError('unexpected v14 geometry')
    verts=[p('fffI') for _ in range(nv)]
    if p('fff')!=(0.,1.,0.) or any(v[1]!=0 or v[3]!=0 for v in verts): raise ValueError('not flat v14')
    polys=[]; materials=set()
    for _ in range(nf):
        k,=p('I');a=[p('IIff') for j in range(4)][:k];flag,=p('I');tex=c();mat=c()
        if k not in (3,4) or any(j!=0 for _,j,_,_ in a): raise ValueError('unexpected face')
        pts=[]
        for i,j,u,v in a:
            x,_,y,_=verts[i]
            if abs(u-(x+4)/2)>3e-6 or abs(v-(4-y)/2)>3e-6: raise ValueError('UV mismatch')
            pts.append((x,y))
        g=Polygon(pts)
        if not g.is_valid or g.area<=0: raise ValueError('invalid input face')
        polys.append(g);materials.add((flag,tex,mat))
    if len(materials)!=1: raise ValueError('mixed materials')
    return polys,materials.pop(),sum(len(g.exterior.coords)-3 for g in polys)

def region(polys):
    a=union_all(polys,grid_size=GRID)
    if not a.is_valid or a.is_empty or not box(-4,-4,4,4).buffer(GRID).covers(a): raise ValueError('bad source region')
    if abs(sum(p.area for p in polys)-a.area)>EPS: raise ValueError('source overlap or precision loss')
    return a

def triangles(g):
    out=[]
    for poly in polygons(g):
        for t in constrained_delaunay_triangles(poly).geoms:
            pts=[(f32(x),f32(y)) for x,y in list(orient(t,sign=1).exterior.coords)[:-1]]
            if len(pts)!=3 or not Polygon(pts).is_valid or Polygon(pts).area<=0: raise ValueError('degenerate float32 triangle')
            out.append(pts)
    return out

def qc(source,ts,loss,shift):
    pp=[Polygon(t) for t in ts]; actual=union_all(pp,grid_size=GRID)
    dry=actual.difference(source).area; missing=source.difference(actual).area
    seam=box(-4,-4,4,4).difference(box(-4+COLLAR,-4+COLLAR,4-COLLAR,4-COLLAR))
    edge=source.symmetric_difference(actual).intersection(seam).area
    overlap=abs(sum(p.area for p in pp)-actual.area)
    distance=source.boundary.hausdorff_distance(actual.boundary)
    good=(dry<=EPS and missing<=source.area*loss+EPS and edge<=EPS and overlap<=EPS and distance<=shift+3*GRID)
    return dict(pass_qc=bool(good),triangles=len(ts),dry_m2=dry,missing_m2=missing,seam_delta_m2=edge,overlap_m2=overlap,boundary_hausdorff_m=distance)

def select_lods(source, originals=None):
    exact=triangles(source.simplify(0,preserve_topology=True)); check=qc(source,exact,0,0)
    if not check['pass_qc']:
        exact=triangles(source); check=qc(source,exact,0,0)
    if originals is not None and (not check['pass_qc'] or len(exact)>sum(len(g.exterior.coords)-3 for g in originals)):
        # Preserve source faces when dissolution/float32 rounding breaks the exact gate.
        exact=[t for g in originals for t in triangles(g)]
        check=qc(source,exact,0,0)
        check['original_face_fallback']=True
    if not check['pass_qc']: raise ValueError(f'exact QC failed: {check}')
    best=exact; lods=[(1.,exact,check)]
    inner=box(-4+COLLAR,-4+COLLAR,4-COLLAR,4-COLLAR)
    collar=source.difference(inner)
    for res,loss,shift in LIMITS[1:]:
        bestqc=qc(source,best,loss,shift)
        for tol in (shift/8,shift/4,shift/2,shift):
            # Never expand onto dry ground: intersect with source and retain exact tile collar.
            g=union_all([source.simplify(tol,preserve_topology=True).intersection(source).intersection(inner),collar],grid_size=GRID)
            if g.is_empty or not g.is_valid: continue
            try: ts=triangles(g); q=qc(source,ts,loss,shift)
            except ValueError: continue
            if q['pass_qc'] and len(ts)<len(best):best,bestqc=ts,q
        lods.append((res,best,bestqc))
    return lods

def lod_bytes(ts,material,res):
    b=bytearray(); vertices=[]; idx={}
    def p(f,*v): b.extend(struct.pack('<'+f,*v))
    def c(s):b.extend(s.encode('ascii')+b'\0')
    for t in ts:
        for xy in t:
            if xy not in idx:idx[xy]=len(vertices);vertices.append(xy)
    b.extend(b'P3DM');p('IIIIII',28,256,len(vertices),1,len(ts),0)
    for x,y in vertices:p('fffI',x,0,y,0)
    p('fff',0,1,0)
    for t in ts:
        p('I',3)
        for x,y in t:p('IIff',idx[x,y],0,(x+4)/2,(4-y)/2)
        p('IIff',0,0,0,0);p('I',material[0]);c(material[1]);c(material[2])
    b.extend(b'TAGG');p('B',1);c('#UVSet#');p('II',4+24*len(ts),0)
    for t in ts:
        for x,y in t:p('ff',(x+4)/2,(4-y)/2)
    for k,v in [('lodnoshadow','1'),('canocclude','0'),('autocenter','0')]:
        p('B',1);c('#Property#');p('I',128);b.extend(k.encode().ljust(64,b'\0'));b.extend(v.encode().ljust(64,b'\0'))
    p('B',1);c('#EndOfFile#');p('If',0,res)
    return bytes(b)

def verify_written(path,expected,material):
    """Independent byte walk of emitted MLOD, including face UV tags and LOD labels."""
    data=path.read_bytes();off=0
    def take(n):
        nonlocal off
        result=data[off:off+n];off+=n
        if len(result)!=n: raise ValueError('truncated output')
        return result
    def unpack(fmt):return struct.unpack('<'+fmt,take(struct.calcsize('<'+fmt)))
    def cstring():
        nonlocal off
        end=data.index(0,off);value=data[off:end].decode('ascii');off=end+1;return value
    if take(4)!=b'MLOD' or unpack('II')!=(257,len(expected)):raise ValueError('bad MLOD header')
    for res,ts,_ in expected:
        if take(4)!=b'P3DM':raise ValueError('missing P3DM')
        a,z,nv,nn,nf,fl=unpack('IIIIII')
        if (a,z,nn,nf,fl)!=(28,256,1,len(ts),0):raise ValueError('bad lod header')
        verts=[unpack('fffI') for _ in range(nv)]
        if any(v[1]!=0 or v[3]!=0 for v in verts) or unpack('fff')!=(0.,1.,0.):raise ValueError('bad plane')
        uv=[]
        for tri in ts:
            if unpack('I')!=(3,):raise ValueError('bad triangle count')
            for x,y in tri:
                i,j,u,v=unpack('IIff')
                if verts[i]!=(x,0.,y,0) or j!=0 or u!=f32((x+4)/2) or v!=f32((4-y)/2):raise ValueError('face mismatch')
                uv.append((u,v))
            if unpack('IIff')!=(0,0,0.,0.) or (unpack('I')[0],cstring(),cstring())!=material:raise ValueError('face material mismatch')
        if take(4)!=b'TAGG':raise ValueError('missing TAGG')
        props={};uvseen=False
        while True:
            active,=unpack('B');name=cstring();n,=unpack('I')
            if active!=1:raise ValueError('inactive output tag')
            tag=take(n)
            if name=='#UVSet#':
                if uvseen or n!=4+len(uv)*8 or struct.unpack_from('<I',tag)!=(0,) or list(struct.iter_unpack('<ff',tag[4:]))!=uv:raise ValueError('UV tag mismatch')
                uvseen=True
            elif name=='#Property#':
                if n!=128:raise ValueError('property size')
                props[tag[:64].rstrip(b'\0').decode()]=tag[64:].rstrip(b'\0').decode()
            elif name=='#EndOfFile#':
                if n!=0:raise ValueError('end tag size')
                break
            else:raise ValueError('unexpected tag')
        if not uvseen or props!={'lodnoshadow':'1','canocclude':'0','autocenter':'0'} or unpack('f')!=(res,):raise ValueError('LOD properties mismatch')
    if off!=len(data):raise ValueError('trailing data')
    return True

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def run(old,out):
    old=old.resolve();out=out.resolve()
    if old==out or old in out.parents or out in old.parents:raise ValueError('use separate sibling directory')
    out.mkdir();(out/'raw').mkdir();rows=[]
    layout=json.loads((old/'layout.json').read_text());pins={}
    for name,x,y,nf,nv in layout:
        if pathlib.Path(name).name!=name:raise ValueError('bad chunk name')
        src=old/'raw'/f'{name}.p3d';pins[src]=sha(src)
        pp,mat,ntri=read_model(src)
        if len(pp)!=nf:raise ValueError('layout mismatch')
        source=region(pp);lods=select_lods(source,pp)
        if len(lods[0][1])>ntri:raise ValueError('near geometry regression; keep v14')
        target=out/'raw'/src.name
        payload=[lod_bytes(ts,mat,res) for res,ts,q in lods]
        target.write_bytes(b'MLOD'+struct.pack('<II',257,len(payload))+b''.join(payload))
        verify_written(target,lods,mat)
        rows.append(dict(name=name,old_triangles=ntri,area_m2=source.area,lods=[dict(resolution=res,**q) for res,ts,q in lods],sha256=sha(target)))
    if any(sha(p)!=v for p,v in pins.items()):raise ValueError('source changed')
    report=dict(status='GEOMETRY_CANDIDATE_ONLY',chunks=rows,source_unchanged=True,old_triangles=sum(r['old_triangles'] for r in rows),lod_triangles=[sum(r['lods'][i]['triangles'] for r in rows) for i in range(3)],binary_readback='PASS',native_readback='NOT_RUN')
    (out/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='chunks'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('old',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);a=p.parse_args();run(a.old,a.out)
