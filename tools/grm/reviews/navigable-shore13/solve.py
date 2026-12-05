from pathlib import Path
import sys,json,hashlib,time,math,shutil
r=Path(__file__).parent;a=r.parent.parent
sys.path.insert(0,str(a.parent/'ImageryCompare2021Q23_01'/'python'))
import numpy as np
start=time.monotonic()
p=a/'Zone80NativeWater03'/'NativeMaskShore11Review01'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(p/'candidate-height.f32')=='03dd738fcef0ebc38c2b4aa9ebf2a0579fbda0ff76a037cc7a463809a275aa34'
assert sha(p/'geometry-flags.u8')=='b30d23cec539c81181467e6a5cf9a9f917d60fccac41f99d61141b00497fc140'
n=4096;m=8192
old=np.memmap(r.parent/'NativeRounded12Review02'/'candidate-height.f32',dtype='<f4',mode='r',shape=(n,n))
f=np.memmap(p/'geometry-flags.u8',dtype='uint8',mode='r',shape=(m,m))[::-1]
g=np.array(old);wet=g<0
# Protect each cell touched by a wetland sample, and all its vertices.
# Also protect every small/isolated wet vertex and adjacent vertices.
blocked=np.zeros((n,n),bool);near=np.zeros((n,n),bool)
for j in range(2):
 for i in range(2):
  marsh=(f[j:m-2:2,i:m-2:2]&4)!=0
  perm=(f[j:m-2:2,i:m-2:2]&3)!=0
  for dy in range(2):
   for dx in range(2):
    blocked[dy:n-1+dy,dx:n-1+dx]|=marsh
    near[dy:n-1+dy,dx:n-1+dx]|=perm
ct=np.zeros((n-2,n-2),np.uint8)
for dy in range(3):
 for dx in range(3):ct+=wet[dy:n-2+dy,dx:n-2+dx]
tiny=np.zeros((n,n),bool);tiny[1:-1,1:-1]=wet[1:-1,1:-1]&(ct<5)

eligible=np.zeros((n,n),bool)
eligible[1:-1,1:-1]=(ct>0)&(ct<9)
eligible&=near&~blocked
eligible[:2,:]=False;eligible[-2:,:]=False;eligible[:,:2]=False;eligible[:,-2:]=False
# Use exact triangle gradients around every crossing edge for both possible diagonals.
# Coordinates in local grid; coefficient vectors for gradient components.
from collections import defaultdict
def triangles(mode,rx,ry):
 A=(rx,ry);B=(rx+1,ry);C=(rx,ry+1);D=(rx+1,ry+1)
 return [(A,B,D),(A,C,D)] if mode==0 else [(A,B,C),(B,C,D)]
def coeff(t):
 mat=np.array([[1,x,y] for x,y in t],float)
 return np.linalg.inv(mat)[1:,:].astype(np.float32)
stencils=[]
for mode in (0,1):
 edges=defaultdict(list)
 for yy in range(-2,2):
  for xx in range(-2,2):
   for t in triangles(mode,xx,yy):
    for i,j in [(0,1),(1,2),(0,2)]:edges[tuple(sorted((t[i],t[j])))].append(t)
 for e,ts in edges.items():
  if len(ts)==2 and any((0,0) in t for t in ts):stencils.append((e,ts[0],coeff(ts[0]),ts[1],coeff(ts[1])))
