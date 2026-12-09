"""MUD06A.2 candidate: sparse, rate-independent, displacement-return mapping.
SI; prescribed rigid-wheel trajectory; no Arma API, no native force application.
Contact quadrature uses world cell centers. Soft homogeneous layer only;
reject outside domain and simultaneous shared contact cells transactionally.
"""
from dataclasses import dataclass,asdict
import math,json,hashlib
import numpy as np
from scipy.optimize import brentq

@dataclass(frozen=True)
class Soil:
    kc:float; kp:float; n:float; cohesion:float; phi_deg:float; shear_k:float
    ke:float=1e8; depth:float=.45
    def __post_init__(self):
        if not all(math.isfinite(v) for v in asdict(self).values()) or not (self.kc>=0 and self.kp>0 and .5<=self.n<=2 and self.cohesion>=0 and 0<=self.phi_deg<89 and self.shear_k>0 and self.ke>0 and self.depth>=0):raise ValueError('soil')
PROFILES={'firm':Soil(2000,800000,1,1500,30,.015),'wet':Soil(1500,250000,1.1,1000,20,.03)}
@dataclass(frozen=True)
class Wheel:
    id:str; x:float; y:float; radius:float; width:float; load:float; speed:float; omega:float; yaw:float=0.
    def __post_init__(self):
        if not self.id or not all(math.isfinite(v) for k,v in asdict(self).items() if k!='id') or min(self.radius,self.width)<=0 or self.load<0:raise ValueError('wheel')
@dataclass(frozen=True)
class Cell:
    plastic:float=0.; peak:float=0.; yield_pa:float=0.; shear_history:float=0.
@dataclass(frozen=True)
class Result:
    id:str; z:float; fz:float; fx:float; ty:float; power_loss:float; contact_cells:int; status:str

