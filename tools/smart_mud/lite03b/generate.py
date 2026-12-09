from pathlib import Path
import math,sys,hashlib,json
root=Path(sys.argv[1]);old=Path(sys.argv[2]);c=Path(sys.argv[3])
sys.path[:0]=[str(c/'constructor/master'),str(c/'qa/lod_audit')]
from mlod_codec import encode,pack
from lod_mesh import parse,cross,sub,norm,lodname
src=root/'source/z80_mud_lite03b'
source=(old/'generate.py').read_text(encoding='utf-8-sig')
ns={'math':math};exec(compile(source[source.index('D=.15;'):source.index('rows=[profile')],'accepted_profile','exec'),ns)
profile=ns['profile']
ref=[profile(-4+.2*i) for i in range(41)]
keep=list(range(33))
for k in [3,5,7,10,12,14,18,20,22,25,27,29]:
 i=keep.index(k);a,b=keep[i-1],keep[i+1]
 err=max(abs(row[k][1]-(row[a][1]+(row[b][1]-row[a][1])*(row[k][0]-row[a][0])/(row[b][0]-row[a][0]))) for row in ref)
 if err<=.026:keep.remove(k)
assert len(keep)==21
mud=br'a3\map_data\gdt_mud_co.paa';water=br'z80_mud_lite03b\data\water_co.paa'
centers=(-.917186,.849944)
def section(y):
 row=profile(y)
 out=[]
 for k in keep:
  x,z=row[k]
  if 2<=k<=15:x+=centers[0]+.8
  if 17<=k<=30:x+=centers[1]-.8
  out.append((x,z))
 assert all(a[0]<b[0] for a,b in zip(out,out[1:])),out
 return out
# 8 phase variants, 1m long, sample every 25 cm. Shared boundary profiles exactly match.
sections=[[section(-4+k+j/4) for j in range(5)] for k in range(8)]
assert all(sections[k][-1]==sections[(k+1)%8][0] for k in range(8))
def make(name,rows,phase):
 M=len(rows[0]);N=len(rows)-1
 v=[(x,-.5+j/N,z) for j,row in enumerate(rows) for x,z in row]
 faces=[];textures=[]
 def tri(a,b,c,tex):
  p,q,r=[v[i] for i in (a,b,c)]
  assert norm(cross(sub(q,p),sub(r,p)))>1e-10
  faces.append([a,b,c]);textures.append(tex)
 for j in range(N):
  for i in range(M-1):
   a=j*M+i;b=a+1;c=b+M;d=a+M
   tex=water if all(v[k][2]==.003 for k in (a,b,c,d)) else mud
   tri(a,b,c,tex);tri(a,c,d,tex)
 top=len(faces)
 for j in (0,N):
  for i in range(M-1):
   a=j*M+i;b=a+1;va=v[a];vb=v[b];u=len(v)
   v.extend([(va[0],va[1],0),(vb[0],vb[1],0)])
   if j==0:tri(u,u+1,b,mud);tri(u,b,a,mud)
   else:tri(u,b,u+1,mud);tri(u,a,b,mud)
 for i in (0,M-1):
  a=i;b=N*M+i;va=v[a];vb=v[b];u=len(v)
  v.extend([(va[0],va[1],0),(vb[0],vb[1],0)])
  if i==0:tri(u,a,b,mud);tri(u,b,u+1,mud)
  else:tri(u,b,a,mud);tri(u,u+1,b,mud)
 acc=[[0.,0.,0.] for p in v]
 for f in faces[:top]:
  a,b,c=[v[i] for i in f];n=cross(sub(b,a),sub(c,a));assert n[2]>0
  for i in f:
   for j in range(3):acc[i][j]+=n[j]
 ns=[]
 for i in range((N+1)*M):
  x,y,z=[k/norm(acc[i]) for k in acc[i]];ns.append((x,z,y))
 fs=[]
 for j,(f,t) in enumerate(zip(faces,textures)):
  if j<top:ids=f
  else:
   a,b,c=[v[i] for i in f];n=cross(sub(b,a),sub(c,a));x,y,z=[k/norm(n) for k in n]
   ids=[len(ns)]*3;ns.append((x,z,y))
  fs.append(([(i,ni,v[i][0]*2,(v[i][1]+phase+.5)*.6+v[i][2]*2) for i,ni in zip(f,ids)],0,t,b''))
 def prop(k,x):return k.encode().ljust(64,b'\0')+x.encode().ljust(64,b'\0')
 pts=[(x,z,y,0) for x,y,z in v]
 out=pack('4sII',b'MLOD',257,1)+encode({'flags':0,'res':1.},pts,ns,fs,{},[prop('autocenter','0'),prop('class','house')])
 p=src/'models'/f'{name}.p3d';p.write_bytes(out);a=parse(p);assert len(a)==1 and len(a[0]['faces'])==len(fs) and len(a[0]['pts'])==len(pts)
 wf=[f for f,t in zip(faces,textures) if t==water];assert all(v[i][2]==.003 for f in wf for i in f)
 return dict(name=name,triangles=len(fs),vertices=len(pts),water_triangles=len(wf),lods=[lodname(l['res']) for l in a],sha256=hashlib.sha256(out).hexdigest())
rows=[make('intact',[[(-2,.15),(2,.15)]]*2,0)]+[make(f'rut{k}',ss,k) for k,ss in enumerate(sections)]
assert rows[0]['water_triangles']==0 and all(r['water_triangles']==16 for r in rows[1:])
# Phase UV repeats at 8m (4.8 texture repeats), fix later if seam visible.
classes=['Z80_MudLite03B_Intact']+[f'Z80_MudLite03B_Rut{k}' for k in range(8)]
units=','.join('"'+x+'"' for x in classes)
cfg='class CfgPatches {class Z80_MudLite03B {units[]={'+units+'};weapons[]={};requiredVersion=2.10;requiredAddons[]={"Z80_MudLite02"};};};\nclass CfgVehicles {class Z80_MudLite02_Rut;'
for cl,row in zip(classes,rows):
 cfg+='class '+cl+': Z80_MudLite02_Rut {scope=2;scopeCurator=2;displayName="'+cl+'";model="\\z80_mud_lite03b\\models\\'+row['name']+'.p3d";};'
cfg+='};'
(src/'config.cpp').write_text(cfg,encoding='ascii')
(root/'mesh_report.json').write_text(json.dumps(dict(profile='LITE03A Far transverse simplification, resampled per 1m module',centers=centers,phase_seams_exact=True,models=rows),indent=2))
print(json.dumps(rows))
