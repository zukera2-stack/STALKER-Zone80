from pathlib import Path
import math,sys,hashlib,json
c=Path(sys.argv[2]) # verified ZPB constructor tools directory
sys.path[:0]=[str(c/'constructor/master'),str(c/'qa/lod_audit')]
from mlod_codec import encode,pack
from lod_mesh import parse,cross,sub,norm,lodname
root=Path(sys.argv[1]);src=root/'source/z80_mud_lite02w'
mud=br'a3\map_data\gdt_mud_co.paa';water=br'z80_mud_lite02w\data\water_co.paa'
D=.15; N=40; L=8.; W=.32
def noise(y,p):
    return .66*math.sin(2*math.pi*y/1.53+p)+.25*math.sin(2*math.pi*y/.67+1.9*p)+.09*math.sin(2*math.pi*y/.42+2.7*p)
def profile(y):
    # fade at patch endpoints so neighbouring straight sections can match exactly
    e=min(1.,max(0.,(y+4)/.6),max(0.,(4-y)/.6))
    out=[(-2,D),(-1.6,D+.009*e*noise(y,4.1))]
    for j,cx in enumerate((-.8,.8)):
        p=1.3+2.9*j
        center=cx+.017*e*noise(y,p)
        # each berm and wall gets its own phase; keep full depth and flat water.
        a=.16+.012*e*noise(y,p+1);b=.16+.012*e*noise(y,p+3)
        f=.10+.009*e*noise(y,p+2);g=.10+.009*e*noise(y,p+4)
        l=.26+.018*e*noise(y,p+5);r=.26+.018*e*noise(y,p+7)
        zl=.15+.024*e*noise(y,p+8);zr=.15+.024*e*noise(y,p+10)
        out.extend([(center-a-l,D),(center-a-l*.73,D+zl*.56),(center-a-l*.48,D+zl),(center-a-l*.22,D+zl*.52),(center-a,D),
                    (center-(a+f)*.5,D*.49+.009*e*noise(y,p+6)),(center-f,.003),
                    (center+g,.003),(center+(b+g)*.5,D*.49+.009*e*noise(y,p+9)),(center+b,D),
                    (center+b+r*.22,D+zr*.52),(center+b+r*.48,D+zr),(center+b+r*.73,D+zr*.56),(center+b+r,D)])
        if j==0:out.append((0,D+.009*e*noise(y,7.2)))
    out.extend([(1.6,D+.009*e*noise(y,11.4)),(2,D)])
    assert all(out[i][0]<out[i+1][0] for i in range(len(out)-1))
    return out
rows=[profile(-4+L*j/N) for j in range(N+1)]
M=len(rows[0]);verts=[(x,-4+L*j/N,z) for j,row in enumerate(rows) for x,z in row]
faces=[];textures=[]
def triangle(a,b,c,tex):
    v=[verts[i] for i in (a,b,c)]
    n=cross(sub(v[1],v[0]),sub(v[2],v[0]))
    assert norm(n)>1e-10
    faces.append([a,b,c]);textures.append(tex)
for j in range(N):
    for i in range(M-1):
        a=j*M+i;b=a+1;c=b+M;d=a+M
        tex=water if all(verts[k][2]==.003 for k in (a,b,c,d)) else mud
        triangle(a,b,c,tex);triangle(a,c,d,tex)
top_count=len(faces)
# End caps and outer side walls. No collision, no coplanar duplicate top surfaces.
for j in (0,N):
    for i in range(M-1):
        a=j*M+i;b=a+1;va=verts[a];vb=verts[b]
        u=len(verts);verts.extend([(va[0],va[1],0),(vb[0],vb[1],0)])
        if j==0:triangle(u,u+1,b,mud);triangle(u,b,a,mud)
        else:triangle(u,b,u+1,mud);triangle(u,a,b,mud)
for i in (0,M-1):
    for j in range(N):
        a=j*M+i;b=a+M;va=verts[a];vb=verts[b]
        u=len(verts);verts.extend([(va[0],va[1],0),(vb[0],vb[1],0)])
        if i==0:triangle(u,a,b,mud);triangle(u,b,u+1,mud)
        else:triangle(u,b,a,mud);triangle(u,u+1,b,mud)
# Area weighted smooth top normals, separate normals for caps.
acc=[[0.,0.,0.] for v in verts]
for f in faces[:top_count]:
    a,b,c=[verts[i] for i in f];n=cross(sub(b,a),sub(c,a))
    assert n[2]>0
    for i in f:
        for k in range(3):acc[i][k]+=n[k]
ns=[];fs=[]
for i in range((N+1)*M):
    x,y,z=[k/norm(acc[i]) for k in acc[i]];ns.append((x,z,y))
for j,(f,t) in enumerate(zip(faces,textures)):
    if j<top_count:ids=f
    else:
        a,b,c=[verts[i] for i in f];n=cross(sub(b,a),sub(c,a));x,y,z=[k/norm(n) for k in n]
        ids=[len(ns)]*3;ns.append((x,z,y))
    fs.append(([(i,ni,verts[i][0]*2,verts[i][1]*.6+verts[i][2]*2) for i,ni in zip(f,ids)],0,t,b''))
def prop(k,v):return k.encode().ljust(64,b'\0')+v.encode().ljust(64,b'\0')
pts=[(x,z,y,0) for x,y,z in verts]
p=src/'models'/'rut_noise.p3d'
out=pack('4sII',b'MLOD',257,1)+encode({'flags':0,'res':1.},pts,ns,fs,{},[prop('autocenter','0'),prop('class','house')])
p.write_bytes(out);a=parse(p);assert len(a)==1 and len(a[0]['faces'])==len(fs) and len(a[0]['pts'])==len(pts)
wf=[f for f,t in zip(faces,textures) if t==water];assert len(wf)==4*N and all(verts[i][2]==.003 for f in wf for i in f)
# report actual sampled limits, not requested noise envelope
data=dict(points=len(pts),triangles=len(fs),top_triangles=top_count,water_faces=len(wf),lods=[lodname(l['res']) for l in a],
    slices=N+1,longitudinal_step_m=L/N,water_z_m=.003,z_range_m=[min(v[2] for v in verts),max(v[2] for v in verts)],
    peak_berm_above_layer_range_m=[min(max(z for x,z in row)-D for row in rows),max(max(z for x,z in row)-D for row in rows)],
    floor_width_range_m=[min(b[0]-a[0] for row in rows for a,b in zip(row,row[1:]) if a[1]==b[1]==.003),max(b[0]-a[0] for row in rows for a,b in zip(row,row[1:]) if a[1]==b[1]==.003)],
    sha256=hashlib.sha256(out).hexdigest())
(root/'mesh_report.json').write_text(json.dumps(data,indent=2));print(json.dumps(data))
(src/'config.cpp').write_text(r'''class CfgPatches {class Z80_MudLite02W {units[]={"Z80_MudLite02W_Rut"};weapons[]={};requiredVersion=2.10;requiredAddons[]={"Z80_MudLite02"};};};
class CfgVehicles {class Z80_MudLite02_Rut;class Z80_MudLite02W_Rut: Z80_MudLite02_Rut {scope=2;scopeCurator=2;displayName="QA mud natural ruts";model="\z80_mud_lite02w\models\rut_noise.p3d";};};''',encoding='ascii')
