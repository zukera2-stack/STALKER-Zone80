import sys,json
from pathlib import Path
r=Path(__file__).parent;a=r.parent.parent.parent
sys.path.insert(0,str(a/'ImageryCompare2021Q23_01'/'python'))
import numpy as np
n=8192
f=np.memmap(r/'geometry-flags.u8',dtype='uint8',mode='r',shape=(n,n))
w=np.memmap(r/'water-centers.u8',dtype='uint8',mode='r',shape=(n,n))
river=(f&2)!=0
wet=w!=0
def erode(b):
 out=np.zeros_like(b)
 out[1:-1,1:-1]=b[1:-1,1:-1]&b[:-2,1:-1]&b[2:,1:-1]&b[1:-1,:-2]&b[1:-1,2:]&b[:-2,:-2]&b[:-2,2:]&b[2:,:-2]&b[2:,2:]
 return out
rows=[]
for k in range(7):
 total=int(river.sum());nw=int((river&wet).sum())
 rows.append(dict(erosion_chebyshev_m=k*10,pixels=total,wet=nw,dry=total-nw,coverage_pct=100*nw/max(total,1)))
 if k<6:river=erode(river)
out=dict(status='diagnostic',definition='10m pixel-center square erosion; approximate interior, not geometric clearance certificate',rows=rows)
(r/'river-interior-qc.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out),flush=True)
