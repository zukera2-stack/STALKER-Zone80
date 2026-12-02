from pathlib import Path
import sys,json,hashlib,time
a=Path(r'D:\Zone80\Production\WorldGIS_20261130')
sys.path.insert(0,str(a/'ImageryCompare2021Q23_01'/'python'))
import numpy as np
r=Path(__file__).parent;p=r.parent;n=4096;m=8192
q=p/'NativeNavigable13Review01'/'candidate-height.f32';o=a/'WorldAssembly01'/'GRMWorldNatural01'/'height.f32';fp=p/'NativeMaskShore11Review01'/'geometry-flags.u8'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(q)=='48e92b3dd9c1503743883208e1429b15f03a9e004efb7fcc9cffdc140fb08f0e'
assert sha(o)=='aea10b00c373e6bea33609669591e86f13506bec6c97a15cee55362f581d4300'
assert sha(fp)=='b30d23cec539c81181467e6a5cf9a9f917d60fccac41f99d61141b00497fc140'
t0=time.monotonic()
old=np.memmap(q,dtype='<f4',mode='r',shape=(n,n));raw=np.memmap(o,dtype='<f4',mode='r',shape=(n,n));f=np.memmap(fp,dtype='uint8',mode='r',shape=(m,m))[::-1]
wet=old<0
# Protect all wet vertices and every previously dry sample at 5m and 10m
# for both possible triangulations and bilinear. For each mixed cell,
# compute a sufficient positive-vertex lower bound: multiply ALL positive
# contributors by at least (-negative sum + epsilon)/positive sum.
floor=np.where(wet,old,np.minimum(old,.01)).astype(np.float32)
mixed=(wet[:-1,:-1]|wet[1:,:-1]|wet[:-1,1:]|wet[1:,1:])&~(wet[:-1,:-1]&wet[1:,:-1]&wet[:-1,1:]&wet[1:,1:])
y,x=np.nonzero(mixed)
coords=[(y,x),(y,x+1),(y+1,x),(y+1,x+1)]
h=np.stack([old[yy,xx] for yy,xx in coords]).astype(np.float64)
pos=np.maximum(h,0);neg=np.minimum(h,0)
factor=np.zeros_like(pos)
def weights(u,v):
 return [(1-u,u-v,0,v) if v<=u else (1-v,0,v-u,u),(1-u-v,u,v,0) if u+v<=1 else (0,1-v,1-u,u+v-1),((1-u)*(1-v),u*(1-v),(1-u)*v,u*v)]
samples=[(u,v) for offsets in [(.125,.375,.625,.875),(.25,.75)] for u in offsets for v in offsets]
for u,v in samples:
 for w in weights(u,v):
  w=np.array(w)[:,None];P=(pos*w).sum(axis=0);N=(neg*w).sum(axis=0)
  ratio=np.where((P+N>=0)&(P>0),np.minimum(1,(-N+1e-5)/np.maximum(P,1e-30)),0)
  factor=np.maximum(factor,np.where(w>0,ratio[None,:],0))
for i,(yy,xx) in enumerate(coords):
 np.maximum.at(floor,(yy,xx),np.where(h[i]>=0,np.minimum(h[i],pos[i]*factor[i]),h[i]).astype(np.float32))
del h,pos,neg,factor
for edge in [np.s_[0,:],np.s_[-1,:],np.s_[:,0],np.s_[:,-1]]:
 floor[edge]=np.maximum(floor[edge],np.minimum(old[edge],.25))
assert np.all(floor<=old)
print('SHORE_GUARDS',len(y),flush=True)
# Identify original audit candidates. Only propagate from genuinely artificial
# edges with 10m drop and at least 5m increase relative to original.
def near(bit):
 b=np.zeros((n,n),bool)
 for j in range(2):
  for i in range(2):b|=(f[j::2,i::2]&bit)!=0
 for _ in range(5):
  c=b.copy();c[1:,:]|=b[:-1,:];c[:-1,:]|=b[1:,:];c[:,1:]|=b[:,:-1];c[:,:-1]|=b[:,1:];b=c
 return b
wl=near(4);ow=near(3);hydro=wl|ow
g=np.array(old);gf=g.ravel();of=old.ravel();rf=raw.ravel();ff=floor.ravel()
seed=[]
for axis in (0,1):
 d=np.diff(old,axis=axis);orig=np.abs(np.diff(raw,axis=axis))
 adjacent=(hydro[:-1,:]|hydro[1:,:]) if axis==0 else (hydro[:,:-1]|hydro[:,1:])
 y,x=np.nonzero((np.abs(d)>=10)&(np.abs(d)-orig>=5)&adjacent)
 i=y*n+x;j=i+(n if axis==0 else 1);hi=np.where(of[i]>of[j],i,j);lo=np.where(of[i]>of[j],j,i)
 target=np.maximum(ff[hi],of[lo]+np.abs(rf[hi]-rf[lo])+2)
 change=(target<gf[hi]-1e-5)&(of[hi]>=0)
 np.minimum.at(gf,hi[change],target[change]);seed.append(hi[change])
