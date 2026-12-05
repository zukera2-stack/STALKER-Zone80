from pathlib import Path
import numpy as np,struct,json,hashlib
from PIL import Image
p=Path(__file__).parent;a=p/'asset'/'zone80_duckweed'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
report=[]
for name,size in [('small',2),('medium',4),('sparse',8)]:
 src=np.array(Image.open(a/'data'/(name+'_ca.png')).convert('RGBA'));im=Image.open(p/'readback'/(name+'_ca.png'));assert im.mode=='RGBA',im.mode;decoded=np.array(im)
 assert src.shape==decoded.shape==(1024,1024,4)
 s=src[:,:,3]>=64;d=decoded[:,:,3]>=64
 iou=float((s&d).sum()/(s|d).sum());assert iou>.97 and not d[:12].any() and not d[-12:].any() and not d[:,:12].any() and not d[:,-12:].any(),iou
 paa=a/'data'/(name+'_ca.paa')
 assert paa.read_bytes()[:2] in (b'\x01\xff',b'\x02\xff',b'\x03\xff',b'\x04\xff',b'\x05\xff')
 f=a/'models'/(name+'.p3d');b=f.read_bytes()
 assert struct.unpack_from('<4sII4s6I',b)==(b'MLOD',257,1,b'P3DM',28,256,4,4,1,0)
 v=np.array([struct.unpack_from('<3fI',b,40+16*i)[:3] for i in range(4)])
 assert v[:,1].tolist()==[0.]*4 and np.ptp(v,axis=0).tolist()==[size,0,size]
 normals=np.array(struct.unpack_from('<12f',b,104)).reshape(4,3)
 assert np.all(normals==[0,1,0])
 assert struct.unpack_from('<I',b,152)==(4,)
 i=156
 for j in range(4):
  pi,ni,u,v=struct.unpack_from('<IIff',b,i);assert pi==ni==j and u in (0,1) and v in (0,1);i+=16
 i+=4
 end=b.index(b'\0',i);assert b[i:end].decode()==fr'z\zone80_duckweed\data\{name}_ca.paa';i=end+1
 end=b.index(b'\0',i);assert b[i:end].decode()==r'z\zone80_duckweed\data\duckweed.rvmat';i=end+1
 assert b[i:i+4]==b'TAGG';i+=4
 props={}
 while True:
  assert b[i]==1;i+=1
  end=b.index(b'\0',i);t=b[i:end].decode();i=end+1;length,=struct.unpack_from('<I',b,i);i+=4;value=b[i:i+length];i+=length
  if t=='#EndOfFile#':assert length==0;break
  if t=='#Property#':props[value[:64].split(b'\0')[0].decode()]=value[64:].split(b'\0')[0].decode()
 assert props=={'lodnoshadow':'1','autocenter':'0','canocclude':'0'}
 assert struct.unpack_from('<f',b,i)==(1.,) and i+4==len(b)
 report.append(dict(name=name,dimensions_m=[size,size],alpha_iou=iou,alpha_coverage=float(d.mean()),paa_sha256=sha(paa),paa_bytes=paa.stat().st_size,model_sha256=sha(f),visual_faces=1,collision_lods=0))
(p/'native-source-qc.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report),flush=True)
