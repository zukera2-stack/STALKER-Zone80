from pathlib import Path
import sys,json,hashlib,time
r=Path(__file__).parent;a=r.parent.parent
sys.path.insert(0,str(a.parent/'ImageryCompare2021Q23_01'/'python'))
import numpy as np
from PIL import Image,ImageDraw
old=a/'Zone80NativeWater03'/'NativeFixedOcean10Review01'
n=4096;m=8192
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
prior=json.loads((old/'result.json').read_text())
report=json.loads((r/'result.json').read_text())
assert sha(r/'candidate-height.f32')==report['candidate_sha256']
assert sha(old/'candidate-height.f32')==prior['candidate_sha256']=='6c02a49e43a5f28f59fca1910e9a278e7df2028dfbf866f4261248ba01bf094e'
assert sha(old/'geometry-flags.u8')==sha(r/'geometry-flags.u8')
assert report['audit']['MaskOutside5m']==report['audit']['MaskOutside10m']==0
b=np.memmap(old/'candidate-height.f32',dtype='<f4',mode='r',shape=(n,n));z=np.memmap(r/'candidate-height.f32',dtype='<f4',mode='r',shape=(n,n))
f=np.memmap(r/'geometry-flags.u8',dtype='uint8',mode='r',shape=(m,m))[::-1]
rows=[]
def sample(g):
 w=np.zeros((m,m),bool);possible=np.zeros_like(w)
 for y in range(0,n-1,256):
  for x in range(0,n-1,256):
   ye,xe=min(y+256,n-1),min(x+256,n-1);v=[g[y:ye,x:xe],g[y:ye,x+1:xe+1],g[y+1:ye+1,x:xe],g[y+1:ye+1,x+1:xe+1]]
   for i in range(4):
    a,b,c,d=v[i],v[i^1],v[i^2],v[i^3]
    h1=.75*a+.25*d;h2=.5*a+.25*(b+c);h3=.5625*a+.1875*(b+c)+.0625*d
    dy,dx=divmod(i,2);w[2*y+dy:2*ye:2,2*x+dx:2*xe:2]=(h1<0)&(h2<0)&(h3<0);possible[2*y+dy:2*ye:2,2*x+dx:2*xe:2]=(h1<0)|(h2<0)|(h3<0)
 return w,possible
for name,g in [('patch10',b),('patch11',z)]:
 w,p=sample(g)
 row=dict(name=name,outside_possible_centers=int((p&(f==0)).sum()),groups={})
 for key,bit in [('lake',1),('river',2),('wetland',4),('permanent',3)]:
  target=(f&bit)!=0
  total=int(target.sum());wet=int((w&target).sum());row['groups'][key]=dict(total=total,wet=wet,coverage_pct=100*wet/max(total,1))
 rows.append(row);print(json.dumps(row),flush=True)
 if name=='patch11':assert row['outside_possible_centers']==0
def sizebins(q):
 out={}
 for group,limits in [('lake',[0,10,100,1000,10**20]),('wetland',[0,100,1000,10**20])]:
  data=[x for x in q['rows'] if x['kind']==group]
  bins=[]
  for lo,hi in zip(limits,limits[1:]):
   p=[x for x in data if lo<=x['total']<hi]
   bins.append(dict(min_pixels=lo,max_pixels=hi,polygons=len(p),represented=sum(x['total']>0 for x in p),wet_polygons=sum(x['wet']>0 for x in p),mapped_pixels=sum(x['total'] for x in p),wet_pixels=sum(x['wet'] for x in p),shallow_pixels=sum(x['shallow'] for x in p)))
  out[group]=bins
 return out
q0=json.loads((old/'area-qc.json').read_text());q1=json.loads((r/'area-qc.json').read_text())
delta=z-b
assert np.isfinite(delta).all()
info=dict(status='INDEPENDENT_MASK_SHORE_QC',same_geometry=True,conservative10m=rows,prior_native_center_bins=sizebins(q0),new_native_center_bins=sizebins(q1),delta=dict(changed=int((delta!=0).sum()),lowered=int((delta<0).sum()),raised=int((delta>0).sum()),min=float(delta.min()),max=float(delta.max()),edges_over_10pp=int((np.abs(np.diff(delta,axis=0))>2).sum()+(np.abs(np.diff(delta,axis=1))>2).sum())),notes='10m sample-center proxy both terrain diagonals plus bilinear, no exact boundary guarantee. Native per-polygon center counts can overlap.')
(r/'independent-qc.json').write_text(json.dumps(info,indent=2));print(json.dumps(info),flush=True)
# Cropped review overlay against the unchanged satellite.
sat=np.memmap(a/'Zone80SatelliteQ3Review01'/'sat.rgba',dtype='uint8',mode='r',shape=(m,m,4))
xs=slice(3750,4550);ys=slice(8192-4450,8192-3950)
rgb=np.array(sat[ys,xs,:3]);mapped=(f[::-1][ys,xs]&2)!=0
out=Image.new('RGB',(800,530*3),(20,20,20));draw=ImageDraw.Draw(out)
for i,(label,src) in enumerate([('Accepted Q3',None),('Patch10 native water',old/'water-centers.u8'),('Patch11 mask-fitted water',r/'water-centers.u8')]):
 c=rgb.copy()
 if src:
  water=np.memmap(src,dtype='uint8',mode='r',shape=(m,m))[ys,xs]!=0
  for sel,col in [(mapped&water,[20,130,255]),(mapped&~water,[250,150,40])]:
   c[sel]=np.round(c[sel]*.35+np.array(col)*.65).astype('uint8')
 draw.text((10,i*530+7),label+' | blue: sampled water; orange: dry mapped river',fill='white')
 out.paste(Image.fromarray(c),(0,i*530+30))
out.save(r/'comparison.jpg',quality=92)
