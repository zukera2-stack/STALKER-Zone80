from pathlib import Path
import sys,json,hashlib,time,collections,heapq,math
r=Path(__file__).parent;a=r.parent.parent
sys.path.insert(0,str(a.parent/'ImageryCompare2021Q23_01'/'python'))
import numpy as np
n=4096;m=8192;p=r.parent/'NativeMaskShore11Review01'
g=np.memmap(r/'candidate-height.f32',dtype='<f4',mode='r',shape=(n,n))
old=np.memmap(r.parent/'NativeRounded12Review02'/'candidate-height.f32',dtype='<f4',mode='r',shape=(n,n))
f=np.memmap(p/'geometry-flags.u8',dtype='uint8',mode='r',shape=(m,m))[::-1]
w=np.memmap(p/'water-centers.u8',dtype='uint8',mode='r',shape=(m,m))[::-1]!=0
def sample(z,u,v):
 A,B,C,D=z
 return (A*(1-u)+B*(u-v)+D*v if v<=u else A*(1-v)+C*(v-u)+D*u,
 A*(1-u-v)+B*u+C*v if u+v<=1 else B*(1-v)+C*(1-u)+D*(u+v-1),
 A*(1-u)*(1-v)+B*u*(1-v)+C*(1-u)*v+D*u*v)
# independent audit only changed cells, both diagonals plus bilinear.
delta=g!=old
y,x=np.nonzero(delta[:-1,:-1]|delta[1:,:-1]|delta[:-1,1:]|delta[1:,1:])
before=[old[y,x],old[y,x+1],old[y+1,x],old[y+1,x+1]]
after=[g[y,x],g[y,x+1],g[y+1,x],g[y+1,x+1]]
newoutside=0;changed5=0
for v in (.125,.375,.625,.875):
 for u in (.125,.375,.625,.875):
  b=sample(before,u,v);c=sample(after,u,v)
  allow=(f[y*2+int(v*2),x*2+int(u*2)]&3)!=0
  for bb,cc in zip(b,c):
   newoutside+=int(((bb>=0)&(cc<0)&~allow).sum())
   changed5+=int(((bb<0)!=(cc<0)).sum())
assert newoutside==0,newoutside
print('FINE_QA',changed5,newoutside,flush=True)
# Whole-world depths, conservative across both triangle diagonals and bilinear.
rows=[]
for name,z in [('before',old),('after',g)]:
 h=np.full((m,m),np.nan,np.float32)
 for y in range(0,n-1,128):
  e=min(y+128,n-1);v=[z[y:e,:-1],z[y:e,1:],z[y+1:e+1,:-1],z[y+1:e+1,1:]]
  for j,t in enumerate((.25,.75)):
   for i,u in enumerate((.25,.75)):h[2*y+j:2*e:2,i:m-2:2]=np.maximum.reduce(sample(v,u,t))
 row={}
 for label,bit in [('river',2),('lake',1)]:
  mask=((f&bit)!=0)&w&np.isfinite(h);d=-h[mask]
  row[label]=dict(count=int(mask.sum()),max_m=float(d.max()),median_m=float(np.median(d)),at_least={str(t):int((d>=t).sum()) for t in (1,1.5,2,2.5,3)})
 rows.append(row);print(name,json.dumps(row),flush=True)
 if name=='after':deep=h<=-1.5
# Erode 10m sample depth map one cell for hull clearance. Search a local
# continuous route in the previously inspected main river, no teleporting.
safe=np.zeros((m,m),bool);safe[1:-1,1:-1]=True
for dy in range(3):
 for dx in range(3):safe[1:-1,1:-1]&=deep[dy:m-2+dy,dx:m-2+dx]
safe&=(f&2)!=0
# BFS within bounded crop around prior main river site. Start at nearest safe center.
Y,X=4163,4031;rad=150
s=safe[Y-rad:Y+rad+1,X-rad:X+rad+1];ys,xs=np.nonzero(s)
assert len(ys)
i=np.argmin((ys-rad)**2+(xs-rad)**2);start=(int(ys[i]),int(xs[i]))
prev={start:None};q=collections.deque([start]);last=start
while q:
 t=q.popleft()
 if (t[0]-start[0])**2+(t[1]-start[1])**2>(last[0]-start[0])**2+(last[1]-start[1])**2:last=t
 if (last[0]-start[0])**2+(last[1]-start[1])**2>=60**2:break
 for dy,dx in [(0,1),(1,0),(0,-1),(-1,0)]:
  u=t[0]+dy,t[1]+dx
  if 0<=u[0]<s.shape[0] and 0<=u[1]<s.shape[1] and s[u] and u not in prev:prev[u]=t;q.append(u)
path=[];t=last
while t is not None:path.append(t);t=prev[t]
path.reverse()
# simplify by line of sight within safe grid, 5m step, use short waypoints.
def lineok(a,b):
 d=math.dist(a,b);k=max(1,math.ceil(d*2))
 for j in range(k+1):
  y,x=[round(a[i]+(b[i]-a[i])*j/k) for i in (0,1)]
  if not s[y,x]:return False
 return True
way=[path[0]];i=0
while i<len(path)-1:
 j=min(i+8,len(path)-1)
 while j>i+1 and not lineok(path[i],path[j]):j-=1
 way.append(path[j]);i=j
route=[[(X-rad+x)*10+5,(Y-rad+y)*10+5] for y,x in way]
length=sum(math.dist(a,b) for a,b in zip(route,route[1:]))
out=dict(status='DEPTH_AND_SHORE_QA',new_outside_5m_proxy=newoutside,changed_5m_interpolation_samples=changed5,depth=rows,route=route,route_m=length,route_min_depth_threshold_m=1.5,route_clearance_sample_m=10,notes='Both diagonals plus bilinear; route uses raster samples, not runtime. 5m outside guard uses 10m source pixel footprint, not exact vector boundary.')
assert length>=200,(length,route)
(r/'navigation-qc.json').write_text(json.dumps(out,indent=2));print(json.dumps(out),flush=True)
