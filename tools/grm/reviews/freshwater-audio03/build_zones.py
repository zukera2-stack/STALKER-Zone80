from pathlib import Path
import sys,json,hashlib,time
import numpy as np
STEP=8;TILE=320
def digest(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def make_index(flags,water):
 assert flags.shape==water.shape and flags.ndim==2 and all(v%STEP==0 for v in flags.shape)
 H,W=flags.shape;result={};counts={1:0,2:0};wet_anchors=0
 # Iterate only blocks with admitted water/land wetland flags.
 f=flags[::-1];w=water[::-1]
 active=np.any((f&7).reshape(H//8,8,W//8,8),axis=(1,3))
 for by,bx in zip(*np.nonzero(active)):
  y0=int(by)*8;x0=int(bx)*8;b=f[y0:y0+8,x0:x0+8];bw=w[y0:y0+8,x0:x0+8]!=0
  for k,mask in ((2,((b&4)!=0)|(((b&1)!=0)&bw)),(1,((b&2)!=0)&((b&5)==0)&bw)):
   if not mask.any():continue
   pool=mask&bw
   if not pool.any():pool=mask
   ys,xs=np.nonzero(pool);j=int(np.argmin((ys-3.5)**2+(xs-3.5)**2))
   x=(x0+int(xs[j]))*10+5;y=(y0+int(ys[j]))*10+5
   key=(y//TILE)*(W*10//TILE)+x//TILE
   result.setdefault(key,[]).append([x,y,k]);counts[k]+=1
   if k==2 and bool(bw[ys[j],xs[j]]):wet_anchors+=1
 return sorted(result.items()),counts,wet_anchors
if __name__=='__main__':
 flags,water,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True)
 assert digest(flags)=='b30d23cec539c81181467e6a5cf9a9f917d60fccac41f99d61141b00497fc140'
 assert digest(water)=='1b395ec488e8840f1ddbf9effbea922a3877822acb7d96463fae60c4857d2e19'
 f=np.memmap(flags,dtype='u1',mode='r',shape=(8192,8192));w=np.memmap(water,dtype='u1',mode='r',shape=f.shape)
 t=time.monotonic();rows,counts,wet=make_index(f,w)
 for key,points in rows:
  assert len(points)<=32
  for x,y,k in points:
   assert key==y//320*256+x//320
   v=f[8191-y//10,x//10];assert ((v&4) or ((v&1) and w[8191-y//10,x//10])) if k==2 else ((v&2) and not(v&5) and w[8191-y//10,x//10])
 q=out/'frog-zones.txt';q.write_text(json.dumps(rows,separators=(',',':')),encoding='ascii')
 report=dict(status='ZONE_INDEX_SOURCE_VALIDATED',counts=counts,wet_closed_water_anchors=wet,tile_count=len(rows),max_points_per_tile=max(map(lambda row:len(row[1]),rows),default=0),index_sha256=digest(q),bytes=q.stat().st_size,river_radius=80,closed_water_radius=100,source_flags_sha256=digest(flags),source_water_sha256=digest(water),seconds=time.monotonic()-t)
 (out/'zone-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
