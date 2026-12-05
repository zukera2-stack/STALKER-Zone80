from pathlib import Path
import numpy as np,json
a=Path(__file__).parent.parent
b=a/'Zone80NativeWater03'
f=np.memmap(b/'NativeMaskShore11Review01'/'geometry-flags.u8',dtype='u1',mode='r',shape=(8192,8192))
w=np.memmap(b/'NativeRiverBanks15Review01'/'water-centers.u8',dtype='u1',mode='r',shape=f.shape)
z=np.memmap(b/'NativeRiverBanks15Review01'/'candidate-height.f32',dtype='<f4',mode='r',shape=(4096,4096))
rows=json.loads((a/'Zone80FreshwaterAudioReview03'/'data'/'sound'/'frog-zones.txt').read_text())
pts=np.array([v for _,vs in rows for v in vs],dtype=np.int64)
ff=f[8191-pts[:,1]//10,pts[:,0]//10]
wet=w[8191-pts[:,1]//10,pts[:,0]//10]!=0
def site(target,kind,mask):
 cand=pts[mask]
 for sx,sy,k in cand[np.argsort(((cand[:,:2]-target)**2).sum(axis=1))[:800]]:
  for rad in (25,35,45,55,65):
   for t in np.arange(0,2*np.pi,np.pi/8):
    x=round((sx+rad*np.cos(t))/20)*20;y=round((sy+rad*np.sin(t))/20)*20
    if not(20<=x<81900 and 20<=y<81900):continue
    h=float(z[y//20,x//20])
    if not .5<=h<=20:continue
    ds=((pts[:,:2]-[x,y])**2).sum(axis=1)
    if kind==1 and np.any((pts[:,2]==2)&(ds<=105**2)):continue
    if kind==2:
     cand2=np.where((pts[:,2]==2)&(ds<=100**2))[0]
     if len(cand2)==0:continue
     j=cand2[np.argmin(ds[cand2])]
     if not mask[j]:continue
    return [[int(x),int(y)],[int(sx),int(sy)],h]
 raise RuntimeError('No valid site')
lake=(pts[:,2]==2)&((ff&1)!=0)&((ff&4)==0)&wet
river=(pts[:,2]==1)&((ff&2)!=0)&wet
out={'river':site([40340,41540],1,river),'lake':site([1340,32780],2,lake)}
print(json.dumps(out),flush=True)
(Path(__file__).parent/'audio03-sites.json').write_text(json.dumps(out,indent=2))
