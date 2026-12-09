from pathlib import Path
import sys
sys.path[:0]=[r'D:\ZPB_CONSTRUCTOR\source-2d40135429bc79d2108d8d75b09433b462722ef4\tools\constructor\master',r'D:\ZPB_CONSTRUCTOR\source-2d40135429bc79d2108d8d75b09433b462722ef4\tools\qa\lod_audit']
from mlod_codec import encode,pack
from lod_mesh import parse
p=Path(sys.argv[1]);s=float(sys.argv[2])
def prop(k,v):return k.encode().ljust(64,b'\0')+v.encode().ljust(64,b'\0')
pts=[(-s,0,-s,0),(s,0,-s,0),(s,0,s,0),(-s,0,s,0)]
fs=[([(0,0,0,0),(1,0,1,0),(2,0,1,1)],0,br'a3\map_data\gdt_mud_co.paa',b''),([(0,0,0,0),(2,0,1,1),(3,0,0,1)],0,br'a3\map_data\gdt_mud_co.paa',b'')]
p.write_bytes(pack('4sII',b'MLOD',257,1)+encode({'flags':0,'res':1.},pts,[(0,1,0)],fs,{},[prop('autocenter','0'),prop('class','house')]))
assert len(parse(p)[0]['faces'])==2
