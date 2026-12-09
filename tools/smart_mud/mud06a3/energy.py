"""Conservative Arma adapter boundary. Never export net SCM forces or torque.
One aggregate translational impulse per vehicle and tick; exact discrete work.
Not a full elastic/soil work balance and not an Arma runtime implementation.
"""
from dataclasses import dataclass
import math
@dataclass(frozen=True)
class Drag:
    impulse:tuple
    requested_n:float
    effective_n:float
    removed_j:float
    work_j:float
    remaining_ke_j:float

def residual(drag_requests, native_baseline_n, velocity, mass, dt):
    req=list(drag_requests);v=tuple(velocity)
    if len(v)!=3 or not all(math.isfinite(x) for x in (*req,native_baseline_n,*v,mass,dt)) or any(x<0 for x in req) or native_baseline_n<0 or mass<=0 or dt<=0:raise ValueError('invalid drag inputs')
    asked=math.fsum(req);force=max(0.,asked-native_baseline_n);speed=math.hypot(*v)
    if not all(math.isfinite(x) for x in (asked,force,speed,mass*speed,mass*speed*speed,force*dt)):raise ValueError('overflow')
    j=min(force*dt,mass*speed)
    impulse=tuple(-j*x/speed for x in v) if speed else (0.,0.,0.)
    # Work of discrete impulse, not simply F dot v dt; never reverse velocity.
    removed=j*(speed-.5*j/mass);ke=.5*mass*speed*speed
    return Drag(impulse,asked,j/dt,removed,-removed,.5*mass*(speed-j/mass)**2)

def raw_ledger(previous,results,dt):
    a=[-r.power_loss*dt for r in results]
    return dict(raw_work_j=previous['raw_work_j']+math.fsum(a),raw_return_j=previous['raw_return_j']+math.fsum(max(0,x) for x in a),raw_loss_j=previous['raw_loss_j']+math.fsum(max(0,-x) for x in a))

class ImpulseLedger:
    """Offline dispatch receipt: at most one aggregate impulse per vehicle and tick.
    Caller must supply a current tangent velocity, actual mass and verified native
    resistance baseline. Receipt persistence is local only; not a network exactly-once proof.
    """
    def __init__(self):self.receipts={}
    def dispatch(self,vehicle,tick,requests,baseline,velocity,mass,dt):
        if not isinstance(vehicle,str) or not vehicle or type(tick)!=int or tick<0:raise ValueError('vehicle/tick')
        old=self.receipts.get(vehicle,{'tick':-1,'removed_j':0.})
        if tick<=old['tick']:raise ValueError('duplicate or stale impulse')
        q=residual(requests,baseline,velocity,mass,dt)
        total=old['removed_j']+q.removed_j
        if not math.isfinite(total):raise ValueError('ledger overflow')
        self.receipts[vehicle]={'tick':tick,'removed_j':total}
        return q
