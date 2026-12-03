from pathlib import Path
import numpy as np,json
p=Path(__file__).parent;a=p.parent
idx=json.loads((a/'Zone80FreshwaterAudioReview02'/'data'/'sound'/'frog-zones.txt').read_text())
pts=np.array([v for _,vs in idx for v in vs],dtype=np.int64)
z=np.memmap(a/'Zone80NativeWater03'/'NativeRiverBanks15Review01'/'candidate-height.f32',dtype='<f4',mode='r',shape=(4096,4096))
for x,y in [(40960,40960),(41000,41000),(40000,40000),(42000,42000),(39000,39000),(43000,43000)]:
 d=float(np.sqrt(((pts[:,0]-x)**2+(pts[:,1]-y)**2).min()))
 h=float(z[y//20,x//20])
 if d>300 and h>1:
  print(json.dumps(dict(dry=[x,y],nearest_anchor_m=d,height=h)),flush=True)
  (p/'dry-audio-site.json').write_text(json.dumps(dict(dry=[x,y],nearest_anchor_m=d,height=h)));break
else:raise RuntimeError('No dry control')
