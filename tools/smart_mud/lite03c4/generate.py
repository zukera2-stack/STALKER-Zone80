import sys,json,hashlib,math,struct,itertools
from pathlib import Path
from contour import mesh
root=Path(sys.argv[1]);c=Path(sys.argv[2]);dst=root/'source/z80_mud_lite03c4'
sys.path[:0]=[str(c/'constructor/master'),str(c/'qa/lod_audit')]
from mlod_codec import encode,pack
from lod_mesh import parse,cross,sub,norm
MUD=br'a3\map_data\gdt_mud_co.paa'
WATER=br'z80_mud_lite03c1w\data\water_macro_co.paa'
MAT=br'z80_mud_lite03c1w\data\water_local.rvmat'
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
def prop(k,v):return k.encode().ljust(64,b'\0')+v.encode().ljust(64,b'\0')
def make(i,j,state):
 cx=(i-1)*6;cy=(j-1)*6
 bounds=(cx-3,cy-3,cx+3,cy+3)
 paths=[]
 if state&1 and i==1:paths.extend([[(x,-12),(x,12)] for x in (-.917186,.849944)])
 if state&2 and j==1:paths.extend([[(-12,y),(12,y)] for y in (.917186,-.849944)])
 if paths:
  qa,v,f=mesh(paths,bounds)
 else:
  x,y,X,Y=bounds;v=[[x,y,.15],[X,y,.15],[X,Y,.15],[x,Y,.15]];f=[[0,1,2,'mud'],[0,2,3,'mud']]
  qa=dict(gap_m2=0,overlap_m2=0,internal_open_edges=0,nonmanifold_edges=0)
 # Use exact profile normals at tile boundaries via symmetric distance gradient.
 from shapely.geometry import LineString,Point
 from shapely.ops import unary_union
 line=unary_union([LineString(p) for p in paths]) if paths else None
 def height(x,y):
  if line is None:return .15
  d=line.distance(Point(x,y))
  levels=[(.10,.003),(.13,.076),(.16,.15),(.29,.30),(.42,.15)]
  if d<=.10:return .003
  for (a,z),(b,Z) in zip(levels,levels[1:]):
   if d<=b:return z+(Z-z)*(d-a)/(b-a)
  return .15
 pts=[(f32(x-cx),f32(z),f32(y-cy),0) for x,y,z in v]
 ns=[];faces=[];edge={}
 for a,b,c,m in f:
  p,q,r=[(pts[k][0],pts[k][2],pts[k][1]) for k in (a,b,c)]
  assert cross(sub(q,p),sub(r,p))[2]>0
  corners=[];wet=m=='water';sc=1/12 if wet else 2
  for k in (a,b,c):
   x,y,z=v[k];e=.0001
   dx=(height(x+e,y)-height(x-e,y))/(2*e) if not wet else 0
   dy=(height(x,y+e)-height(x,y-e))/(2*e) if not wet else 0
   mag=math.sqrt(1+dx*dx+dy*dy);n=(-dx/mag,1/mag,-dy/mag)
   ni=len(ns);ns.append(n)
   uv=((x+4000)*sc-math.floor(4000*sc),(y+4000)*sc-math.floor(4000*sc))
   assert max(map(abs,uv))<64
   corners.append((k,ni,*uv))
  faces.append((corners,0,WATER if wet else MUD,MAT if wet else b''))
  for a,b in ((a,b),(b,c),(c,a)):
   key=tuple(sorted((a,b)));edge[key]=edge.get(key,0)+1
 sig={}
 for side,axis,target in [('W',0,bounds[0]),('E',0,bounds[2]),('S',1,bounds[1]),('N',1,bounds[3])]:
  seg=[]
  for (a,b),n in edge.items():
   if n==1 and all(abs(v[k][axis]-target)<1e-8 for k in (a,b)):
    seg.append(tuple(sorted(tuple(round(t,7) for t in (v[k][1-axis],v[k][2])) for k in (a,b))))
  sig[side]=sorted(seg)
 name=f't{i}_{j}_{state}'
 data=pack('4sII',b'MLOD',257,1)+encode({'flags':0,'res':1.},pts,ns,faces,{},[prop('autocenter','0'),prop('class','house')])
 p=dst/'models'/f'{name}.p3d';p.write_bytes(data);d=parse(p);assert len(d)==1 and len(d[0]['faces'])==len(f)
 return dict(name=name,i=i,j=j,state=state,triangles=len(f),sha256=hashlib.sha256(data).hexdigest(),signatures=sig)
models={}
for i,j in itertools.product(range(3),repeat=2):
 for s in range(4):
  if s&1 and i!=1 or s&2 and j!=1:continue
  models[i,j,s]=make(i,j,s)
checks=0
for state in range(4):
 def st(i,j):return (state&1 if i==1 else 0)|(state&2 if j==1 else 0)
 for i,j in itertools.product(range(3),repeat=2):
  a=models[i,j,st(i,j)]['signatures']
  for di,dj,sa,sb in [(1,0,'E','W'),(0,1,'N','S')]:
   if i+di<3 and j+dj<3:
    b=models[i+di,j+dj,st(i+di,j+dj)]['signatures']
    assert a[sa]==b[sb],(state,i,j,sa,a[sa],b[sb])
    checks+=1
# Initial and complete lane states only; partial independent swaps are not authorized.
report=dict(models=list(models.values()),model_count=len(models),compatible_neighbor_pairs=checks,max_triangles=max(m['triangles'] for m in models.values()))
(root/'template_report.json').write_text(json.dumps(report,indent=2))
(dst/'config.cpp').write_text('class CfgPatches {class Z80_MudLite03C4 {units[]={};weapons[]={};requiredVersion=2.10;requiredAddons[]={"A3_Map_Data","Z80_MudLite03C1W"};};};',encoding='ascii')
print('TEMPLATES',len(models),'MATCHED_BORDERS',checks,'MAX_TRIANGLES',report['max_triangles'])
