from pathlib import Path
import sys,json,hashlib,time
a=Path(r'D:\Zone80\Production\WorldGIS_20261130')
sys.path.insert(0,str(a/'ImageryCompare2021Q23_01'/'python'))
import numpy as np
p=a/'WorldAssembly01';r=p/'Zone80NativeWater03';n=4096;m=8192
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
q=r/'NativeNavigable13Review01'/'candidate-height.f32';o=p/'GRMWorldNatural01'/'height.f32';fpath=r/'NativeMaskShore11Review01'/'geometry-flags.u8'
assert sha(q)=='48e92b3dd9c1503743883208e1429b15f03a9e004efb7fcc9cffdc140fb08f0e'
assert sha(o)=='aea10b00c373e6bea33609669591e86f13506bec6c97a15cee55362f581d4300'
assert sha(fpath)=='b30d23cec539c81181467e6a5cf9a9f917d60fccac41f99d61141b00497fc140'
z=np.memmap(q,dtype='<f4',mode='r',shape=(n,n));raw=np.memmap(o,dtype='<f4',mode='r',shape=(n,n))
f=np.memmap(fpath,dtype='uint8',mode='r',shape=(m,m))[::-1]
# Assign a hydrology type to every height cell; include a 100m neighbourhood.
def near(bit):
 b=np.zeros((n,n),bool)
 for j in range(2):
  for i in range(2): b|=(f[j::2,i::2]&bit)!=0
 for _ in range(5):
  c=b.copy()
  c[1:,:]|=b[:-1,:];c[:-1,:]|=b[1:,:];c[:,1:]|=b[:,:-1];c[:,:-1]|=b[:,1:];b=c
 return b
wetland=near(4);openwater=near(3)
# Cell severity: worst adjacent edge, rise in absolute slope vs original on same edge.
severity=np.zeros((n,n),np.float32);raws=np.zeros_like(severity);diff=np.zeros_like(severity)
for axis in (0,1):
 d=np.abs(np.diff(z,axis=axis));orig=np.abs(np.diff(raw,axis=axis));art=d-orig
 # Only count an induced steep bank, i.e. >=5m excess drop across 20m edge.
 for dest in ([np.s_[:-1,:],np.s_[1:,:]] if axis==0 else [np.s_[:,:-1],np.s_[:,1:]]):
  use=(art>=5)&(d>severity[dest])
  severity[dest][use]=d[use];raws[dest][use]=orig[use];diff[dest][use]=art[use]
# 8-connected clusters of threshold cells via row spans, no scipy.
def clusters(mask):
 parent=[];sizes=[];boxes=[];peaks=[];prev=[]
 def root(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 def merge(i,j):
  i,j=root(i),root(j)
  if i==j:return
  if sizes[i]<sizes[j]:i,j=j,i
  parent[j]=i;sizes[i]+=sizes[j]
  a,b=boxes[i],boxes[j];boxes[i]=[min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])]
  if peaks[j][0]>peaks[i][0]:peaks[i]=peaks[j]
 for y,row in enumerate(mask):
  v=np.flatnonzero(np.diff(np.r_[False,row,False]));runs=[];j=0
  for x0,x1 in zip(v[::2],v[1::2]):
   i=len(parent);parent.append(i);sizes.append(int(x1-x0));boxes.append([int(x0),y,int(x1-1),y]);x=int(x0+np.argmax(severity[y,x0:x1]));peaks.append((float(severity[y,x]),x,y,float(raws[y,x]),float(diff[y,x])));runs.append((x0,x1,i))
   while j<len(prev) and prev[j][1]<x0:j+=1
   k=j
   while k<len(prev) and prev[k][0]<=x1:merge(i,prev[k][2]);k+=1
  prev=runs
 out=[]
 for i in range(len(parent)):
  if parent[i]!=i:continue
  d,x,y,orig,excess=peaks[i]
  out.append(dict(nodes=sizes[i],bbox_m=[v*20 for v in boxes[i]],peak_xy=[x*20,y*20],drop_m=round(d,3),original_drop_m=round(orig,3),excess_m=round(excess,3),slope_pct=round(d*5,2),near_wetland=bool(wetland[y,x]),near_open_water=bool(openwater[y,x])))
 return sorted(out,key=lambda a:-a['drop_m'])
report={}
for key,mask in [('wetland_only',wetland&~openwater),('open_water_or_overlap',openwater),('outside_100m_proxy',~(wetland|openwater))]:
 report[key]={}
 for threshold in (10,20,30,35):
  c=clusters(mask&(severity>=threshold))
  report[key][str(threshold)]=dict(count=len(c),nodes=sum(x['nodes'] for x in c),top=c[:15])
  print(key,threshold,'clusters',len(c),'nodes',sum(x['nodes'] for x in c),'top',json.dumps(c[:4]),flush=True)
out=r/'NativeNavigable13Review01'/'steep-bank-audit.json'
out.write_text(json.dumps(dict(method='8-connected clusters of vertices touching edges with >=5m increase in absolute drop vs original GM, thresholds in m per 20m; hydrology neighbourhood is 5 cardinal dilations of 20m cells (100m Manhattan proxy); clusters not individual waterbodies',groups=report),indent=2))
print('AUDIT_SAVED',str(out),flush=True)
