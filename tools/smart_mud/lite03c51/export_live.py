from pathlib import Path
import sys,json,hashlib,math,struct,time,collections
sys.path[:0]=[r'D:\ZPB_CONSTRUCTOR\source-2d40135429bc79d2108d8d75b09433b462722ef4\tools\constructor\master',r'D:\ZPB_CONSTRUCTOR\source-2d40135429bc79d2108d8d75b09433b462722ef4\tools\qa\lod_audit']
from mlod_codec import encode,pack
from lod_mesh import parse,cross,sub,norm
root=Path(sys.argv[1]);stage=int(sys.argv[2])
source=Path(r'D:\Zone80\SmartMudLite03C5_20261209\stable_local_meshes.json')
snap=json.loads(source.read_text())[stage]
def prop(k,v):return k.encode().ljust(64,b'\0')+v.encode().ljust(64,b'\0')
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
report=[]
t=time.perf_counter()
for i,j in [(3,2),(3,3),(4,2),(4,3)]:
 m=snap['models'][f'{i}:{j}'];cx=-24+6*i+3;cy=-18+6*j+3
 v=[(f32(x-cx),f32(y-cy),f32(z)) for x,y,z in m['vertices']]
 ns=[(0,1,0)];faces=[];acc=collections.defaultdict(lambda:[0.,0.,0.]);indices={}
 for a,b,c,mat in m['faces']:
  n=cross(sub(v[b],v[a]),sub(v[c],v[a]));assert n[2]>0,(i,j,'float32 degeneracy',a,b,c)
  if mat=='mud':
   for k in (a,b,c):
    for u in range(3):acc[k][u]+=n[u]
 for k,n in acc.items():
  d=norm(n);indices[k]=len(ns);ns.append((n[0]/d,n[2]/d,n[1]/d))
 for a,b,c,mat in m['faces']:
  wet=mat=='water';sc=1/12 if wet else 2
  tex=br'z80_mud_lite03c1w\data\water_macro_co.paa' if wet else br'a3\map_data\gdt_mud_co.paa'
  rv=br'z80_mud_lite03c1w\data\water_local.rvmat' if wet else b''
  fs=[]
  for k in (a,b,c):
   x,y,z=v[k];uv=((4000+cx+x)*sc-math.floor(4000*sc),(4000+cy+y)*sc-math.floor(4000*sc))
   fs.append((k,0 if wet else indices[k],*uv))
  faces.append((fs,0,tex,rv))
 pts=[(x,z,y,0) for x,y,z in v]
 data=pack('4sII',b'MLOD',257,1)+encode({'flags':0,'res':1.},pts,ns,faces,{},[prop('autocenter','0'),prop('class','house')])
 p=root/f'r{stage}_{i}_{j}.p3d';assert not p.exists()
 tmp=p.with_suffix('.tmp');tmp.write_bytes(data);d=parse(tmp);assert len(d)==1 and len(d[0]['faces'])==len(faces)
 tmp.replace(p)
 report.append(dict(name=p.name,triangles=len(faces),size=len(data),sha256=hashlib.sha256(data).hexdigest()))
receipt=dict(stage=stage,source_snapshot=snap['name'],models=report,seconds=time.perf_counter()-t)
(root/f'receipt_{stage}.json').write_text(json.dumps(receipt,indent=2))
# Ready marker is a valid SQF expression, only published after every file is verified.
(root/f'ready_{stage}.sqf').write_text('true')
print(json.dumps(receipt),flush=True)
