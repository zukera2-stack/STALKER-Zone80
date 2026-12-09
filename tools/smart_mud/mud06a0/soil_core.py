"""Smart Mud MUD06A.0, independent load-driven soil proxy. SI units.
No external physics code, no Arma API, no dependence beyond Python stdlib.
"""
from dataclasses import dataclass, asdict, replace
from math import exp, expm1, isfinite, tan, radians, fsum, hypot
import json
from collections import defaultdict


def finite(*xs):
    if not all(isfinite(x) for x in xs):
        raise ValueError('nonfinite input')


def bounded(x, lo, hi):
    return min(hi, max(lo, x))


@dataclass(frozen=True, slots=True)
class Soil:
    # kc [Pa*m**(1-n)], kphi [Pa/m**n], Ke [Pa/m], damping [Pa*s/m]
    kc: float = 0.0
    kphi: float = 200000.0
    n: float = 1.1
    ke: float = 2e6
    damping: float = 30000.0
    cohesion: float = 1000.0
    phi_deg: float = 20.0
    shear_k: float = .03
    relax_s: float = .25
    wet_softening: float = .65
    compaction_gain: float = .6
    berm_fraction: float = .65

    def __post_init__(self):
        finite(self.kc,self.kphi,self.n,self.ke,self.damping,self.cohesion,self.phi_deg,self.shear_k,self.relax_s,self.wet_softening,self.compaction_gain,self.berm_fraction)
        if not (self.kc >= 0 and self.kphi > 0 and .5 <= self.n <= 2 and self.ke > 0
                and self.damping >= 0 and self.cohesion >= 0 and 0 <= self.phi_deg < 89
                and self.shear_k > 0 and self.relax_s > 0 and 0 <= self.wet_softening < 1
                and self.compaction_gain >= 0 and 0 <= self.berm_fraction <= 1):
            raise ValueError('invalid soil parameters')


@dataclass(frozen=True, slots=True)
class Cell:
    depth: float = .4          # finite soft layer [m] (normal to surface)
    moisture: float = .5
    plastic: float = 0.0       # irreversible compression [m]
    yield_pa: float = 0.0       # envelope pressure history [Pa], diagnostic proxy
    peak_z: float = 0.0        # historical compression, for moisture transition
    shear_m: float = 0.0       # persistent scalar soil history, NOT wheel slip
    compaction: float = 0.0
    berm: float = 0.0          # equivalent deposited height [m]
    reservoir: float = 0.0     # material awaiting placement, equivalent height
    compressed: float = 0.0    # volume lost to densification, equivalent height

    def __post_init__(self):
        finite(self.depth,self.moisture,self.plastic,self.yield_pa,self.peak_z,self.shear_m,self.compaction,self.berm,self.reservoir,self.compressed)
        if not (self.depth >= 0 and 0 <= self.moisture <= 1 and 0 <= self.plastic <= self.depth
                and self.yield_pa >= 0 and self.plastic <= self.peak_z <= self.depth
                and self.shear_m >= 0 and 0 <= self.compaction <= 1
                and min(self.berm,self.reservoir,self.compressed) >= 0):
            raise ValueError('invalid cell state')


@dataclass(frozen=True, slots=True)
class Response:
    state: Cell
    z: float                   # total compression, NOT added to plastic again
    elastic: float
    pressure_pa: float         # soft soil share only
    hard_pa: float             # reaction deficit carried by rigid base, not an impulse
    tau_pa: float              # shear capacity; not extra motor thrust
    contact: bool


def modulus(soil, cell, inv_b):
    finite(inv_b)
    if inv_b <= 0:
        raise ValueError('invalid inverse width')
    return (soil.kc*inv_b+soil.kphi)*(1-soil.wet_softening*cell.moisture)*(1+soil.compaction_gain*cell.compaction)


def footprint_inv_width(width, length):
    finite(width,length)
    if min(width,length) <= 0: raise ValueError('degenerate footprint')
    return 1/width+1/length