front=np.unique(np.concatenate(seed));print('SEED',len(front),flush=True)
# Lower-envelope propagation with local original edge slope + 2m allowance.
# The wave is confined by the pre-existing terrain, not by a global filter.
# Wet vertices and sample guards are immovable.
for cycle in range(100):
 if not len(front):break
 new=[]
 for shift in (-n,n,-1,1):
  y=front//n;x=front%n
  valid=(y>0 if shift==-n else y<n-1 if shift==n else x>0 if shift==-1 else x<n-1)
  i=front[valid];j=i+shift
  v=np.maximum(ff[j],gf[i]+np.abs(rf[i]-rf[j])+2)
  change=(of[j]>=0)&(v<gf[j]-1e-5)
  np.minimum.at(gf,j[change],v[change]);new.append(j[change])
 front=np.unique(np.concatenate(new))
 if cycle%10==0:print('WAVE',cycle+1,'front',len(front),flush=True)
else:raise RuntimeError('wave did not converge')
assert np.all(g<=old) and np.array_equal(g<0,wet) and np.array_equal(g[wet],old[wet])
assert min(g[0,:].min(),g[-1,:].min(),g[:,0].min(),g[:,-1].min())>=.25
# Recheck changed cells at all 60 sample/interpolation combinations.
changed=g!=old
y,x=np.nonzero(changed[:-1,:-1]|changed[1:,:-1]|changed[:-1,1:]|changed[1:,1:])
before=[old[y,x],old[y,x+1],old[y+1,x],old[y+1,x+1]]
after=[g[y,x],g[y,x+1],g[y+1,x],g[y+1,x+1]]
bad=0;bad_out=0;changed5=0
for u,v in samples:
 for w in weights(u,v):
  b=sum(w[i]*before[i].astype(np.float64) for i in range(4));c=sum(w[i]*after[i].astype(np.float64) for i in range(4))
  bad+=int(np.count_nonzero((b<0)!=(c<0)))
  bad_out+=int(np.count_nonzero((b>=0)&(c<0)))
print('SAMPLE_QA',bad,bad_out,flush=True)
assert bad==0
def stats(z):
 sev=np.zeros((n,n),np.float32)
 count={}
 for axis in (0,1):
  d=np.abs(np.diff(z,axis=axis));orig=np.abs(np.diff(raw,axis=axis))
  for dest in ([np.s_[:-1,:],np.s_[1:,:]] if axis==0 else [np.s_[:,:-1],np.s_[:,1:]]):
   use=(d-orig>=5)&(d>sev[dest]);sev[dest][use]=d[use]
 for name,mask in [('wetland_only',wl&~ow),('open_water_or_overlap',ow),('outside_proxy',~hydro)]:
  count[name]=dict(max_induced_drop_m=float(sev[mask].max()) if mask.any() else 0,nodes={str(v):int((mask&(sev>=v)).sum()) for v in (10,20,30,35)})
 return count
b=stats(old);c=stats(g)
print('BEFORE',json.dumps(b),flush=True);print('AFTER',json.dumps(c),flush=True)
report=dict(status='TARGETED_ARTIFICIAL_BANK_REVIEW',source_sha256=sha(q),changed_nodes=int(changed.sum()),negative_nodes=int(wet.sum()),max_lower_m=float((old-g).max()),all_wet_vertices_exact=True,all_5m_10m_samples_exact=True,wetland_samples_preserved=True,wetland_nodes_preserved=False,shoreline_sample_changes=bad,baseline=b,candidate=c,owner_transect=[dict(y=y,old=float(old[y//20,1812]),new=float(g[y//20,1812])) for y in range(4300,4441,20)],elapsed=time.monotonic()-t0,method='Only lower dry vertices seeded by >=10m drop and >=5m excess over original, propagate original absolute slope plus 2m per 20m edge, constrained by wet vertices, dry sample lower bounds, and world edge floor 0.25m. No guarantee continuous exact contour or every slope reduced.')
g.astype('<f4').tofile(r/'candidate-height.f32')
report['candidate_sha256']=sha(r/'candidate-height.f32')
(r/'result.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report),flush=True)
