"""Bounded read-through LRU, exact sparse fine cells, transactional SQLite backing.
Coarse summaries are derived, not authoritative (no resolution-loss on eviction).
Single process/writer only. SI units. No network or tile streaming integration.
"""
from collections import OrderedDict, defaultdict
from dataclasses import asdict
import sqlite3, json, hashlib, zlib, struct, math
from baseline import Cell

REC=struct.Struct('<HHdddd')

def check_cell(c,depth):
    if not all(math.isfinite(v) for v in asdict(c).values()) or not (0<=c.plastic<=c.peak<=depth+1e-10 and c.yield_pa>=0 and c.shear_history>=0):raise ValueError('invalid cell')

class Tiles:
    def __init__(self,path,soil,dx=.04,tile_m=16.,coarse_factor=8,capacity=8,max_cached_cells=80000):
        if not all(math.isfinite(x) and x>0 for x in (dx,tile_m)):raise ValueError('tile dimensions')
        n=round(tile_m/dx)
        if not math.isfinite(dx) or dx<=0 or n<1 or n>65535 or abs(n*dx-tile_m)>1e-9 or type(coarse_factor)!=int or coarse_factor<1 or n%coarse_factor or type(capacity)!=int or capacity<1 or type(max_cached_cells)!=int or max_cached_cells<1:raise ValueError('tile parameters')
        self.dx=dx;self.n=n;self.coarse_factor=coarse_factor;self.capacity=capacity;self.max_cached_cells=max_cached_cells;self.soil=soil
        self.cache=OrderedDict();self.hits=self.misses=self.evictions=0
        self.db=sqlite3.connect(path)
        self.db.execute('PRAGMA journal_mode=WAL');self.db.execute('PRAGMA synchronous=FULL')
        self.db.execute('CREATE TABLE IF NOT EXISTS tiles (x INTEGER,y INTEGER, payload BLOB NOT NULL, sha TEXT NOT NULL, PRIMARY KEY(x,y))')
        self.db.execute('CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY,value TEXT NOT NULL)')
        config=json.dumps(dict(version=3,soil=asdict(soil),dx=dx,tile_m=tile_m,coarse_factor=coarse_factor),sort_keys=True)
        old=self.db.execute("SELECT value FROM meta WHERE key='config'").fetchone()
        if old is not None and old[0]!=config:self.db.close();raise ValueError('store config mismatch')
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO meta VALUES('config',?)",(config,))
            self.db.execute("INSERT OR IGNORE INTO meta VALUES('state',?)",('{"tick":-1,"contact":[],"ledger":{"raw_work_j":0.0,"raw_return_j":0.0,"raw_loss_j":0.0}}',))
    def split(self,k):
        if len(k)!=2 or not all(type(v)==int for v in k):raise ValueError('cell key')
        a,i=divmod(k[0],self.n);b,j=divmod(k[1],self.n);return (a,b),(i,j)
    def _pack(self,items):
        raw=b''.join(REC.pack(i,j,c.plastic,c.peak,c.yield_pa,c.shear_history) for (i,j),c in sorted(items.items()))
        return zlib.compress(raw,3),hashlib.sha256(raw).hexdigest()
    def _decode(self,payload,sha):
        dec=zlib.decompressobj();raw=dec.decompress(payload,self.n*self.n*REC.size+1)
        if len(raw)>self.n*self.n*REC.size or not dec.eof or dec.unused_data or dec.unconsumed_tail:raise ValueError('tile compressed size')
        if hashlib.sha256(raw).hexdigest()!=sha or len(raw)%REC.size:raise ValueError('tile checksum')
        out={}
        for i,j,p,h,y,s in REC.iter_unpack(raw):
            c=Cell(p,h,y,s);check_cell(c,self.soil.depth)
            if i>=self.n or j>=self.n or (i,j) in out:raise ValueError('tile cell key')
            out[i,j]=c
        return out
    def _remember(self,k,v):
        self.cache.pop(k,None)
        if len(v)>self.max_cached_cells:return
        self.cache[k]=v;self.cache.move_to_end(k)
        while len(self.cache)>self.capacity or sum(map(len,self.cache.values()))>self.max_cached_cells:
            self.cache.popitem(last=False);self.evictions+=1
    def _load(self,k):
        if k in self.cache:self.hits+=1;self.cache.move_to_end(k);return self.cache[k]
        self.misses+=1
        row=self.db.execute('SELECT payload,sha FROM tiles WHERE x=? AND y=?',k).fetchone()
        a=self._decode(*row) if row else {};self._remember(k,a);return a
    def get(self,k,default=None):
        t,l=self.split(k);return self._load(t).get(l,default)
    def get_many(self,keys):
        groups=defaultdict(list);out={}
        for k in keys:
            t,l=self.split(k);groups[t].append((k,l))
        for t,items in sorted(groups.items()):
            a=self._load(t)
            for k,l in items:out[k]=a.get(l,Cell())
        return out
    def state(self):return json.loads(self.db.execute("SELECT value FROM meta WHERE key='state'").fetchone()[0])
    def commit(self,changes,state,fail=False):
        # All staged cells and tick/contact metadata in a single transaction.
        groups=defaultdict(dict)
        for k,c in changes.items():
            check_cell(c,self.soil.depth);t,l=self.split(k);groups[t][l]=c
        rawstate=json.dumps(state,sort_keys=True,separators=(',',':'),allow_nan=False)
        # Stage a bounded set of cache candidates; do not retain all decoded dirty tiles.
        staged=OrderedDict()
        with self.db:
            for t,delta in sorted(groups.items()):
                a=dict(self._load(t));a.update(delta)
                payload,sha=self._pack(a)
                self.db.execute('INSERT OR REPLACE INTO tiles VALUES(?,?,?,?)',(*t,payload,sha))
                if len(a)<=self.max_cached_cells:
                    staged[t]=a
                    while len(staged)>self.capacity or sum(map(len,staged.values()))>self.max_cached_cells:staged.popitem(last=False)
            if fail:
                # During the SQL transaction, reads of previous touched keys are not
                # required. Remove any potentially stale cache entries on failure.
                raise RuntimeError('injected before commit')
            self.db.execute("UPDATE meta SET value=? WHERE key='state'",(rawstate,))
        for t in groups:self.cache.pop(t,None)
        for t,a in staged.items():self._remember(t,a)
    def coarse(self,t):
        # Means include all untouched fine cells as zero. Max and coverage separate.
        agg=defaultdict(list);k=self.coarse_factor
        for (i,j),c in self._load(t).items():agg[i//k,j//k].append(c.plastic)
        return {key:dict(mean_m=math.fsum(a)/(k*k),max_m=max(a),coverage=sum(x>0 for x in a)/(k*k)) for key,a in sorted(agg.items())}
    def digest(self):
        h=hashlib.sha256();h.update(json.dumps(self.state(),sort_keys=True,separators=(',',':')).encode())
        h.update(self.db.execute("SELECT value FROM meta WHERE key='config'").fetchone()[0].encode())
        for x,y,p,sha in self.db.execute('SELECT x,y,payload,sha FROM tiles ORDER BY x,y'):
            self._decode(p,sha);h.update(f'{x}:{y}:{sha};'.encode())
        return h.hexdigest()
    def stats(self):
        count,sz=self.db.execute('SELECT count(*),coalesce(sum(length(payload)),0) FROM tiles').fetchone()
        return dict(tiles=count,compressed_payload_bytes=sz,cached_tiles=len(self.cache),max_cached_cells=self.max_cached_cells,cached_cells=sum(map(len,self.cache.values())),hits=self.hits,misses=self.misses,evictions=self.evictions)
    def close(self):self.db.close()
