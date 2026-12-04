import struct,pathlib,sys,json,collections,math
r=pathlib.Path(sys.argv[1])
def parse(p):
 b=p.read_bytes();o=0
 def read(f):
  nonlocal o
  v=struct.unpack_from('<'+f,b,o);o+=struct.calcsize('<'+f);return v
 def raw(n):
  nonlocal o
  v=b[o:o+n];o+=n;return v
 def c():
  nonlocal o
  e=b.index(0,o);s=b[o:e].decode('ascii');o=e+1;return s
 assert raw(4)==b'MLOD';_,nl=read('II');assert nl==1
 assert raw(4)==b'P3DM';_,_,np,nn,nf,_=read('IIIIII')
 v=[read('fffI')[:3] for _ in range(np)];n=[read('fff') for _ in range(nn)]
 fs=[]
 for i in range(nf):
  k,=read('I');a=[read('IIff') for j in range(4)][:k];fl,=read('I');tx=c();mt=c()
  fs.append(([(v[idx],u,w) for idx,_,u,w in a],fl,tx,mt))
 assert raw(4)==b'TAGG'
 while True:
  _,=read('B');name=c();l,=read('I');raw(l)
  if name=='#EndOfFile#':break
 res,=read('f');assert o==len(b) and res==1.0
 return fs
def canonical(f):
 vs,fl,t,m=f
 return (tuple(sorted(tuple(round(x,5) for x in (*p,u,v)) for p,u,v in vs)),fl,t,m)
count=0; faces=0
for row in json.loads((r/'layout.json').read_text()):
 name,x,y,nf,nv=row
 a=parse(r/'raw'/f'{name}.p3d')
 b=parse(r/'source'/'z80_dw_shore'/'models'/f'{name}.p3d')
 assert len(a)==len(b)==nf
 assert collections.Counter(map(canonical,a))==collections.Counter(map(canonical,b)),name
 count+=1;faces+=nf
print('NATIVE_READBACK_PASS',count,faces)

