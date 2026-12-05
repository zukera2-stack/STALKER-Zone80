from pathlib import Path
import sys,json,math,collections
a=Path(r'D:\Zone80\Production\WorldGIS_20261130')
sys.path.insert(0,str(a/'ImageryCompare2021Q23_01'/'python'))
import numpy as np
p=a/'WorldAssembly01'/'Zone80NativeWater03'/'NativeNavigable13Review01'
g=np.memmap(p/'candidate-height.f32',dtype='<f4',mode='r',shape=(4096,4096))
f=np.memmap(p.parent.joinpath('NativeMaskShore11Review01','geometry-flags.u8'),dtype='uint8',mode='r',shape=(8192,8192))[::-1]
# 5 m conservative depths in a 3 km crop around the previous route.
x0,y0=1940,2000;N=160
A,B,C,D=[g[y0:y0+N,x0:x0+N],g[y0:y0+N,x0+1:x0+N+1],g[y0+1:y0+N+1,x0:x0+N],g[y0+1:y0+N+1,x0+1:x0+N+1]]
h=np.empty((4*N,4*N),np.float32)
for j,v in enumerate((.125,.375,.625,.875)):
 for i,u in enumerate((.125,.375,.625,.875)):
  h[j::4,i::4]=np.maximum.reduce([A*(1-u)+B*(u-v)+D*v if v<=u else A*(1-v)+C*(v-u)+D*u,A*(1-u-v)+B*u+C*v if u+v<=1 else B*(1-v)+C*(1-u)+D*(u+v-1),A*(1-u)*(1-v)+B*u*(1-v)+C*(1-u)*v+D*u*v])
river=np.repeat(np.repeat((f[2*y0:2*(y0+N),2*x0:2*(x0+N)]&2)!=0,2,axis=0),2,axis=1)
safe=(h<=-1.6)&river
dist=np.zeros(safe.shape,np.int16);er=safe.copy()
for i in range(1,21):
 dist[er]=i
 t=np.zeros_like(er);t[1:-1,1:-1]=True
 for dy in range(3):
  for dx in range(3):t[1:-1,1:-1]&=er[dy:er.shape[0]-2+dy,dx:er.shape[1]-2+dx]
 er=t
# Search straight corridors along 8 directions, prefer clearance then length.
best=None
for margin in (12,10,8,6,4):
 q=dist>=margin
 for dy,dx in [(0,1),(1,0),(1,1),(1,-1)]:
  v=np.argwhere(q)
  if not len(v):continue
  # dynamic run lengths by shifts in direction
  run=q.astype(np.int16)
  active=q.copy()
  for k in range(1,145):
   shift=np.roll(q,(-dy*k,-dx*k),(0,1))
   if dy:shift[-dy*k:,:]=False
   if dx>0:shift[:,-dx*k:]=False
   if dx<0:shift[:,:-dx*k]=False
   active&=shift
   if not active.any():break
   run[active]+=1
  idx=np.unravel_index(run.argmax(),run.shape);length=(int(run[idx])-1)*5*math.hypot(dx,dy)
  if best is None or length>best[0]:best=(length,idx,dy,dx,int(run[idx]),margin)
 if best and best[0]>=500:break
length,(y,x),dy,dx,count,margin=best
# cap at 500m, leave room before end
k=min(count-1,round(500/(5*math.hypot(dx,dy))))
route=[[round(x0*20+(x+dx*j)*5+2.5,1),round(y0*20+(y+dy*j)*5+2.5,1)] for j in [0,k]]
vals=[float(-h[y+dy*j,x+dx*j]) for j in range(k+1)]
out=dict(route=route,length=math.dist(*route),min_depth=min(vals),clearance_5m_layers=margin,original_failure_local_depth=[float(-h[round((41600-y0*20-2.5)/5),round((40450-x0*20-2.5)/5)])])
(p/'straight-boat-route.json').write_text(json.dumps(out,indent=2));print(json.dumps(out),flush=True)
