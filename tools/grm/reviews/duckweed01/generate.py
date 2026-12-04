from pathlib import Path
import hashlib, json, struct, sys
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
N=1024
PREFIX=r'z\zone80_duckweed'
VARIANTS=[('small',2,1729,.39),('medium',4,3947,.61),('sparse',8,8179,.24)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def texture(seed,size,cover):
 rng=np.random.default_rng(seed)
 def noise(n):
  a=rng.integers(0,256,(n,n),dtype=np.uint8)
  return np.asarray(Image.fromarray(a).resize((N,N),Image.Resampling.BICUBIC),dtype=np.float32)/255
 x,y=np.meshgrid(np.linspace(-1,1,N,dtype=np.float32),np.linspace(-1,1,N,dtype=np.float32))
 radial=np.sqrt((x/.98)**2+(y/.96)**2)
 field=(.55*noise(13)+.29*noise(36)+.16*noise(90))-.23*radial**2
 eligible=(radial<.97)&(np.maximum(abs(x),abs(y))<.94)
 cut=np.quantile(field[eligible],1-cover/eligible.mean())
 core=(field>cut)&eligible
 micro=noise(300);detail=noise(650);mottle=noise(58)
 rgb=np.stack([52+35*mottle+26*micro+11*detail,69+46*mottle+35*micro+13*detail,24+20*mottle+15*micro+8*detail],axis=-1).clip(0,255).astype('uint8')
 im=Image.fromarray(np.dstack([rgb,np.zeros((N,N),np.uint8)]),'RGBA'); dr=ImageDraw.Draw(im)
 alpha=Image.fromarray((core*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.7)); im.putalpha(alpha)
 count=int(size*size*11000)
 for i in range(count):
  u,v=rng.integers(4,N-4,2);u=int(u);v=int(v)
  if not core[v,u]:continue
  r=max(.8,min(3.2,float(rng.uniform(.004,.012)*N/size)))
  base=float(rng.uniform(.70,1.22));c=tuple(int(min(255,b*base)) for b in (93,132,48))+(255,)
  dr.ellipse((u-r,v-r*.68,u+r,v+r*.68),fill=c)
 a=np.array(im);a[:12,:,3]=a[-12:,:,3]=a[:,:12,3]=a[:,-12:,3]=0
 return Image.fromarray(a)
def tag(name,data=b''):return b'\x01'+name.encode()+b'\0'+struct.pack('<I',len(data))+data
def model(name,size):
 h=size/2;pts=[(-h,0,-h),(-h,0,h),(h,0,h),(h,0,-h)];uv=[(0,1),(0,0),(1,0),(1,1)]
 p=b'MLOD'+struct.pack('<II',257,1)+b'P3DM'+struct.pack('<6I',28,256,4,4,1,0)
 p+=b''.join(struct.pack('<3fI',*v,0) for v in pts)+struct.pack('<3f',0,1,0)*4
 p+=struct.pack('<I',4)+b''.join(struct.pack('<IIff',i,i,*v) for i,v in enumerate(uv))+struct.pack('<I',0)
 p+=(PREFIX+'\\data\\'+name+'_ca.paa').encode()+b'\0'+(PREFIX+r'\data\duckweed.rvmat').encode()+b'\0TAGG'
 p+=tag('#UVSet#',struct.pack('<I8f',0,*[a for v in uv for a in v]))
 for key,val in [('lodnoshadow','1'),('autocenter','0'),('canocclude','0')]:p+=tag('#Property#',key.encode().ljust(64,b'\0')+val.encode().ljust(64,b'\0'))
 return p+tag('#EndOfFile#')+struct.pack('<f',1.)
def main(root):
 d=root/'zone80_duckweed'/'data';m=d.parent/'models';d.mkdir(parents=True,exist_ok=False);m.mkdir()
 mat='''ambient[]={0.85,0.85,0.85,1};
diffuse[]={0.65,0.65,0.65,1};
forcedDiffuse[]={0,0,0,0};
emmisive[]={0,0,0,0};
specular[]={0.025,0.025,0.025,0};
specularPower=12;
PixelShaderID="Normal";
VertexShaderID="Basic";
renderFlags[]={"AlphaTest64"};
'''
 (d/'duckweed.rvmat').write_text(mat,encoding='ascii')
 (d.parent/'config.cpp').write_text('class CfgPatches { class Z80_Duckweed { units[]={}; weapons[]={}; requiredVersion=1.0; requiredAddons[]={"A3_Data_F"}; }; };\n',encoding='ascii')
 (d.parent/'$PBOPREFIX$').write_text(PREFIX,encoding='ascii')
 report=[]
 for name,size,seed,cov in VARIANTS:
  im=texture(seed,size,cov);p=d/(name+'_ca.png');im.save(p);p3=m/(name+'.p3d');p3.write_bytes(model(name,size));a=np.array(im)[:,:,3];frac=float((a>=64).mean());assert abs(frac-cov)<.08,(name,frac,cov);assert not np.any(a[:12]) and not np.any(a[-12:]) and not np.any(a[:,:12]) and not np.any(a[:,-12:]);assert a.max()==255 and a.min()==0
  report.append(dict(name=name,size_m=size,alpha_ge64_fraction=frac,texture_sha256=sha(p),model_sha256=sha(p3),resolution_lods=1,points=4,quads=1,triangles=2,collision_lods=0))
 (root/'source-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