def step(soil, cell, pressure, inv_b, dt, slip_speed=None, normal_speed=0., contact=True):
    """Prescribed normal load, with exact exponential plastic relaxation for frozen coefficients.
    positive normal_speed = separation. No contact => zero transient response; retain memory.
    Compaction feeds future steps; moisture is external. Shear may accumulate without changing
    rut depth (load-driven compression only at this stage). Deposits tracked, not yet colliders.
    """
    finite(pressure,inv_b,dt,normal_speed)
    if pressure < 0 or dt < 0 or inv_b <= 0: raise ValueError('invalid load/time/width')
    if slip_speed is not None: finite(slip_speed)
    if not contact or pressure == 0:
        return Response(cell,cell.plastic,0.,0.,0.,0.,False)
    if cell.depth == 0:
        return Response(cell,0.,0.,0.,pressure,0.,True)
    B=modulus(soil,cell,inv_b)
    # Cap historical yield if the current envelope softens; keep plastic memory.
    yield0=min(cell.yield_pa,B*cell.peak_z**soil.n)
    # Load-driven compression envelope (not Chrono displacement-driven return mapping).
    p=pressure
    # Finite layer: only the soft-soil load capacity drives plastic deformation.
    # Excess load passes to the underlying hard surface.
    p_cap=min(p,B*cell.depth**soil.n,soil.ke*cell.depth)
    zvirgin=min(cell.depth,(p_cap/B)**(1/soil.n))
    # Plastic strain is the hardening variable. A prior peak pressure alone must
    # not block continued creep during a sustained load (or at the rigid base).
    target=max(cell.plastic,zvirgin-p_cap/soil.ke)
    target=bounded(target,cell.plastic,cell.depth)
    dz=(target-cell.plastic)*(-expm1(-dt/soil.relax_s))
    zp=bounded(cell.plastic+dz,cell.plastic,cell.depth)
    z=min(cell.depth,zp+p/soil.ke)
    elastic=z-zp
    # Physical pressure supported by the current elastic compression, damped, nonnegative.
    soft=bounded(soil.ke*elastic-soil.damping*normal_speed,0.,p)
    hard=max(0.,p-soft) if z>=cell.depth-1e-12 else 0.
    peak=max(cell.peak_z,z)
    yield1=max(yield0,min(p_cap,B*peak**soil.n))
    # Compaction is a bounded history proxy. Do not feed within this step.
    comp=bounded(cell.compaction+dz/cell.depth,0.,1.)
    j=cell.shear_m+(abs(slip_speed)*dt if slip_speed is not None else 0.)
    tau=(soil.cohesion+soft*tan(radians(soil.phi_deg)))*(-expm1(-j/soil.shear_k)) if slip_speed is not None else 0.
    new=replace(cell,plastic=zp,peak_z=peak,yield_pa=yield1,shear_m=j,compaction=comp,
                reservoir=cell.reservoir+dz*soil.berm_fraction,
                compressed=cell.compressed+dz*(1-soil.berm_fraction))
    finite(z,elastic,soft,hard,tau)
    return Response(new if dt>0 else cell,z,elastic,soft,hard,tau,True)


def compression_resistance(soil,cell,width,length,z,baseline_n=0.):
    """Bekker work integral proxy [N]. Baseline subtraction avoids automatic double counting.
    Not calibrated to Arma, no thrust or normal force is added.
    """
    finite(z,baseline_n)
    if z<0 or baseline_n<0: raise ValueError('invalid resistance')
    B=modulus(soil,cell,footprint_inv_width(width,length))
    return max(0.,width*B*min(z,cell.depth)**(soil.n+1)/(soil.n+1)-baseline_n)

def residual_impulse(force_n, velocity_xy, dt, effective_mass):
    """Dissipative proxy. Limit impulse to stopping momentum (not full wheel dynamics)."""
    x,y=velocity_xy; finite(force_n,x,y,dt,effective_mass)
    if min(force_n,dt)<0 or effective_mass<=0: raise ValueError('invalid impulse')
    speed=hypot(x,y)
    if speed==0: return (0.,0.)
    magnitude=min(force_n*dt,effective_mass*speed)
    return (-magnitude*x/speed,-magnitude*y/speed)