def cost(y,x,vals):
 ans=np.zeros((len(vals),len(y)),np.float32)
 for e,t1,c1,t2,c2 in stencils:
  sel=(wet[y+e[0][1],x+e[0][0]]!=wet[y+e[1][1],x+e[1][0]])
  ids=np.flatnonzero(sel)
  if not len(ids):continue
  yy,xx=y[ids],x[ids]
  def gradient(t,c):
   gx=np.zeros((len(vals),len(ids)),np.float32);gy=gx.copy()
   for j,(dx,dy) in enumerate(t):
    v=vals[:,ids] if (dx,dy)==(0,0) else g[yy+dy,xx+dx][None,:]
    gx+=c[0,j]*v;gy+=c[1,j]*v
   return gx,gy
  ax,ay=gradient(t1,c1);bx,by=gradient(t2,c2)
  co=np.clip((ax*bx+ay*by)/np.maximum(1e-12,np.sqrt((ax*ax+ay*ay)*(bx*bx+by*by))),-1,1)
  # Penalize strong changes of shoreline tangent, softly penalize small turns.
  ans[:,ids]+=1-co+2*np.maximum(0,.70710678-co)**2
 return ans
ys,xs=np.nonzero(eligible);print('ELIGIBLE',len(ys),'STENCILS',len(stencils),flush=True)
# Three-color separation: no two simultaneously changed vertices share an affected edge stencil.
# Smooth source occupancy at 10m, reconstruct a continuous target at 5m.
# Local filtering only, no global shape inflation or displacement.
target=(f&3)!=0
def desired(y,x,u,v):
 # coordinates in 10m raster-center units; bilinear interpolation of Gaussian-like 3x3 filter
 X=2*x+2*u-.5;Y=2*y+2*v-.5
 ix=np.floor(X).astype(int);iy=np.floor(Y).astype(int)
 tx=X-ix;ty=Y-iy
 value=np.zeros(len(y),np.float32)
 for dy,wy in [(-1,1),(0,2),(1,1)]:
  for dx,wx in [(-1,1),(0,2),(1,1)]:
   for j in (0,1):
    for i in (0,1):
     value+=target[iy+dy+j,ix+dx+i]*(wx*wy/16)*(tx if i else 1-tx)*(ty if j else 1-ty)
 return value
# retain existing wetlands and vertex signs, but allow bidirectional shoreline fitting.
# Unlike review12, tiny ponds are eligible if their 10m water and vertex signs survive.

for cycle in range(4):
 changes=0
 for cy in range(3):
  for cx in range(3):
   sel=(ys%3==cy)&(xs%3==cx);y,x=ys[sel],xs[sel];v=g[y,x];base=old[y,x]
   lo=np.where(base<0,base-np.minimum(.8,-base),np.maximum(.005,base-np.minimum(base*.7,1.2)))
   hi=np.where(base<0,np.minimum(-.005,base+np.minimum(-base*.75,.8)),base+np.minimum(base*.8+.05,1.2))
   vals=np.stack([v,lo,.5*(lo+v),.5*(hi+v),hi])
   c=cost(y,x,vals)
   for oy in (-1,0):
    for ox in (-1,0):
     corners=[(ox,oy),(ox+1,oy),(ox,oy+1),(ox+1,oy+1)]
     kk=corners.index((0,0));h=np.stack([g[y+dy,x+dx] for dx,dy in corners])
     hh=np.stack([old[y+dy,x+dx] for dx,dy in corners])
     for u,t in [(u,t) for u in (.125,.375,.625,.875) for t in (.125,.375,.625,.875)]+[(u,t) for u in (.25,.75) for t in (.25,.75)]:
      weights=[(1-u,u-t,0,t) if t<=u else (1-t,0,t-u,u),(1-u-t,u,t,0) if u+t<=1 else (0,1-t,1-u,u+t-1),((1-u)*(1-t),u*(1-t),(1-u)*t,u*t)]
      fine=u in (.125,.375,.625,.875)
      if fine:
       mask=desired(y+oy,x+ox,u,t)
       allow=(f[2*(y+oy)+int(2*t),2*(x+ox)+int(2*u)]&3)!=0
      for w in weights:
       if w[kk]==0:continue
       zz=sum(h[j]*w[j] for j in range(4));ref=sum(hh[j]*w[j] for j in range(4))
       trial=zz[None,:]+w[kk]*(vals-v[None,:])
       if fine:
        # penalize deviation from a smoothed mask with soft transition.
        c+=.10*np.where(trial<0,1-mask[None,:],mask[None,:])
        c+=10000*((ref[None,:]>=0)&~allow[None,:]&(trial<0))
       else:
        c+=10000*((ref[None,:]<0)!=(trial<0))
   c+=.04*np.abs(vals-base[None,:])
   k=np.argmin(c,axis=0);new=vals[k,np.arange(len(y))]
   new=np.where(c[0]-c[k,np.arange(len(y))]>1e-5,new,v)
   changes+=int((new!=v).sum());g[y,x]=new
 print('FIT',cycle+1,'UPDATES',changes,flush=True)

