from pathlib import Path
import math,sys,hashlib,json,itertools
root=Path(sys.argv[1]);c=Path(sys.argv[2]);src=root/'source/z80_mud_lite03c'
sys.path[:0]=[str(c/'constructor/master'),str(c/'qa/lod_audit')]
from mlod_codec import encode,pack
from lod_mesh import parse,cross,sub,norm,lodname
mud=br'a3\map_data\gdt_mud_co.paa';water=br'z80_mud_lite03c\data\water_co.paa'
S=.25
# Scalar: 0 undisturbed, 1 displaced crest, 2 wheel-cut. Piecewise height profile.
levels=[0.,.5,1.,1.5,1.7,2.]
heights=[.15,.15,.235,.12,.003,.003]
def clip(poly,k,above):
 out=[]
 for p,q in zip(poly,poly[1:]+poly[:1]):
  a=p[2]>=k-1e-10 if above else p[2]<=k+1e-10
  b=q[2]>=k-1e-10 if above else q[2]<=k+1e-10
  if a:out.append(p)
  if a!=b:
   t=(k-p[2])/(q[2]-p[2]);out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),k))
 return out
def make(name,vals,size=S):
 # coords SW,SE,NE,NW. Always same diagonal, continuous shared edges.
 pts=[];ns=[];fs=[];lookup={}
 def face(v,tex):
  a,b,d=v;n=cross(sub(b,a),sub(d,a));m=norm(n)
  if m<1e-10:return
  assert n[2]>0
  nx,ny,nz=[x/m for x in n];ni=len(ns);ns.append((nx,nz,ny))
  cs=[]
  for x,y,z in v:
   p=(round(x,9),round(z,9),round(y,9),0)
   if p not in lookup:lookup[p]=len(pts);pts.append(p)
   cs.append((lookup[p],ni,x*2,y*2))
  fs.append((cs,0,tex,b''))
 corners=[(-size/2,-size/2,vals[0]),(size/2,-size/2,vals[1]),(size/2,size/2,vals[2]),(-size/2,size/2,vals[3])]
 for ids in ((0,1,2),(0,2,3)):
  p=[corners[i] for i in ids]
  if all(v[2]==p[0][2] for v in p):
   k=int(p[0][2]);z={0:.15,1:.235,2:.003}[k]
   face([(x,y,z) for x,y,_ in p],water if k==2 else mud);continue
  for i,(lo,hi) in enumerate(zip(levels,levels[1:])):
   if max(v[2] for v in p)<=lo or min(v[2] for v in p)>=hi:continue
   pp=clip(clip(p,lo,True),hi,False)
   if len(pp)<3:continue
   zz=[(x,y,heights[i]+(s-lo)/(hi-lo)*(heights[i+1]-heights[i])) for x,y,s in pp]
   for j in range(1,len(zz)-1):face([zz[0],zz[j],zz[j+1]],water if lo>=1.7 else mud)
 assert fs
 def prop(k,x):return k.encode().ljust(64,b'\0')+x.encode().ljust(64,b'\0')
 out=pack('4sII',b'MLOD',257,1)+encode({'flags':0,'res':1.},pts,ns,fs,{},[prop('autocenter','0'),prop('class','house')])
 path=src/'models'/f'{name}.p3d';path.write_bytes(out);a=parse(path);assert len(a)==1 and len(a[0]['faces'])==len(fs)
 return dict(name=name,triangles=len(fs),points=len(pts),water_faces=sum(f[2]==water for f in fs),sha256=hashlib.sha256(out).hexdigest())
rows=[]
for code in range(81):
 v=[(code//3**i)%3 for i in range(4)]
 rows.append(make(f'cell{code}',v))
for j,s in enumerate((.5,1.,2.)):
 rows.append(make(f'flat{j+1}',[0]*4,s))
assert rows[0]['water_faces']==0 and rows[80]['water_faces']==2
# Every edge profile is a function only of its two scalar endpoint values.
(root/'mesh_report.json').write_text(json.dumps(dict(cell_size=S,variants=len(rows),max_triangles=max(r['triangles'] for r in rows),models=rows),indent=2))
(src/'config.cpp').write_text('class CfgPatches {class Z80_MudLite03C {units[]={};weapons[]={};requiredVersion=2.10;requiredAddons[]={"A3_Map_Data"};};};',encoding='ascii')
print('MODELS',len(rows),'MAX_TRIANGLES',max(r['triangles'] for r in rows))
