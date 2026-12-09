"""Bounded local native QA worker. Reads current RPT only; never loads prior traces."""
import sys,json,re,math,time,collections,struct,hashlib
from pathlib import Path
from contour_local import *
sys.path[:0]=[r'D:\ZPB_CONSTRUCTOR\source-2d40135429bc79d2108d8d75b09433b462722ef4\tools\constructor\master',r'D:\ZPB_CONSTRUCTOR\source-2d40135429bc79d2108d8d75b09433b462722ef4\tools\qa\lod_audit']
from mlod_codec import encode,pack
from lod_mesh import parse,cross,sub,norm
root=Path(sys.argv[1]);ipc=Path(sys.argv[2]);rpt=Path(sys.argv[3])
assert not list((root/'live').glob('r*.p3d'))
domain={(i,j) for i in range(8) for j in range(6)}
def flat(k):
 i,j=k;x,y,X,Y=bounds(i,j);v=[[x,y,.15],[X,y,.15],[X,Y,.15],[x,Y,.15]]
 return dict(vertices=v,faces=[[0,1,2,'mud'],[0,2,3,'mud']],triangles=2,border={s:[tuple(sorted([key(v[a]),key(v[b])]))] for s,a,b in [('W',0,3),('E',1,2),('S',0,1),('N',3,2)]},gap=0,overlap=0)
def prop(k,v):return k.encode().ljust(64,b'\0')+v.encode().ljust(64,b'\0')
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
def export(k,m,rev):
 i,j=k;cx=-24+6*i+3;cy=-18+6*j+3
 v=[(f32(x-cx),f32(y-cy),f32(z)) for x,y,z in m['vertices']]
 ns=[(0,1,0)];faces=[];acc=collections.defaultdict(lambda:[0.,0.,0.]);indices={}
 for a,b,c,mat in m['faces']:
  n=cross(sub(v[b],v[a]),sub(v[c],v[a]))
  assert n[2]>0,(k,'float32 degeneracy',a,b,c)
  if mat=='mud':
   for h in (a,b,c):
    for u in range(3):acc[h][u]+=n[u]
 for h,n in acc.items():
  d=norm(n);indices[h]=len(ns);ns.append((n[0]/d,n[2]/d,n[1]/d))
 for a,b,c,mat in m['faces']:
  wet=mat=='water';sc=1/12 if wet else 2
  tex=br'z80_mud_lite03c1w\data\water_macro_co.paa' if wet else br'a3\map_data\gdt_mud_co.paa'
  rv=br'z80_mud_lite03c1w\data\water_local.rvmat' if wet else b''
  fs=[]
  for h in (a,b,c):
   x,y,z=v[h];uv=((4000+cx+x)*sc-math.floor(4000*sc),(4000+cy+y)*sc-math.floor(4000*sc))
   assert max(map(abs,uv))<64
   fs.append((h,0 if wet else indices[h],*uv))
  faces.append((fs,0,tex,rv))
 pts=[(x,z,y,0) for x,y,z in v]
 data=pack('4sII',b'MLOD',257,1)+encode({'flags':0,'res':1.},pts,ns,faces,{},[prop('autocenter','0'),prop('class','house')])
 p=root/'live'/f'r{rev}_{i}_{j}.p3d';assert not p.exists()
 tmp=p.with_suffix('.tmp');tmp.write_bytes(data);d=parse(tmp);assert len(d)==1 and len(d[0]['faces'])==len(faces)
 tmp.replace(p)
 return dict(i=i,j=j,name=p.name,triangles=len(faces),size=len(data),sha256=hashlib.sha256(data).hexdigest())
def publish(path,s):
 p=path.with_suffix('.tmp');p.write_text(s,encoding='ascii');p.replace(path)
rx=re.compile(r'Z80_C6_TRACE (\d+) (\w+) (\d) (\[[^\]]+\]) (\[[^\]]+\])')
models={k:flat(k) for k in domain};index=collections.defaultdict(list);upto=0;rev=0;receipts=[];pending=None;start=time.monotonic()
while time.monotonic()-start<210:
 text=rpt.read_text(encoding='utf-8',errors='replace')
 if 'Z80_C6_ABORT' in text or 'Z80_C6_FAIL' in text:raise RuntimeError('mission abort')
 if pending:
  if re.search(r'Z80_C6_ACK '+str(rev)+r' '+str(upto)+r'\b',text):
   pending=None
  else:
   time.sleep(.25);continue
 done=re.search(r'Z80_C6_CAPTURE_END (\d+)',text)
 rows=rx.findall(text)
 assert all(int(x[0])==n+1 for n,x in enumerate(rows)), 'trace sequence'
 if done and upto==int(done[1]):
  publish(ipc/'done.txt',json.dumps([rev,upto],separators=(',',':')))
  (root/'worker_report.json').write_text(json.dumps(receipts,indent=2))
  print('WORKER_DONE',rev,upto,flush=True);break
 if len(rows)-upto<220 and not done:
  time.sleep(.25);continue
 if len(rows)==upto:time.sleep(.25);continue
 t=time.perf_counter();dirty=set();end=len(rows)
 for seq,mode,w,a,b in rows[upto:end]:
  rec=(mode,int(w),json.loads(a),json.loads(b))
  for k in tileids(rec[2],rec[3]):
   assert k in domain,('outside fixture',k)
   index[k].append(rec);dirty.add(k)
 for k in sorted(dirty):
  line,shapes=field(index[k],0)
  models[k]=tile(line,shapes,*k)
 pairs=0
 for (i,j),m in models.items():
  for di,dj,sa,sb in [(1,0,'E','W'),(0,1,'N','S')]:
   if (i+di,j+dj) in models:
    assert m['border'][sa]==models[i+di,j+dj]['border'][sb],('border',i,j,sa)
    pairs+=1
 rev+=1
 out=[export(k,models[k],rev) for k in sorted(dirty)]
 upto=end
 receipt=dict(revision=rev,upto=upto,dirty=len(dirty),seam_pairs=pairs,max_triangles=max(m['triangles'] for m in out),seconds=time.perf_counter()-t,models=out)
 receipts.append(receipt);(root/'worker_report.json').write_text(json.dumps(receipts,indent=2))
 publish(ipc/f'b{rev}.txt',json.dumps([rev,upto,[[m['i'],m['j'],m['triangles']] for m in out]],separators=(',',':')))
 print('PUBLISHED',rev,upto,len(dirty),round(receipt['seconds'],3),flush=True);pending=rev
else:raise TimeoutError('worker deadline')
