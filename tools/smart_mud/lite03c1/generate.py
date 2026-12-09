from pathlib import Path
import math,sys,hashlib,json
root=Path(sys.argv[1]);c=Path(sys.argv[2]);src=root/'source/z80_mud_lite03c1'
sys.path[:0]=[str(c/'constructor/master'),str(c/'qa/lod_audit')]
from mlod_codec import encode,pack
from lod_mesh import parse,cross,sub,norm,lodname
mud=br'a3\map_data\gdt_mud_co.paa'
water=br'a3\data_f\surfaces\surf_water_co.paa'
waterB=br'a3\map_altis\data\water\data\watersurface_ca.paa'
rv=br'a3\map_altis\data\water\data\calmwater_dirt.rvmat'
L=.75;angles=[-10,-5,0,5,10]
# Full-depth profile, flat floor, tapered outer shoulder to base (not a raised blanket).
# The two banks can be suppressed independently at crossing zones.
def profile(mask):
 out=[(-.42,.001),(-.29,.15),(-.16,.15),(-.13,.076),(-.10,.003),(.10,.003),(.13,.076),(.16,.15),(.29,.15),(.42,.001)]
 if mask&1:out[1]=(-.29,.30)
 else:out=out[4:]
 if mask&2:
  out[-2]=(.29,.30)
 else:out=out[:next(i for i,p in enumerate(out) if p[0]==.10)+1]
 return out
def make(name,rows,texwater=water,mat=rv,background=False):
 v=[];ns=[];fs=[]
 for row in rows:v.extend(row)
 M=len(rows[0]);N=len(rows)-1
 def tri(a,b,c,tex,material):
  p,q,r=[v[i] for i in (a,b,c)]
  n=cross(sub(q,p),sub(r,p));m=norm(n);assert m>1e-10 and n[2]>0
  nx,ny,nz=[x/m for x in n];ni=len(ns);ns.append((nx,nz,ny))
  fs.append(([(i,ni,v[i][0]*2,v[i][1]*2) for i in (a,b,c)],0,tex,material))
 for j in range(N):
  for i in range(M-1):
   a=j*M+i;b=a+1;c=b+M;d=a+M
   wet=not background and all(v[k][2]==.003 for k in (a,b,c,d))
   tex=texwater if wet else mud;material=mat if wet else b''
   tri(a,b,c,tex,material);tri(a,c,d,tex,material)
 def prop(k,x):return k.encode().ljust(64,b'\0')+x.encode().ljust(64,b'\0')
 pts=[(x,z,y,0) for x,y,z in v]
 out=pack('4sII',b'MLOD',257,1)+encode({'flags':0,'res':1.},pts,ns,fs,{},[prop('autocenter','0'),prop('class','house')])
 p=src/'models'/f'{name}.p3d';p.write_bytes(out);a=parse(p);assert len(a)==1 and len(a[0]['faces'])==len(fs) and len(a[0]['pts'])==len(pts)
 assert len(fs)>0
 return dict(name=name,triangles=len(fs),water_triangles=sum(f[3]==rv for f in fs),sha256=hashlib.sha256(out).hexdigest())
def segment(name,a,b,mask,tex=water):
 p=profile(mask);rows=[]
 for y,ang in [(-L/2,a),(L/2,b)]:
  t=math.tan(math.radians(ang));rows.append([(x,y-x*t,z) for x,z in p])
 return make(name,rows,tex)
rows=[]
for i,a in enumerate(angles):
 for j,b in enumerate(angles):
  for mask in range(4):rows.append(segment(f'r{i}_{j}_{mask}',a,b,mask))
rows.append(segment('water_b',0,0,3,waterB))
rows.append(make('mud_base',[[(-21,-15,.001),(21,-15,.001)],[(-21,15,.001),(21,15,.001)]],background=True))
# Verify same quantized joint miter yields exact endpoint on common bisector when angle is exact.
# For rounding error <=2.5deg, theoretical max transverse seam error (full width) estimated via tan.
report=dict(length_m=L,angle_variants=angles,model_count=len(rows),max_triangles=max(r['triangles'] for r in rows),models=rows,
 note='Bank suppression removes entire affected side; crossings can retain overlapping coplanar water; no dynamic terrain cut.')
(root/'mesh_report.json').write_text(json.dumps(report,indent=2))
(src/'config.cpp').write_text('class CfgPatches {class Z80_MudLite03C1 {units[]={};weapons[]={};requiredVersion=2.10;requiredAddons[]={"A3_Map_Data","A3_Map_Altis"};};};',encoding='ascii')
print('MODELS',len(rows),'MAX_TRIANGLES',report['max_triangles'])
