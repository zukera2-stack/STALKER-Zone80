"""Offline, fail-closed Arma residual impulse CONTRACT, not an engine adapter.
One aggregate COM impulse; owner, timing and native baseline supplied by caller.
No external side effects or claims of multiplayer exactly-once delivery.
"""
from dataclasses import dataclass
from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'mud06a3'))
from energy import residual

@dataclass(frozen=True)
class Sample:
    vehicle:str; owner:str; epoch:int; tick:int
    age_s:float; dt_s:float; mass_kg:float
    velocity:tuple; normal:tuple
    contact_confirmed:bool; baseline_n:float|None
    baseline_quality:str; drag_quality:str

@dataclass(frozen=True)
class Decision:
    status:str; impulse:tuple=(0.,0.,0.); work_j:float=0.

class Boundary:
    def __init__(self,max_accel=1.,max_age=.05,max_dt=.1):
        if not all(math.isfinite(x) and x>0 for x in (max_accel,max_age,max_dt)):raise ValueError('limits')
        self.max_accel=max_accel;self.max_age=max_age;self.max_dt=max_dt
        self.authority={};self.receipts={}
    def authorize(self,vehicle,owner,epoch):
        if not vehicle or not owner or type(epoch)!=int or epoch<0:raise ValueError('authority')
        if vehicle in self.authority and epoch<=self.authority[vehicle][1]:raise ValueError('epoch not increasing')
        self.authority[vehicle]=(owner,epoch)
    def prepare(self,s,requests):
        # Fail closed on all missing/estimated data; no guessed baseline=0.
        try:
            r=tuple(requests);v=tuple(s.velocity);n=tuple(s.normal)
            if self.authority.get(s.vehicle)!=(s.owner,s.epoch):return Decision('OWNER_MISMATCH')
            if type(s.tick)!=int or s.tick<0 or type(s.epoch)!=int:return Decision('INVALID')
            key=(s.vehicle,s.epoch)
            if s.tick<=self.receipts.get(key,-1):return Decision('DUPLICATE_OR_STALE')
            if not s.contact_confirmed:return Decision('NO_CONTACT')
            if s.baseline_quality!='MEASURED' or s.baseline_n is None or s.drag_quality!='CALIBRATED':return Decision('UNCALIBRATED')
            if len(v)!=3 or len(n)!=3 or not all(math.isfinite(x) for x in (*r,*v,*n,s.mass_kg,s.dt_s,s.age_s,s.baseline_n)) or any(x<0 for x in r) or s.mass_kg<=0 or s.baseline_n<0:return Decision('INVALID')
            if not 0<=s.age_s<=self.max_age or not 0<s.dt_s<=self.max_dt:return Decision('TIMING')
            nl=math.hypot(*n)
            if not .99<=nl<=1.01:return Decision('INVALID_NORMAL')
            n=tuple(x/nl for x in n);vn=math.fsum(a*b for a,b in zip(v,n));vt=tuple(a-vn*b for a,b in zip(v,n))
            # Bound proposed extra resistance at configured acceleration; subtract native only once.
            additional=max(0.,math.fsum(r)-s.baseline_n)
            additional=min(additional,s.mass_kg*self.max_accel)
            q=residual([additional],0.,vt,s.mass_kg,s.dt_s)
            # Local planning receipt, not acknowledgement that engine applied impulse.
            self.receipts[key]=s.tick
            return Decision('READY' if q.removed_j>0 else 'ZERO',q.impulse,q.work_j)
        except (ValueError,TypeError,OverflowError,AttributeError):return Decision('INVALID')
