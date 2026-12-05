from pathlib import Path
import numpy as np,json
p=Path(__file__).parent;a=p.parent
idx=json.loads((a/'Zone80FreshwaterAudioReview02'/'data'/'sound'/'frog-zones.txt').read_text())
pts=np.array([v for _,vs in idx for v in vs],dtype=np.int64)
z=np.memmap(a/'Zone80NativeWater03'/'NativeRiverBanks15Review01'/'candidate-height.f32',dtype='<f4',mode='r',shape=(4096,4096))
def near(target,k):
 cand=pts[pts[:,2]==k];i=np.argsort(np.sum((cand[:,:2]-target)**2,axis=1))[:300]
 for sx,sy,_ in cand[i]:
  for radius in (25,35,45,55,65,75):
   for t in np.arange(0,2*np.pi,np.pi/8):
    x=round((sx+radius*np.cos(t))/20)*20;y=round((sy+radius*np.sin(t))/20)*20
    if not (20<=x<81900 and 20<=y<81900):continue
    h=float(z[y//20,x//20]);hh=float(z[sy//20,sx//20])
    if not .3<=h<=30:continue
    dd=(pts[:,0]-x)**2+(pts[:,1]-y)**2
    if k==1 and np.any((pts[:,2]==2)&(dd<=100**2)):continue
    return [[int(x),int(y)],[int(sx),int(sy)],h,hh]
 raise RuntimeError('No suitable dry spot')
sites={'river':near([40320,41520],1),'marsh':near([36240,4440],2)}
print(json.dumps(sites),flush=True)
(p/'inspection-audio-sites.json').write_text(json.dumps(sites,indent=2))
