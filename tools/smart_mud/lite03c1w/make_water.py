from pathlib import Path
import math,sys,struct,json,hashlib
root=Path(sys.argv[1]);original=Path(sys.argv[2]);src=root/'source/z80_mud_lite03c1w/data'
raw=original.read_bytes()
assert raw[2]==2 and raw[16]==24 and raw[0]==0
w,h=struct.unpack_from('<HH',raw,12);assert (w,h)==(128,128)
pix=raw[18:];assert len(pix)==w*h*3
N=1024
def old(u,v):
 x=(u%1)*w;y=(v%1)*h;i=math.floor(x);j=math.floor(y);a=x-i;b=y-j
 def p(x,y,k):return pix[3*((y%h)*w+x%w)+k]
 return [(1-b)*((1-a)*p(i,j,k)+a*p(i+1,j,k))+b*((1-a)*p(i,j+1,k)+a*p(i+1,j+1,k)) for k in range(3)]
def field(u,v):
 a=2*math.pi*u;b=2*math.pi*v
 return 1.8*math.sin(2*a+b+.6*math.sin(3*b))+1.35*math.cos(a-3*b+1.1)+.9*math.sin(5*a+2*b+2)+.55*math.cos(7*a-5*b)
def ripple(u,v):
 a=2*math.pi*u;b=2*math.pi*v
 return .5*math.sin(15*a+9*b+.7*math.sin(3*a-2*b))+.28*math.sin(23*a-13*b)+.22*math.cos(11*a+27*b)
def clip(x):return max(0,min(255,round(x)))
base=bytearray();normal=bytearray();stats=[0.,0.,0.]
for j in range(N):
 v=j/N
 for i in range(N):
  u=i/N;a=2*math.pi*u;b=2*math.pi*v
  # Preserve original low-saturation color; blend two warped periodic samples
  p=old(2*u+.12*math.sin(b),2*v+.13*math.cos(a))
  q=old(3*u+.09*math.sin(2*b)+.37,3*v+.11*math.cos(2*a)+.19)
  f=field(u,v)+.6*ripple(u,v)
  c=[clip(.7*x+.3*y+f) for x,y in zip(p,q)]
  base.extend(c)
  for k in range(3):stats[k]+=c[k]
  # very low-amplitude height-derived tangent-space normal map
  e=1/N;dx=(ripple(u+e,v)-ripple(u-e,v))/(2*e)*.00018;dy=(ripple(u,v+e)-ripple(u,v-e))/(2*e)*.00018
  ll=math.sqrt(dx*dx+dy*dy+1)
  normal.extend([clip(127.5+127.5/ll),clip(127.5-127.5*dy/ll),clip(127.5-127.5*dx/ll)])
def tga(name,data):
 (root/name).write_bytes(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,N,N,24,0)+data)
tga('water_macro_co.tga',base);tga('water_ripple_nohq.tga',normal)
report={'original_sha256':hashlib.sha256(raw).hexdigest(),'original_mean_BGR':[sum(pix[k::3])/(w*h) for k in range(3)],'new_mean_BGR':[x/(N*N) for x in stats],'size':N,'period_m':12,'macro_baked_into_base':True,'normal_amplitude':.00018}
(root/'texture_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
