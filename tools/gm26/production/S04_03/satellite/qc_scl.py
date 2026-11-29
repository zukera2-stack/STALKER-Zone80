import pathlib,struct,hashlib,zlib,math,json,sys,numpy as np
p=pathlib.Path(sys.argv[1]);b=p.read_bytes()
assert hashlib.sha256(b).hexdigest()=="ad674e5a99fc5a9c8e4005b7162b07653705fbf958aaf4e28a9251f34813e5bc"
bo="<" if b[:2]==b"II" else ">"
def u(f,o):return struct.unpack_from(bo+f,b,o)
m,o=u("HI",2);assert m==42
n,=u("H",o);t={}
for i in range(n):
 at=o+2+i*12;k,ty,c,v=u("HHII",at);fmt={3:"H",4:"I",12:"d"}.get(ty)
 if fmt:
  f=str(c)+fmt;t[k]=u(f,at+8 if struct.calcsize(bo+f)<=4 else v)
assert t[256]==t[257]==(5490,) and t[258]==(8,) and t[259]==(8,) and t[317]==(2,) and t[322]==t[323]==(512,)
assert t[33550][:2]==(20.,20.) and t[33922][:5]==(0.,0.,0.,699960.,5800020.)
keys=t[34735];g={k:v for k,l,c,v in zip(keys[4::4],keys[5::4],keys[6::4],keys[7::4]) if l==0 and c==1};assert g[3072]==32635 and g[1025]==1
W,S=702737.1794401305,5698543.728932744
# Entire core and 20m margin, include every intersecting native classification cell.
x0=math.floor((W-20-699960)/20);x1=math.ceil((W+10240+20-699960)/20)
y0=math.floor((5800020-(S+10240+20))/20);y1=math.ceil((5800020-(S-20))/20)
assert 0<=x0<x1<=5490 and 0<=y0<y1<=5490
a=np.empty((y1-y0,x1-x0),dtype=np.uint8)
for ty in range(y0//512,(y1-1)//512+1):
 for tx in range(x0//512,(x1-1)//512+1):
  idx=ty*11+tx; off=t[324][idx]; sz=t[325][idx]
  r=zlib.decompress(b[off:off+sz]);assert len(r)==512*512
  q=np.cumsum(np.frombuffer(r,dtype=np.uint8).reshape(512,512),axis=1,dtype=np.uint8)
  lx=max(x0,tx*512);rx=min(x1,(tx+1)*512);ly=max(y0,ty*512);ry=min(y1,(ty+1)*512)
  a[ly-y0:ry-y0,lx-x0:rx-x0]=q[ly-ty*512:ry-ty*512,lx-tx*512:rx-tx*512]
counts={str(int(k)):int(v) for k,v in zip(*np.unique(a,return_counts=True))}
bad=int(np.count_nonzero(~np.isin(a,[4,5,6])))
print(json.dumps({"status":"PASS_CLEAR" if bad==0 else "REVIEW_REQUIRED","classes":counts,"pixels":int(a.size),"non_clear":bad,"native_window":[x0,y0,x1,y1],"coverage":"core plus 20m halo","source_sha256":hashlib.sha256(b).hexdigest()}))