# Deepen only vertices whose entire incident cells are already underwater,
# so zero-level shoreline is unaffected. Estimate local width using the number
# of 20m inward layers, not the total waterbody area.
inside=wet.copy()
layers=np.zeros((n,n),np.uint8)
for k in range(1,8):
 er=np.zeros_like(inside)
 er[1:-1,1:-1]=True
 for dy in range(3):
  for dx in range(3):er[1:-1,1:-1]&=inside[dy:n-2+dy,dx:n-2+dx]
 layers[er]=k;inside=er
# 1 inward layer => 1.5m; 2 =>2m; 3+ =>2.5/3m;
# lakes can reach 5m in wider interiors. Only source-confirmed permanent water.
river=np.zeros((n,n),bool);lake=river.copy()
for j in range(2):
 for i in range(2):
  for dy in range(2):
   for dx in range(2):
    river[dy:n-1+dy,dx:n-1+dx]|=(f[j:m-2:2,i:m-2:2]&2)!=0
    lake[dy:n-1+dy,dx:n-1+dx]|=(f[j:m-2:2,i:m-2:2]&1)!=0
use=(layers>0)&~blocked&(river|lake)
depth=np.where(river,np.minimum(3,.8+.6*layers),np.minimum(5,.8+.8*layers))
predeep=g.copy();g[use]=np.minimum(g[use],-depth[use])
assert np.array_equal(g<0,wet) and np.array_equal(g[blocked],old[blocked])
print('DEPTH_NODES',int((predeep!=g).sum()),flush=True)

# All contours are measured, not just vertices chosen for modification.
def edge_metrics(z):
 result=[]
 for mode in (0,1):
  sums=np.zeros(4,np.float64)
  for kind in ('h','v','diag'):
   if kind=='h':y,x=np.nonzero(wet[1:-1,:-1]!=wet[1:-1,1:]);y+=1
   elif kind=='v':y,x=np.nonzero(wet[:-1,1:-1]!=wet[1:,1:-1]);x+=1
   elif mode==0:y,x=np.nonzero(wet[:-1,:-1]!=wet[1:,1:])
   else:y,x=np.nonzero(wet[:-1,1:]!=wet[1:,:-1])
   if kind=='h':
    ax=z[y,x+1]-z[y,x];bx=ax
    ay=z[y+1,x+1]-z[y,x+1] if mode==0 else z[y+1,x]-z[y,x]
    by=z[y,x]-z[y-1,x] if mode==0 else z[y,x+1]-z[y-1,x+1]
   elif kind=='v':
    ay=z[y+1,x]-z[y,x];by=ay
    ax=z[y+1,x+1]-z[y+1,x] if mode==0 else z[y,x+1]-z[y,x]
    bx=z[y,x]-z[y,x-1] if mode==0 else z[y+1,x]-z[y+1,x-1]
   else:
    A,B,C,D=z[y,x],z[y,x+1],z[y+1,x],z[y+1,x+1]
    ax,ay,bx,by=(B-A,D-B,D-C,C-A) if mode==0 else (B-A,C-A,D-C,D-B)
   co=np.clip((ax*bx+ay*by)/np.maximum(1e-12,np.hypot(ax,ay)*np.hypot(bx,by)),-1,1)
   ang=np.degrees(np.arccos(co))
   sums += [len(ang),int((ang>45).sum()),int((ang>90).sum()),float(np.sum(ang.astype('float64')**2))]
  result.append(dict(diagonal=mode,crossings=int(sums[0]),turns_over45=int(sums[1]),turns_over90=int(sums[2]),angle_squared=float(sums[3])))
 return result