class Field:
    def __init__(self,soil,dx=.04):
        if not math.isfinite(dx) or dx<=0:raise ValueError('dx')
        self.soil=soil;self.dx=dx;self.cells={};self.contact={};self.tick=-1
    def _solve(self,w,dt):
        s=self.soil;d=self.dx;area=d*d
        if w.load==0 or s.depth==0:return Result(w.id,0.,0.,0.,0.,0.,0,'NO_SOFT_CONTACT'),{},{}
        if abs(w.speed)*dt>d*.5+1e-12:raise ValueError('substep required')
        zmax=min(s.depth,.7*w.radius)
        amax=math.sqrt(zmax*(2*w.radius-zmax));extent=amax+w.width/2+d
        ii,jj=np.meshgrid(np.arange(math.floor((w.x-extent)/d),math.ceil((w.x+extent)/d)+1),np.arange(math.floor((w.y-extent)/d),math.ceil((w.y+extent)/d)+1),indexing='ij')
        c=math.cos(w.yaw);sn=math.sin(w.yaw)
        X=(ii+.5)*d-w.x;Y=(jj+.5)*d-w.y
        x=X*c+Y*sn;y=-X*sn+Y*c
        mask=(abs(x)<amax)&(abs(y)<w.width/2)
        keys=list(zip(ii[mask].tolist(),jj[mask].tolist()));x=x[mask];y=y[mask]
        if not keys:raise ValueError('under-resolved contact')
        rr=np.sqrt(np.maximum(0,w.radius*w.radius-x*x));old=[self.cells.get(k,Cell()) for k in keys]
        pl=np.array([v.plastic for v in old]);oldj=self.contact.get(w.id,{})
        def evalp(z):
            pen=np.maximum(0,z-w.radius+rr);L=2*math.sqrt(max(z*(2*w.radius-z),1e-24));E=s.kc*(1/w.width+1/L)+s.kp
            env=E*pen**s.n;trial=s.ke*np.maximum(0,pen-pl)
            p=np.minimum(trial,env)
            return p,pen
        if evalp(zmax)[0].sum()*area<w.load:raise ValueError('outside soft-layer domain')
        z=brentq(lambda z:evalp(z)[0].sum()*area-w.load,0,zmax,xtol=1e-12)
        p,pen=evalp(z);active=p>1e-9
        if not np.any(active):raise ValueError('no contact')
        # Unilateral return mapping: preserve compression history; no reset at stop/reverse.
        newp=np.maximum(pl,pen-p/s.ke)
        vrel=w.speed-w.omega*rr
        js=np.array([oldj.get(k,0.) for k in keys])+np.abs(vrel)*dt
        tau=(s.cohesion+p*math.tan(math.radians(s.phi_deg)))*(-np.expm1(-js/s.shear_k))
        # Do not generate static traction with unspecified direction.
        ft=-np.sign(vrel)*tau*active
        fx=float(ft.sum()*area);fz=float(p.sum()*area);ty=float((-rr*ft-x*p).sum()*area)
        changes={};contacts={}
        for i,k in enumerate(keys):
            if active[i]:
                o=old[i];pp=float(newp[i]);changes[k]=Cell(pp,max(o.peak,float(pen[i])),max(o.yield_pa,float(p[i])),o.shear_history+abs(float(vrel[i]))*dt)
                contacts[k]=float(js[i])
        # Power is signed net work of horizontal translation + axial rotation;
        # can briefly return energy during direction/geometry transition. Not an Arma impulse.
        return Result(w.id,z,fz,fx,ty,-(fx*w.speed+ty*w.omega),len(contacts),'SOFT'),changes,contacts
    def apply(self,tick,wheels,dt):
        if type(tick)!=int or tick<=self.tick or not math.isfinite(dt) or dt<=0:raise ValueError('tick/dt')
        wheels=sorted(wheels,key=lambda w:w.id)
        if len({w.id for w in wheels})!=len(wheels):raise ValueError('duplicate wheel')
        changes={};contact={};results=[]
        for w in wheels:
            r,updates,j=self._solve(w,dt)
            if changes.keys() & updates.keys():raise ValueError('simultaneous shared contact cells unsupported')
            changes.update(updates);contact[w.id]=j;results.append(r)
        self.cells.update(changes);self.contact=contact;self.tick=tick
        return results
    def snapshot(self):
        return json.dumps({'version':2,'soil':asdict(self.soil),'dx':self.dx,'tick':self.tick,'cells':[[*k,*asdict(v).values()] for k,v in sorted(self.cells.items())],'contact':[[w,[[*k,j] for k,j in sorted(a.items())]] for w,a in sorted(self.contact.items())]},sort_keys=True,separators=(',',':'),allow_nan=False)
    @classmethod
    def restore(cls,data):
        v=json.loads(data);assert v['version']==2
        f=cls(Soil(**v['soil']),v['dx']);f.tick=v['tick']
        for i,j,p,peak,y,sh in v['cells']:
            if (i,j) in f.cells or not all(math.isfinite(k) for k in (p,peak,y,sh)) or not (0<=p<=peak<=f.soil.depth+1e-10 and y>=0 and sh>=0):raise ValueError('invalid cell')
            f.cells[i,j]=Cell(p,peak,y,sh)
        for w,rows in v['contact']:
            if w in f.contact:raise ValueError('duplicate wheel')
            f.contact[w]={}
            for i,j,a in rows:
                if (i,j) not in f.cells or (i,j) in f.contact[w] or not math.isfinite(a) or a<0:raise ValueError('contact')
                f.contact[w][i,j]=a
        return f
    def digest(self):return hashlib.sha256(self.snapshot().encode()).hexdigest()
    def rut(self,x0,x1,y0,y1):
        a=[v.plastic for (i,j),v in self.cells.items() if x0<=(i+.5)*self.dx<=x1 and y0<=(j+.5)*self.dx<=y1]
        return float(np.mean(a)) if a else 0.
