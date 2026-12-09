"""Standalone OBJ/MTL and original repeatable water texture. Not P3D/PAA or a game addon."""
from pathlib import Path
import math, struct, zlib, binascii
from mud_lite import Profile

def png(path,n=128):
    # Periodic ripple shading, muted brown-blue water; no alpha or dynamic physics.
    raw=bytearray()
    for y in range(n):
        raw.append(0)
        for x in range(n):
            a=2*math.pi*x/n;b=2*math.pi*y/n
            q=.50*math.sin(5*a+2*b+.5*math.sin(3*b))+.28*math.cos(3*a-7*b)+.16*math.cos(11*a+3*b)
            raw.extend(max(0,min(255,round(c+q*k))) for c,k in [(70,12),(87,16),(83,17)])
    def chunk(tag,data):return struct.pack('>I',len(data))+tag+data+struct.pack('>I',binascii.crc32(tag+data)&0xffffffff)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))

def build(out):
    p=Profile();half=p.width/2;floor=half-p.wall;reach=p.reach;peak=half+p.berm_width/2
    # Z-up, native terrain z=0; water at 3mm to avoid coincident faces.
    xs=[-reach-.2,-reach,-peak,-half,-floor,floor,half,peak,reach,reach+.2]
    zs=[max(.003,p.depth+p.height(x)) for x in xs]
    length=4.;s=['# Visual overlay only; Z-up in metres','mtllib mud_profile.mtl']
    for y in (0.,length):
        for x,z in zip(xs,zs):s.append(f'v {x:.7f} {y:.7f} {z:.7f}')
    for y in (0.,length):
        for x in xs:s.append(f'vt {x:.7f} {y:.7f}')
    n=len(xs)
    for i in range(n-1):
        water=i==4;s.append('usemtl water' if water else 'usemtl mud')
        j=i+1;k=i+2;s.append(f'f {j}/{j} {k}/{k} {k+n}/{k+n} {j+n}/{j+n}')
    assert zs[4]==zs[5]==.003 and all(z>=.003 for z in zs)
    (out/'mud_profile.obj').write_text('\n'.join(s)+'\n')
    (out/'mud_profile.mtl').write_text('newmtl mud\nKd 0.30 0.22 0.14\nKs 0.02 0.02 0.02\nnewmtl water\nKd 0.8 0.8 0.8\nKs 0.2 0.2 0.2\nNs 50\nmap_Kd water.png\n')
    png(out/'water.png')
    return dict(vertices=2*n,quads=n-1,water_quads=1,length_m=length,depth_m=p.depth,water_above_ground_m=.003)
if __name__=='__main__':
    import json
    out=Path(__file__).parent
    print(json.dumps(build(out),indent=2))
