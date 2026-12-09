from pathlib import Path
import math,sys,struct,json,hashlib
c=Path(sys.argv[2]) # verified ZPB constructor tools directory
sys.path[:0]=[str(c/'constructor/master'),str(c/'qa/lod_audit')]
from mlod_codec import encode,pack
from lod_mesh import parse,cross,sub,norm,lodname
root=Path(sys.argv[1]);src=root/'source'/'z80_mud_lite02';(src/'models').mkdir(parents=True);(src/'data').mkdir()
(root/'mission').mkdir();(root/'@Z80MudLite02'/'addons').mkdir(parents=True)
D=.15;W=.32;wall=.06;berm=.26;floor=W/2-wall;H=D*(W-wall)/berm
mud=br'a3\map_data\gdt_mud_co.paa';water=br'z80_mud_lite02\data\water_co.paa'
def prop(k,v):return k.encode().ljust(64,b'\0')+v.encode().ljust(64,b'\0')
def make(cut):
    section=[(-2,D)]
    if cut:
        for x in (-.8,.8):
            section.extend([(x-W/2-berm,D),(x-W/2-berm/2,D+H),(x-W/2,D),(x-floor,.003),(x+floor,.003),(x+W/2,D),(x+W/2+berm/2,D+H),(x+W/2+berm,D)])
    section.append((2,D))
    verts=[];ns=[];fs=[]
    def face(v,tex):
        a,b,d=v[:3];n=cross(sub(b,a),sub(d,a));mag=norm(n);assert mag>1e-10
        ix=len(verts);verts.extend(v);nx,ny,nz=[i/mag for i in n];ni=len(ns);ns.append((nx,nz,ny))
        fs.append(([(ix+i,ni,float(q[0]*2),float(q[1]*.6+q[2]*2)) for i,q in enumerate(v)],0,tex,b''))
    for i,((x,z),(xx,zz)) in enumerate(zip(section,section[1:])):
        tex=water if z==zz==.003 else mud
        face([(x,-4,z),(xx,-4,zz),(xx,4,zz),(x,4,z)],tex)
        face([(x,-4,0),(xx,-4,0),(xx,-4,zz),(x,-4,z)],mud)
        face([(xx,4,0),(x,4,0),(x,4,z),(xx,4,zz)],mud)
    face([(-2,4,0),(-2,-4,0),(-2,-4,D),(-2,4,D)],mud)
    face([(2,-4,0),(2,4,0),(2,4,D),(2,-4,D)],mud)
    pts=[(x,z,y,0) for x,y,z in verts]
    out=pack('4sII',b'MLOD',257,1)+encode({'flags':0,'res':1.},pts,ns,fs,{},[prop('autocenter','0'),prop('class','house')])
    k='rut' if cut else 'intact';p=src/'models'/f'{k}.p3d';p.write_bytes(out)
    l=parse(p);assert len(l)==1 and len(l[0]['faces'])==len(fs) and len(l[0]['pts'])==len(pts)
    return dict(model=k,points=len(pts),faces=len(fs),water_faces=sum(t==water for _,_,t,_ in fs),lods=[lodname(a['res']) for a in l],sha256=hashlib.sha256(out).hexdigest())
rows=[make(False),make(True)];assert rows[0]['water_faces']==0 and rows[1]['water_faces']==2
# Original periodic low-contrast muddy-water texture. 24-bit TGA, native tool converts to PAA.
N=128;data=bytearray()
for y in range(N):
 for x in range(N):
  a=2*math.pi*x/N;b=2*math.pi*y/N
  v=math.sin(3*a+math.sin(2*b))*2.8+math.cos(5*b-2*a)*1.8+math.sin(7*a+4*b)*1.2
  data.extend((int(67+v),int(69+v),int(59+v)))
(root/'water_co.tga').write_bytes(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,N,N,24,0)+data)
(src/'config.cpp').write_text(r'''class CfgPatches {class Z80_MudLite02 {units[]={"Z80_MudLite02_Intact","Z80_MudLite02_Rut"};weapons[]={};requiredVersion=2.10;requiredAddons[]={"A3_Structures_F","A3_Map_Data"};};};
class CfgVehicles {class House_F;class Z80_MudLite02_Intact: House_F {scope=2;scopeCurator=2;displayName="QA mud intact";model="\z80_mud_lite02\models\intact.p3d";destrType="DestructNo";armor=100000;};class Z80_MudLite02_Rut: Z80_MudLite02_Intact {displayName="QA mud twin ruts";model="\z80_mud_lite02\models\rut.p3d";};};''',encoding='ascii')
(root/'mesh_report.json').write_text(json.dumps(dict(profile={'depth':D,'width':W,'floor':2*floor,'wall':wall,'berm_width':berm,'berm_height':H,'water_offset':.003},models=rows),indent=2))
print('LITE02 MLOD PASS',rows)
