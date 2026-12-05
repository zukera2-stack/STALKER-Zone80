from pathlib import Path
import sys,json,hashlib
a=Path(r'D:\Zone80\Production\WorldGIS_20261130')
sys.path.insert(0,str(a/'ImageryCompare2021Q23_01'/'python'))
import numpy as np
p=a/'WorldAssembly01'/'Zone80NativeWater03';r=p/'NativeSteepBank14Review03';old=p/'NativeNavigable13Review01'
n=4096;m=8192
def sha(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
z=np.memmap(r/'candidate-height.f32',dtype='<f4',mode='r',shape=(n,n));b=np.memmap(old/'candidate-height.f32',dtype='<f4',mode='r',shape=(n,n))
assert sha(r/'candidate-height.f32')=='428270115071e37590804a4026326d6ec99043c9e4ec53b478a6de426f4da859'
assert np.all(z<=b) and np.array_equal(z[z<0],b[b<0])
w=np.memmap(old/'water-centers.u8',dtype='uint8',mode='r',shape=(m,m))[::-1]
out=np.array(w);mismatch=0
for y in range(0,n-1,128):
 e=min(n-1,y+128);A,B,C,D=z[y:e,:-1],z[y:e,1:],z[y+1:e+1,:-1],z[y+1:e+1,1:]
 for j,v in enumerate((.25,.75)):
  for i,u in enumerate((.25,.75)):
   h=A+(C-A)*v+(B-A)*u if u+v<=1 else B+(C-D)-(C-D)*u-(B-D)*v
   sl=np.s_[2*y+j:2*e:2,i:m-2:2]
   mismatch+=int(np.count_nonzero((h<0)!=(w[sl]!=0)));out[sl]=(h<0)
assert mismatch==0
assert not np.any(w[-2:,:]) and not np.any(w[:,-2:])
out[::-1].tofile(r/'water-centers.u8')
assert sha(r/'water-centers.u8')==sha(old/'water-centers.u8')
def d(x,y,z):
 ix=int(x//20);iy=int(y//20);u=x/20-ix;v=y/20-iy
 A,B,C,D=map(float,(z[iy,ix],z[iy,ix+1],z[iy+1,ix],z[iy+1,ix+1]))
 return -max(A*(1-u)+B*(u-v)+D*v if v<=u else A*(1-v)+C*(v-u)+D*u,A*(1-u-v)+B*u+C*v if u+v<=1 else B*(1-v)+C*(1-u)+D*(u+v-1),A*(1-u)*(1-v)+B*u*(1-v)+C*(1-u)*v+D*u*v)
routes={}
import math
for name,fn in [('curved','navigation-qc.json'),('straight','straight-boat-route.json')]:
 route=json.loads((old/fn).read_text())['route'];depths=[[],[]]
 for A,B in zip(route,route[1:]):
  steps=math.ceil(math.dist(A,B)/5)
  for t in np.linspace(0,1,steps+1):
   x,y=[A[i]+float(t)*(B[i]-A[i]) for i in range(2)]
   depths[0].append(d(x,y,b));depths[1].append(d(x,y,z))
 assert np.all(np.array(depths[1])>=np.array(depths[0])-1e-8)
 routes[name]=dict(before_min_m=min(depths[0]),after_min_m=min(depths[1]),samples=len(depths[0]))
q=dict(status='PASS_INDEPENDENT_NATIVE_CENTER_AND_ROUTE_QA',water_sha256=sha(r/'water-centers.u8'),native_center_mismatch=mismatch,edge_floor_m=float(min(z[0,:].min(),z[-1,:].min(),z[:,0].min(),z[:,-1].min())),routes=routes,repeat_sha256=sha(p/'NativeSteepBank14Repeat01'/'candidate-height.f32'),physical_boat_test='NOT RUN for review14; only geometric depth')
(r/'independent-qc.json').write_text(json.dumps(q,indent=2));print(json.dumps(q),flush=True)