before=edge_metrics(old);after=edge_metrics(g)
print('ANGLES',json.dumps([before,after]),flush=True)
assert sum(x['turns_over45'] for x in after)<sum(x['turns_over45'] for x in before)
# Exact native interpolation is BC diagonal. Use old recorded raster as reference;
# no new wet samples anywhere since terrain only rises. Preserve last edge samples unchanged.
oldw=np.memmap(p/'water-centers.u8',dtype='uint8',mode='r',shape=(m,m))[::-1]
neww=np.array(oldw)
for y in range(0,n-1,256):
 ye=min(y+256,n-1)
 A,B,C,D=[g[y:ye,:-1],g[y:ye,1:],g[y+1:ye+1,:-1],g[y+1:ye+1,1:]]
 for j,v in enumerate((.25,.75)):
  for i,u in enumerate((.25,.75)):
   h=A+(C-A)*v+(B-A)*u if u+v<=1 else B+(C-D)-(C-D)*u-(B-D)*v # replaced below by exact native formula
   if u+v>1:h=B+(D-C)-(D-C)*u-(B-D)*v
   # Native expression: z10 + (z01-z11) - (z01-z11)*x - (z10-z11)*y? source d0111=z01-z11; return z10 + d0111 - d0111*x - d1011*y
   if u+v>1:h=B+(C-D)-(C-D)*u-(B-D)*v
   sl=np.s_[2*y+j:2*ye:2,i:m-2:2]
   # use old native raster for unchanged cells; evaluate only affected sample cells
   oa,ob,oc,od=old[y:ye,:-1],old[y:ye,1:],old[y+1:ye+1,:-1],old[y+1:ye+1,1:]
   affected=(A!=oa)|(B!=ob)|(C!=oc)|(D!=od)
   h0=oa+(oc-oa)*v+(ob-oa)*u if u+v<=1 else ob+(oc-od)-(oc-od)*u-(ob-od)*v
   # GRM code upper triangle is checked against its own stored raster.
   prior=oldw[sl]!=0
   assert not np.any(affected&((h0<0)!=prior)), 'native interpolation mismatch'
   neww[sl]=np.where(affected,h<0,prior)
assert not np.any((neww!=0)&(oldw==0))
assert np.array_equal(neww[(f&4)!=0],oldw[(f&4)!=0])
groups={}
for name,bit in [('river',2),('lake',1),('wetland',4),('permanent',3)]:
 mask=(f&bit)!=0
 total=int(mask.sum());b=int((mask&(oldw!=0)).sum());c=int((mask&(neww!=0)).sum())
 groups[name]=dict(total=total,before=b,after=c,loss_pp=100*(b-c)/max(total,1))
print('COVERAGE',json.dumps(groups),flush=True)
assert np.array_equal(neww,oldw), 'native 10m wet sample preservation'
g.astype('<f4').tofile(r/'candidate-height.f32');neww[::-1].tofile(r/'water-centers.u8')
report=dict(status='MASK_TARGET_NAVIGABLE_DEPTH_REVIEW',candidate_sha256=sha(r/'candidate-height.f32'),negative_nodes=int(wet.sum()),changed_nodes=int((g!=old).sum()),max_raise=float((g-old).max()),outside_new_water='10m exact; 5m no new wet outside pixel footprint constrained; not exact vector boundary',native_10m_exact=True,wetland_nodes_preserved=True,wetland_samples_preserved=True,metrics_before=before,metrics_after=after,coverage=groups,elapsed=time.monotonic()-start,source_sha256=sha(r.parent/'NativeRounded12Review02'/'candidate-height.f32'),depth_changed_nodes=int((predeep!=g).sum()),max_lower=float((old-g).max()))
(r/'result.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
