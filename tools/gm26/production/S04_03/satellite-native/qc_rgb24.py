import struct,pathlib,numpy as np,sys,json
def read(p):
 b=pathlib.Path(p).read_bytes();bo="<" if b[:2]==b"II" else ">"
 def u(f,o):return struct.unpack_from(bo+f,b,o)
 m,o=u("HI",2);assert m==42
 n,=u("H",o);t={}
 for i in range(n):
  a=o+2+i*12;k,ty,c,v=u("HHII",a);fmt={3:"H",4:"I",12:"d"}.get(ty)
  if fmt:
   f=str(c)+fmt;t[k]=u(f,a+8 if struct.calcsize(bo+f)<=4 else v)
 assert t[256]==t[257]==(1024,) and t[259]==(1,) and t.get(284,(1,))==(1,)
 return t,np.frombuffer(b"".join(b[o:o+s] for o,s in zip(t[273],t[279])),dtype=np.uint8).reshape(1024,1024,t[277][0])
a,x=read(sys.argv[1]);b,y=read(sys.argv[2])
assert b[258]==(8,8,8) and y.shape==(1024,1024,3) and np.array_equal(x[:,:,:3],y) and a[33922]==b[33922] and a[33550]==b[33550] and a[34735]==b[34735]
print(json.dumps({"status":"PASS","rgb_bytes_equal":int(y.size),"pixel_scale":b[33550],"tiepoint":b[33922],"bands":b[277][0]}))
