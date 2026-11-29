import pathlib,struct,hashlib,sys,numpy as np,json
d=pathlib.Path(sys.argv[1]);o=pathlib.Path(sys.argv[2])
b=(d/'satellite_10m_halo.tif').read_bytes();assert hashlib.sha256(b).hexdigest()=='cc197e6adf5d659335e7cf365c9849fbcf617b39bbab440e3663af1d58948a64'
bo='<' if b[:2]==b'II' else '>'
def u(f,o):return struct.unpack_from(bo+f,b,o)
m,o1=u('HI',2);assert m==42
n,=u('H',o1);t={}
for i in range(n):
 at=o1+2+i*12;k,ty,c,v=u('HHII',at);fmt={3:'H',4:'I',12:'d'}.get(ty)
 if fmt:
  f=str(c)+fmt;t[k]=u(f,at+8 if struct.calcsize(bo+f)<=4 else v)
assert t[256]==t[257]==(1028,) and t[258]==(8,8,8,8) and t[259]==(1,) and t[277]==(4,)
keys=t[34735];g={k:v for k,l,c,v in zip(keys[4::4],keys[5::4],keys[6::4],keys[7::4]) if l==0 and c==1}
assert g[3072]==32635 and g[1025]==1 and t[33550][:2]==(10.,10.)
assert abs(t[33922][3]-702717.1794401305)<.001 and abs(t[33922][4]-5708803.728932744)<.001
raw=b''.join(b[a:a+n] for a,n in zip(t[273],t[279]))
a=np.frombuffer(raw,dtype=np.uint8).reshape(1028,1028,4).astype(np.uint16)
expected=((a[2:1026,1:1025]+a[2:1026,2:1026]+a[3:1027,1:1025]+a[3:1027,2:1026]+2)//4).astype(np.uint8)
actual=np.fromfile(o/'satellite_grm.rgba',dtype=np.uint8).reshape(1024,1024,4)
assert np.array_equal(expected,actual) and (actual[:,:,3]==255).all()
print(json.dumps({'status':'PASS','rgba_bytes':actual.size,'nodes':1048576,'different_bytes':0,'sha256':hashlib.sha256(actual.tobytes()).hexdigest(),'png_sha256':hashlib.sha256((o/'satellite_grm.png').read_bytes()).hexdigest()}))
