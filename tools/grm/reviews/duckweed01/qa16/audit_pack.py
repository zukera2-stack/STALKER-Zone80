from pathlib import Path
import struct,hashlib,json,sys,shutil
b=Path(sys.argv[1]); q=b/'v16_qa'; old=b/'v14_opt'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pbo(p):
    data=p.read_bytes(); off=0
    def c():
        nonlocal off
        i=data.index(0,off);s=data[off:i].decode('ascii');off=i+1;return s
    def hdr():
        nonlocal off
        a=struct.unpack_from('<5I',data,off);off+=20;return a
    assert c()=='' and hdr()[0]==0x56657273
    props={}
    while (k:=c()):props[k]=c()
    entries=[]
    while True:
        n=c();h=hdr()
        if not n:
            assert h==(0,0,0,0,0);break
        assert h[0]==0
        entries.append((n.replace('\\','/'),h[4]))
    out={}
    for n,size in entries:
        assert n not in out
        out[n]=data[off:off+size];off+=size
    assert off+21==len(data) and data[off]==0
    assert hashlib.sha1(data[:off]).digest()==data[off+1:]
    return props,out
def audit(folder,prefix,p):
    props,entries=pbo(p);assert props['prefix']==prefix
    expected={f.relative_to(folder).as_posix():f.read_bytes() for f in folder.rglob('*') if f.is_file()}
    assert set(entries)-set(expected)<= {'BIS_AddonInfo.hpp'}
    expected['config.cpp']=b'#include "BIS_AddonInfo.hpp"\r\n'+expected['config.cpp']
    assert all(entries[k]==v for k,v in expected.items()),'packed payload mismatch'
    return {'prefix':prefix,'entries':len(entries),'models':sum(n.endswith('.p3d') for n in entries),'sha256':sha(p),'bytes':p.stat().st_size}
v14=old/'@Zone80Duckweed'/'addons'/'z80_dw_shore.pbo'
v15=q/'@Zone80Duckweed'/'addons'/'z80_dw_shore.pbo'
a=audit(old/'source'/'z80_dw_shore','z80_dw_shore',v14)
c=audit(q/'source'/'z80_dw_shore','z80_dw_shore',v15)
assert a['models']==c['models']==23
assert a['sha256']=='f07c3c2edc3f8ecd8bb4d76ca4678aa15b58fa41c762d14381dadee66d9aba5d'
alias=q/'compare_source'/'z80_dw_compare14'
assert not alias.exists()
shutil.copytree(old/'source'/'z80_dw_shore',alias)
(alias/'$PBOPREFIX$').write_bytes(b'z80_dw_compare14')
f=alias/'config.cpp';t=f.read_text();assert t.count('Z80_DW_Shore13')==1;f.write_text(t.replace('Z80_DW_Shore13','Z80_DW_Compare14'),encoding='ascii')
assert all(sha(f)==sha(old/'source'/'z80_dw_shore'/'models'/f.name) for f in (alias/'models').glob('*.p3d'))
(q/'pack_audit.json').write_text(json.dumps({'v14':a,'v15':c},indent=2))
print(json.dumps({'v14':a,'v15':c},indent=2))