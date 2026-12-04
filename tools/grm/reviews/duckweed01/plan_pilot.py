from pathlib import Path
import numpy as np,json,hashlib,math
p=Path(__file__).parent;a=p.parent/'Zone80NativeWater03'
def sha(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
fp=a/'NativeMaskShore11Review01'/'geometry-flags.u8';hp=a/'NativeRiverBanks15Review01'/'candidate-height.f32';wp=a/'NativeRiverBanks15Review01'/'water-centers.u8'
assert sha(fp)=='b30d23cec539c81181467e6a5cf9a9f917d60fccac41f99d61141b00497fc140'
assert sha(hp)=='8b041bbd5e45d079026777b3e12804b1f04c1ab454bd0c332f6a8e1bee427c83'
assert sha(wp)=='1b395ec488e8840f1ddbf9effbea922a3877822acb7d96463fae60c4857d2e19'
f=np.memmap(fp,dtype='u1',mode='r',shape=(8192,8192))[::-1]
w=np.memmap(wp,dtype='u1',mode='r',shape=f.shape)[::-1]
h=np.memmap(hp,dtype='<f4',mode='r',shape=(4096,4096))
def admit(x,y,r):
 # Circumscribed circle -> bounding square, every intersected source cell.
 x0,x1=math.floor((x-r)/10),math.floor((x+r)/10);y0,y1=math.floor((y-r)/10),math.floor((y+r)/10)
 if x0<0 or y0<0 or x1>=8190 or y1>=8190:return False
 g=f[y0:y1+1,x0:x1+1]
 if not np.all((g&4)!=0) or np.any((g&10)!=0) or not np.all(w[y0:y1+1,x0:x1+1]!=0):return False
 # Every vertex of each touched terrain cell. Convex interpolation bounds, both diagonals.
 a0,a1=math.floor((x-r)/20),math.floor((x+r)/20)+1;b0,b1=math.floor((y-r)/20),math.floor((y+r)/20)+1
 z=h[b0:b1+1,a0:a1+1]
 return bool(z.size and np.all(z<=-.08) and np.all(z>=-1.4))
rng=np.random.default_rng(8015)
# Review-only geometry plan near owner-approved wetland; no runtime placement or WRP write.
candidates=[]
for cy in range(4300,4640,20):
 for cx in range(35960,36560,20):
  if admit(cx,cy,1):candidates.append((cx,cy))
if not candidates:
 # Nearby broad marsh example already recorded in prior D12 review.
 for cx0,cy0 in [(46980,11780),(26300,14860),(32800,34140)]:
  for cy in range(cy0-120,cy0+120,20):
   for cx in range(cx0-120,cx0+120,20):
    if admit(cx,cy,1):candidates.append((cx,cy))
  if candidates:break
assert candidates,'No conservative full-cell shallow patch in inspected marsh samples'
cx,cy=min(candidates,key=lambda v:(v[0]-36240)**2+(v[1]-4440)**2)
pts=[]
for _ in range(1800):
 x=float(cx+rng.uniform(-50,50));y=float(cy+rng.uniform(-50,50))
 name,size=[('small',2),('medium',4),('sparse',8)][int(rng.choice(3,p=[.4,.45,.15]))]
 r=size/math.sqrt(2)
 if not admit(x,y,r):continue
 if any((x-q['x'])**2+(y-q['y'])**2<(r+q['radius']+.45)**2 for q in pts):continue
 pts.append(dict(model=name,x=x,y=y,z_asl=.035,azimuth=float(rng.uniform(0,360)),radius=r))
 if len(pts)>=32:break
assert pts and all(admit(q['x'],q['y'],q['radius']) for q in pts)
report=dict(status='REVIEW_PLAN_ONLY',count=len(pts),model_counts={n:sum(q['model']==n for q in pts) for n in ('small','medium','sparse')},max_triangles=2*len(pts),full_footprint_native_height_bounds=[-1.4,-.08],world_unchanged=True,placement_executed=False)
(p/'pilot-plan.local.json').write_text(json.dumps(dict(center=[cx,cy],instances=pts,report=report),indent=2))
(p/'pilot-report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report),flush=True)
