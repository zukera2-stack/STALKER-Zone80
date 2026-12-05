import struct, pathlib, sys, json, collections, hashlib, math
old,new=map(pathlib.Path,sys.argv[1:3])
def read_model(path):
 b=path.read_bytes(); o=0
 def raw(n):
  nonlocal o
  v=b[o:o+n];o+=n;return v
 def p(f):return struct.unpack('<'+f,raw(struct.calcsize('<'+f)))
 def c():
  nonlocal o
  e=b.index(0,o);s=b[o:e].decode('ascii');o=e+1;return s
 assert raw(4)==b'MLOD';assert p('II')==(257,1)
 assert raw(4)==b'P3DM';a,z,nv,nn,nf,fl=p('IIIIII')
 assert (a,z,nn,fl)==(28,256,1,0)
 verts=[p('fffI') for _ in range(nv)]
 assert p('fff')==(0.,1.,0.)
 faces=[]
 for _ in range(nf):
  k,=p('I');a=[p('IIff') for j in range(4)][:k];flag,=p('I');tex=c();mat=c()
  assert k in (3,4) and all(j==0 for _,j,_,_ in a)
  faces.append(([(verts[i][0],verts[i][2],u,v) for i,_,u,v in a],flag,tex,mat))
 return faces
def canon(face):
 vs,*m=face
 return (tuple(tuple(round(x,6) for x in v) for v in vs),*m)
def rectangle(face):
 vs,*_=face
 if len(vs)!=4:return None
 coords=[(round((x+4)*8),round((y+4)*8)) for x,y,u,v in vs]
 if any(abs(x-(i/8-4))>1e-6 or abs(y-(j/8-4))>1e-6 for (x,y,_,_),(i,j) in zip(vs,coords)):return None
 l=min(i for i,j in coords);r=max(i for i,j in coords);b=min(j for i,j in coords);t=max(j for i,j in coords)
 if coords!=[(l,b),(r,b),(r,t),(l,t)] or r<=l or t<=b:return None
 return l,b,r,t
def corner(i,j):
 x=i/8-4;y=j/8-4
 return x,y,i/16,(64-j)/16
def audit(faces):
 cells=set();partial=collections.Counter();area=0
 for f in faces:
  vs,flag,tex,mat=f
  assert all(abs(u-(x+4)/2)<3e-6 and abs(v-(4-y)/2)<3e-6 for x,y,u,v in vs)
  area+=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(vs,vs[1:]+vs[:1]))/2
  rect=rectangle(f)
  if rect:
   l,b,r,t=rect
   for j in range(b,t):
    for i in range(l,r):
     assert (i,j) not in cells
     cells.add((i,j))
  else:partial[canon(f)]+=1
 return cells,partial,area
def write_model(path,faces):
 b=bytearray();verts=[];idx={}
 def p(f,*v):b.extend(struct.pack('<'+f,*v))
 def c(s):b.extend(s.encode('ascii')+b'\0')
 for vs,*_ in faces:
  for x,y,u,v in vs:
   if (x,y) not in idx:idx[x,y]=len(verts);verts.append((x,0,y))
 b.extend(b'MLOD');p('II',257,1);b.extend(b'P3DM');p('IIIIII',28,256,len(verts),1,len(faces),0)
 for v in verts:p('fffI',*v,0)
 p('fff',0,1,0)
 for vs,flag,tex,mat in faces:
  p('I',len(vs))
  for x,y,u,v in vs:p('IIff',idx[x,y],0,u,v)
  for _ in range(4-len(vs)):p('IIff',0,0,0,0)
  p('I',flag);c(tex);c(mat)
 b.extend(b'TAGG');p('B',1);c('#UVSet#');p('II',4+8*sum(len(f[0]) for f in faces),0)
 for vs,*_ in faces:
  for x,y,u,v in vs:p('ff',u,v)
 for k,v in [('lodnoshadow','1'),('canocclude','0'),('autocenter','0')]:
  p('B',1);c('#Property#');p('I',128);b.extend(k.encode().ljust(64,b'\0'));b.extend(v.encode().ljust(64,b'\0'))
 p('B',1);c('#EndOfFile#');p('If',0,1.)
 path.write_bytes(b);return len(verts)
rows=[];results=[]
for name,x,y,nf,nv in json.loads((old/'layout.json').read_text()):
 src=old/'raw'/f'{name}.p3d';faces=read_model(src);assert len(faces)==nf
 cells,partial,area=audit(faces)
 assert len({tuple(f[1:]) for f in faces})==1
 material=faces[0][1:]
 remain=set(cells);merged=[]
 while remain:
  i,j=min(remain,key=lambda p:(p[1],p[0]));r=i+1;t=j+1
  while (r,j) in remain:r+=1
  while all((k,t) in remain for k in range(i,r)):t+=1
  for yy in range(j,t):
   for xx in range(i,r):remain.remove((xx,yy))
  merged.append(([corner(i,j),corner(r,j),corner(r,t),corner(i,t)],*material))
 boundary=[f for f in faces if rectangle(f) is None]
 target=new/'raw'/src.name;newfaces=merged+boundary
 nverts=write_model(target,newfaces)
 a,b,c=audit(read_model(target))
 assert a==cells and b==partial and abs(c-area)<1e-8,name
 rows.append([name,x,y,len(newfaces),nverts])
 results.append(dict(name=name,old_faces=nf,new_faces=len(newfaces),old_triangles=sum(len(f[0])-2 for f in faces),new_triangles=sum(len(f[0])-2 for f in newfaces),full_cells=len(cells),boundary_faces=len(boundary),area_m2=area,old_bytes=src.stat().st_size,new_bytes=target.stat().st_size))
(new/'layout.json').write_text(json.dumps(rows,indent=2))
(new/'samples.json').write_bytes((old/'samples.json').read_bytes())
summary={k:sum(r[k] for r in results) for k in ('old_faces','new_faces','old_triangles','new_triangles','full_cells','boundary_faces','area_m2','old_bytes','new_bytes')}
summary.update(chunks=len(rows),face_reduction_pct=round(100*(1-summary['new_faces']/summary['old_faces']),2),exact_full_cells=True,exact_boundary_faces=True,uv_verified=True)
(new/'optimization_report.json').write_text(json.dumps(dict(summary=summary,chunks=results),indent=2))
print(json.dumps(summary,indent=2))