@dataclass(frozen=True, slots=True)
class Stamp:
    cell: tuple[int,int]
    identity: str             # globally unique owner epoch / tick / wheel / cell
    force_n: float            # portion of normal force assigned to this cell
    coverage: float           # fraction of cell area, overlap approximation
    inv_b: float
    slip_speed: float | None = None

    def __post_init__(self):
        if len(self.cell)!=2 or not all(type(v) is int for v in self.cell) or not self.identity:
            raise ValueError('invalid identity/cell')
        finite(self.force_n,self.coverage,self.inv_b)
        if self.force_n<0 or not 0<self.coverage<=1 or self.inv_b<=0: raise ValueError('invalid stamp')
        if self.slip_speed is not None: finite(self.slip_speed)


class Field:
    """Sparse server reference. Batch is atomic; monotonic tick, deterministic aggregation.
    Dedup within batch; repeat tick rejected (caller owns journal/epoch, not implemented here).
    """
    def __init__(self, soil=Soil(), spacing=.25, default=Cell()):
        finite(spacing)
        if spacing<=0: raise ValueError('invalid spacing')
        self.soil,self.spacing,self.default=soil,spacing,default
        self.cells={}; self.last_tick=-1

    def apply(self,tick,stamps,dt):
        if type(tick) is not int or tick<=self.last_tick: raise ValueError('stale tick')
        finite(dt)
        if dt<0: raise ValueError('invalid dt')
        groups=defaultdict(list); seen={}
        for s in stamps:
            if s.identity in seen:
                if seen[s.identity]!=s: raise ValueError('conflicting duplicate')
                continue
            seen[s.identity]=s;groups[s.cell].append(s)
        updates={}; responses={}
        for key,items in sorted(groups.items()):
            items=sorted(items,key=lambda s:s.identity)
            force=fsum(s.force_n for s in items)
            coverage=min(1.,fsum(s.coverage for s in items))
            inv_b=fsum(s.inv_b*s.force_n for s in items)/force if force else items[0].inv_b
            slip=(fsum(abs(s.slip_speed)*s.force_n for s in items)/force
                  if force and all(s.slip_speed is not None for s in items) else None)
            r=step(self.soil,self.cells.get(key,self.default),force/(coverage*self.spacing**2),inv_b,dt,slip)
            # This is a homogenized cell: apply coverage to irreversible change/volume.
            # Homogenize history too; this is not subcell resolved SCM.
            old=self.cells.get(key,self.default); s=r.state
            changes={name:getattr(old,name)+coverage*(getattr(s,name)-getattr(old,name))
                     for name in ('plastic','compaction','shear_m','reservoir','compressed','peak_z','yield_pa')}
            state=s if coverage==1 else replace(s,**changes)
            if key in self.cells or state!=self.default: updates[key]=state
            responses[key]=replace(r,state=state)
        self.cells.update(updates);self.last_tick=tick
        return responses

    def move_reservoir(self,src,dst,amount):
        """Conservative equivalent-height transfer on equal-area cells; no terrain removal.
        Caller must validate masks/berm capacity. No implicit material creation.
        """
        finite(amount)
        if amount<0 or src==dst: raise ValueError('invalid transfer')
        a=self.cells.get(src,self.default); b=self.cells.get(dst,self.default)
        moved=min(a.reservoir,amount)
        self.cells[src]=replace(a,reservoir=a.reservoir-moved)
        self.cells[dst]=replace(b,berm=b.berm+moved)
        return moved

    def snapshot(self):
        return json.dumps(dict(version=1,soil=asdict(self.soil),spacing=self.spacing,default=asdict(self.default),
              last_tick=self.last_tick,cells=[[list(k),asdict(v)] for k,v in sorted(self.cells.items())]),
              sort_keys=True,separators=(',',':'),allow_nan=False)

    @classmethod
    def restore(cls,data):
        d=json.loads(data)
        if d['version']!=1: raise ValueError('snapshot version')
        f=cls(Soil(**d['soil']),d['spacing'],Cell(**d['default']))
        if type(d['last_tick']) is not int or d['last_tick']< -1: raise ValueError('snapshot tick')
        f.last_tick=d['last_tick']
        for k,v in d['cells']:
            if len(k)!=2 or not all(type(x) is int for x in k) or tuple(k) in f.cells: raise ValueError('snapshot key')
            f.cells[tuple(k)]=Cell(**v)
        return f
