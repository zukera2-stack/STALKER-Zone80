import sys,json,hashlib
from pathlib import Path
r=Path(__file__).parent;a=r.parent.parent.parent
sys.path.insert(0,str(a/'ImageryCompare2021Q23_01'/'python'))
import numpy as np
n=8192
flags=np.memmap(r/'geometry-flags.u8',dtype='uint8',mode='r',shape=(n,n))
water=np.memmap(r/'water-centers.u8',dtype='uint8',mode='r',shape=(n,n))
river=(flags&2)!=0
wet=river&(water!=0)
# 4-connected components of sampled pixels using run-length union-find; not a claim about exact mesh topology.
def components(mask,site):
 parents=[];sizes=[];previous=[];site_id=None
 def root(i):
  while parents[i]!=i:
   parents[i]=parents[parents[i]];i=parents[i]
  return i
 def merge(i,j):
  i,j=root(i),root(j)
  if i!=j:
   if sizes[i]<sizes[j]:i,j=j,i
   parents[j]=i;sizes[i]+=sizes[j]
 for y,row in enumerate(mask):
  v=np.flatnonzero(np.diff(np.r_[False,row,False]))
  runs=[];j=0
  for x0,x1 in zip(v[::2],v[1::2]):
   i=len(parents);parents.append(i);sizes.append(int(x1-x0));runs.append((x0,x1,i))
   while j<len(previous) and previous[j][1]<=x0:j+=1
   k=j
   while k<len(previous) and previous[k][0]<x1:
    merge(i,previous[k][2]);k+=1
   if y==site[0] and x0<=site[1]<x1:site_id=i
  previous=runs
 counts=sorted((sizes[i] for i in range(len(parents)) if parents[i]==i),reverse=True)
 return dict(total=sum(counts),components=len(counts),largest=counts[0] if counts else 0,site_component=sizes[root(site_id)] if site_id is not None else 0,top10=counts[:10])
site=(8191-int(41636.4//10),int(40312.4//10))
m=components(river,site);w=components(wet,site)
report=dict(status='DIAGNOSTIC_NOT_ACCEPTED',mapped=m,wet=w,coverage_pct=100*w['total']/m['total'],site_component_ratio_pct=100*w['site_component']/m['site_component'] if m['site_component'] else None,notes='4-connected 10m center sample; union of tagged river polygons; invalid lake polygons excluded by earlier audit; not exact triangle topology or runtime')
(r/'river-continuity.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
