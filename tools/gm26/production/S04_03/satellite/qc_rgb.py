import pathlib,struct,hashlib,sys,json,numpy as np
d=pathlib.Path(sys.argv[1]);W,S=702737.1794401305,5698543.728932744
def load(name,n,w,s,expected):
 b=(d/name).read_bytes();assert hashlib.sha256(b).hexdigest()==expected
 bo="<" if b[:2]==b"II" else ">"
 def u(f,o):return struct.unpack_from(bo+f,b,o)
 m,o=u("HI",2);assert m==42
 k,=u("H",o);t={}
 for i in range(k):
  at=o+2+i*12;k,ty,c,v=u("HHII",at);fmt={3:"H",4:"I",12:"d"}.get(ty)
  if fmt:
   f=str(c)+fmt;t[k]=u(f,at+8 if struct.calcsize(bo+f)<=4 else v)
 assert t[256]==t[257]==(n,) and t[258]==(8,8,8,8) and t[259]==(1,) and t[277]==(4,) and t.get(284,(1,))==(1,)
 keys=t[34735];g={k:v for k,l,c,v in zip(keys[4::4],keys[5::4],keys[6::4],keys[7::4]) if l==0 and c==1}
 assert g[3072]==32635 and g[1025]==1
 assert t[33550][:2]==(10.,10.)
 tie=t[33922];assert abs(tie[3]-tie[0]*10-w)<.001 and abs(tie[4]+tie[1]*10-(s+n*10))<.001
 raw=b"".join(b[o:o+k] for o,k in zip(t[273],t[279]));assert len(raw)==n*n*4
 a=np.frombuffer(raw,dtype=np.uint8).reshape(n,n,4)
 assert (a[:,:,3]==255).all()
 return a
a=load('satellite_10m.tif',1024,W,S,'6c1886f9b357831b37414e28c22c9e3031a41ceae10cf3a355284b4e8512aad5')
h=load('satellite_10m_halo.tif',1028,W-20,S-20,'cc197e6adf5d659335e7cf365c9849fbcf617b39bbab440e3663af1d58948a64')
delta=np.abs(a.astype(np.int16)-h[2:-2,2:-2].astype(np.int16))
assert delta.max()==0
# Render a lossless preview using standard PNG chunks, without modifying raster.
import zlib
def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
p=a[::2,::2,:3];raw=b''.join(b'\x00'+row.tobytes() for row in p)
png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',512,512,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')
with (d/'satellite-preview.png').open('xb') as f:f.write(png)
print(json.dumps({'status':'PASS_geometry_alpha_halo','pixels':int(a.shape[0]*a.shape[1]),'halo_pixels':int(h.shape[0]*h.shape[1]),'opaque':int(np.count_nonzero(a[:,:,3]==255)),'black':int(np.count_nonzero(np.all(a[:,:,:3]==0,axis=2))),'rgb_min':a[:,:,:3].min(axis=(0,1)).tolist(),'rgb_max':a[:,:,:3].max(axis=(0,1)).tolist(),'halo_max_delta':int(delta.max()),'source_sha256':hashlib.sha256((d/'TCI.tif').read_bytes()).hexdigest()}))
