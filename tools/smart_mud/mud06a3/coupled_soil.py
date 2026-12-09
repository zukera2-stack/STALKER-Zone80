"""MUD06A.3: shared-capacity pressure allocator, deterministic batch transaction.
Physical overlap of rigid bodies is NOT modeled. Shared lattice contacts are
homogenized; cap at max individual local support, divide proportional to trial.
Loads outside coupled soft domain fail closed. No net force export to Arma.
"""
from baseline import Soil,Wheel,Cell,Result,PROFILES
from tile_store import Tiles
from energy import raw_ledger
import math, numpy as np
from scipy.optimize import brentq, least_squares

class Field:
    def __init__(self,soil,path=':memory:',dx=.04,capacity=8,max_cached_cells=80000):
        self.soil=soil;self.dx=dx;self.store=Tiles(path,soil,dx=dx,capacity=capacity,max_cached_cells=max_cached_cells)
        st=self.store.state();self.tick=st['tick'];self.contact={w:{(i,j):a for i,j,a in rs} for w,rs in st['contact']};self.ledger=st['ledger']
    def prepare(self,w,dt):
        s=self.soil;d=self.dx;zmax=min(s.depth,.7*w.radius)
        if not (.1<=w.radius<=2. and .05<=w.width<=2.) or abs(w.x)>1e6 or abs(w.y)>1e6:raise ValueError('wheel geometry outside candidate domain')
        if abs(w.speed)*dt>d*.5+1e-12:raise ValueError('substep required')
        amax=math.sqrt(zmax*(2*w.radius-zmax));extent=amax+w.width/2+d
        if (2*extent/d+4)**2>200000:raise ValueError('contact sample budget')
        ii,jj=np.meshgrid(np.arange(math.floor((w.x-extent)/d),math.ceil((w.x+extent)/d)+1),np.arange(math.floor((w.y-extent)/d),math.ceil((w.y+extent)/d)+1),indexing='ij')
        c=math.cos(w.yaw);sn=math.sin(w.yaw);X=(ii+.5)*d-w.x;Y=(jj+.5)*d-w.y
        x=X*c+Y*sn;y=-X*sn+Y*c;mask=(abs(x)<amax)&(abs(y)<w.width/2)
        keys=list(zip(ii[mask].tolist(),jj[mask].tolist()));x=x[mask]
        if not keys:raise ValueError('under-resolved contact')
        rr=np.sqrt(np.maximum(0,w.radius*w.radius-x*x));old_map=self.store.get_many(keys);old=[old_map[k] for k in keys];pl=np.array([v.plastic for v in old]);oldj=self.contact.get(w.id,{})
        return dict(w=w,keys=keys,x=x,rr=rr,old=old,pl=pl,oldj=oldj,zmax=zmax)
    def pressure(self,a,z):
        w=a['w'];s=self.soil;pen=np.maximum(0,z-w.radius+a['rr']);L=2*math.sqrt(max(z*(2*w.radius-z),1e-24));E=s.kc*(1/w.width+1/L)+s.kp
        return np.minimum(s.ke*np.maximum(0,pen-a['pl']),E*pen**s.n),pen
    def apply(self,tick,wheels,dt,inject_fail=False):
        if type(tick)!=int or tick<=self.tick or not math.isfinite(dt) or dt<=0:raise ValueError('tick/dt')
        wheels=sorted(wheels,key=lambda w:w.id)
        if len(wheels)>400:raise ValueError('batch wheel limit')
        if len({w.id for w in wheels})!=len(wheels):raise ValueError('duplicate wheel')
        area=self.dx**2;s=self.soil
        active=[];potential=0
        for w in wheels:
            if w.load>0 and s.depth>0:
                a=self.prepare(w,dt);potential+=len(a['keys'])
                if potential>500000:raise ValueError('batch sample budget')
                active.append(a)
        inactive=[Result(w.id,0.,0.,0.,0.,0.,0,'NO_SOFT_CONTACT') for w in wheels if w.load==0 or s.depth==0]
        # Build groups from maximum potential footprints, not only initial contacts.
        parent=list(range(len(active)));seen={}
        def find(i):
            while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
            return i
        for i,a in enumerate(active):
            for k in a['keys']:
                if k in seen:parent[find(i)]=find(seen[k])
                else:seen[k]=i
        groups={}
        for i,a in enumerate(active):groups.setdefault(find(i),[]).append(a)
        changes={};contacts={w.id:{} for w in wheels};results=list(inactive);overlaps=0;caperr=0.
        for group in groups.values():
            z0=[]
            for a in group:
                if self.pressure(a,a['zmax'])[0].sum()*area<a['w'].load:raise ValueError('outside soft-layer domain')
                z0.append(brentq(lambda z:self.pressure(a,z)[0].sum()*area-a['w'].load,0,a['zmax'],xtol=1e-12))
            allkeys=sorted({k for a in group for k in a['keys']});idx={k:i for i,k in enumerate(allkeys)}
            oldmap={k:o for a in group for k,o in zip(a['keys'],a['old'])}
            maps=[np.array([idx[k] for k in a['keys']],dtype=int) for a in group]
            def alloc(z):
                ps=[];pens=[];total=np.zeros(len(allkeys));cap=total.copy()
                for a,m,v in zip(group,maps,z):
                    p,pen=self.pressure(a,v);ps.append(p);pens.append(pen);total[m]+=p;np.maximum.at(cap,m,p)
                fraction=np.divide(cap,total,out=np.zeros_like(cap),where=total>0)
                return [p*fraction[m] for p,m in zip(ps,maps)],pens,cap
            loads=np.array([a['w'].load for a in group])
            def error(z):return (np.array([p.sum()*area for p in alloc(z)[0]])-loads)/loads
            if np.max(abs(error(z0)))<1e-8:z=z0
            else:
                # No fictitious support: solver must close each target load and respect domain.
                sol=least_squares(error,z0,bounds=(np.zeros(len(group)),[a['zmax'] for a in group]),diff_step=1e-5,xtol=1e-12,ftol=1e-12,gtol=1e-12,max_nfev=200)
                if np.max(abs(error(sol.x)))>1e-6:raise ValueError('coupled load outside supported domain or not converged')
                z=sol.x
            ps,pens,cap=alloc(z);used=np.zeros(len(allkeys));nactive=np.zeros(len(allkeys),int);deep=used.copy();sh=used.copy()
            for a,m,p,pen,v in zip(group,maps,ps,pens,z):
                w=a['w'];mask=p>1e-9;used[m]+=p;nactive[m]+=mask.astype(int);np.maximum.at(deep,m,np.where(mask,pen,0))
                vr=w.speed-w.omega*a['rr'];js=np.array([a['oldj'].get(k,0.) for k in a['keys']])+abs(vr)*dt
                # Fractional cohesion area across shared cell. Friction already apportioned by p.
                share=np.divide(p,cap[m],out=np.zeros_like(p),where=cap[m]>0)
                tau=(s.cohesion*share+p*math.tan(math.radians(s.phi_deg)))*(-np.expm1(-js/s.shear_k))
                ft=-np.sign(vr)*tau*mask;fx=float(ft.sum()*area);fz=float(p.sum()*area);ty=float((-a['rr']*ft-a['x']*p).sum()*area)
                sh[m]+=share*abs(vr)*dt
                contacts[w.id]={k:float(j) for k,j,b in zip(a['keys'],js,mask) if b}
                results.append(Result(w.id,float(v),fz,fx,ty,-(fx*w.speed+ty*w.omega),int(mask.sum()),'SOFT'))
            caperr=max(caperr,float(np.max(abs(used-cap))));overlaps+=int(np.sum(nactive>1))
            for i,k in enumerate(allkeys):
                if used[i]<=1e-9:continue
                o=oldmap[k];pen=float(deep[i]);p=float(used[i]);pp=max(o.plastic,pen-p/s.ke)
                changes[k]=Cell(pp,max(o.peak,pen),max(o.yield_pa,p),o.shear_history+float(sh[i]))
        results.sort(key=lambda r:r.id)
        ledger=raw_ledger(self.ledger,results,dt)
        state=dict(tick=tick,contact=[[w,[[*k,a] for k,a in sorted(j.items())]] for w,j in sorted(contacts.items())],ledger=ledger)
        self.store.commit(changes,state,fail=inject_fail);self.contact=contacts;self.tick=tick;self.ledger=ledger
        return results,dict(shared_cells=overlaps,max_capacity_error_pa=caperr)
