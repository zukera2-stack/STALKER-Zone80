import collections, json, pathlib, struct, subprocess, hashlib, sys
base=pathlib.Path(sys.argv[1])
raw=base/'v15_geom_0d0eb30'/'raw'
out=base/'v15_native_0d0eb30'
exe=pathlib.Path(sys.argv[2])
script=base/'v14_opt'/'roundtrip.bio2s'
report=json.loads((raw.parent/'report.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def parse(p):
    data=p.read_bytes();o=0
    def take(n):
        nonlocal o
        v=data[o:o+n];o+=n
        if len(v)!=n:raise ValueError('truncated')
        return v
    def read(f):return struct.unpack('<'+f,take(struct.calcsize('<'+f)))
    def c():
        nonlocal o
        e=data.index(0,o);s=data[o:e].decode('ascii');o=e+1;return s
    if take(4)!=b'MLOD':raise ValueError('MLOD')
    _,nl=read('II')
    result={}
    for _ in range(nl):
        if take(4)!=b'P3DM':raise ValueError('P3DM')
        a,z,np,nn,nf,fl=read('IIIIII')
        v=[read('fffI')[:3] for _ in range(np)];n=[read('fff') for _ in range(nn)]
        fs=[]
        for i in range(nf):
            k,=read('I');a=[read('IIff') for j in range(4)][:k];flag,=read('I');tx=c();mt=c()
            if k!=3:raise ValueError('not triangular')
            pts=tuple(tuple(round(x,5) for x in (*v[idx],u,w)) for idx,_,u,w in a)
            # Cyclic order retains winding, unlike sorting all vertices.
            cyc=min(pts[j:]+pts[:j] for j in range(k))
            fs.append((cyc,flag,tx,mt))
        if take(4)!=b'TAGG':raise ValueError('TAGG')
        props={}
        while True:
            _,=read('B');name=c();size,=read('I');tag=take(size)
            if name=='#Property#':
                props[tag[:64].rstrip(b'\0').decode()]=tag[64:].rstrip(b'\0').decode()
            if name=='#EndOfFile#':break
        res,=read('f')
        if res in result:raise ValueError('duplicate LOD')
        result[res]=(collections.Counter(fs),props)
    if o!=len(data) or set(result)!={1.,4.,12.}:raise ValueError('LOD mismatch')
    return result
if out.exists():raise ValueError('native output already exists')
out.mkdir();(out/'models').mkdir();(out/'logs').mkdir()
rows=[]
for row in report['chunks']:
    name=row['name'];src=raw/(name+'.p3d');dst=out/'models'/src.name
    if sha(src)!=row['sha256']:raise ValueError('candidate hash mismatch')
    proc=subprocess.run([str(exe),'-a',str(script),str(src),str(dst)],cwd=str(exe.parent),capture_output=True,timeout=20)
    (out/'logs'/(name+'.log')).write_bytes(proc.stdout)
    (out/'logs'/(name+'.err')).write_bytes(proc.stderr)
    if proc.returncode or b'ROUNDTRIP_OK' not in proc.stdout or not dst.exists():raise ValueError((name,proc.returncode,proc.stdout,proc.stderr))
    a,b=parse(src),parse(dst)
    if a!=b:raise ValueError('native canonical mismatch '+name)
    rows.append({'name':name,'sha256':sha(dst),'lod_faces':[sum(a[i][0].values()) for i in (1.,4.,12.)]})
    print('PASS',name,rows[-1]['lod_faces'],flush=True)
if any(sha(raw/(r['name']+'.p3d'))!=r['sha256'] for r in report['chunks']):raise ValueError('source changed')
summary={'status':'NATIVE_READBACK_PASS','chunks':len(rows),'lod_faces':[sum(r['lod_faces'][i] for r in rows) for i in range(3)],'source_unchanged':True,'models':rows}
(out/'native_report.json').write_text(json.dumps(summary,indent=2))
print(json.dumps({k:v for k,v in summary.items() if k!='models'}),flush=True)