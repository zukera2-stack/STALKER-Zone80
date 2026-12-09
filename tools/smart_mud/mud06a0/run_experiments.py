"""Deterministic illustrative curves and CPU-only timing. No native game/reference Chrono."""
from soil_core import *
from dataclasses import replace
from time import perf_counter
from statistics import median,quantiles
import csv, platform, random
from pathlib import Path
ROOT=Path(__file__).parent
s=Soil();b=footprint_inv_width(.25,.4)
def load(p,w,dt=.01,T=3.,c=None):
    c=c or Cell(moisture=w)
    for _ in range(round(T/dt)):
        r=step(s,c,p,b,dt,slip_speed=.1);c=r.state
    return r
rows=[]
for w in (0,.5,1):
    for p in (5000,15000,30000,60000,120000,300000):
        r=load(p,w);rows.append(dict(w=w,load_pa=p,total_m=r.z,plastic_m=r.state.plastic,elastic_m=r.elastic,hard_pa=r.hard_pa,compaction=r.state.compaction))
with (ROOT/'load_curve.csv').open('w',newline='') as f:
    wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
c=Cell(moisture=.5);history=[];dt=.01
for i in range(1200):
    p=30000 if i<300 or 500<=i<800 else 60000 if 900<=i<1100 else 0
    r=step(s,c,p,b,dt,slip_speed=.1 if p else None);c=r.state
    if i%10==0 or i in (299,499,799,899,1099,1199):history.append(dict(t_s=(i+1)*dt,p_pa=p,total_m=r.z,plastic_m=c.plastic,elastic_m=r.elastic,yield_pa=c.yield_pa,shear_m=c.shear_m))
with (ROOT/'history.csv').open('w',newline='') as f:
    wr=csv.DictWriter(f,fieldnames=list(history[0]));wr.writeheader();wr.writerows(history)
convergence=[]
for dt in (.2,.1,.05,.025,.01,.005):
    r=load(30000,.5,dt=dt);convergence.append(dict(dt_s=dt,total_m=r.z,plastic_m=r.state.plastic))
bench=[]
for vehicles,cells_per_wheel in [(v,c) for c in (1,4) for v in (1,10,50,100)]:
    field=Field();st=[Stamp((i,0),str(i),2000/cells_per_wheel,.7/cells_per_wheel,b,.1) for i in range(vehicles*4*cells_per_wheel)]
    times=[]
    for i in range(220):
        t=perf_counter();field.apply(i,st,.05);elapsed=1000*(perf_counter()-t)
        if i>=20:times.append(elapsed)
    bench.append(dict(vehicles=vehicles,stamps=len(st),cells_per_wheel=cells_per_wheel,iterations=len(times),median_ms=median(times),p95_ms=quantiles(times,n=20)[18],cells=len(field.cells),snapshot_bytes=len(field.snapshot().encode())))
# Additional random stateful trajectories with varying loads, moisture and loss of contact.
rng=random.Random(8221); count=0; max_balance=0.
for _ in range(100):
    c=Cell(depth=rng.uniform(.05,1))
    for i in range(100):
        c=replace(c,moisture=rng.random());old=c
        r=step(s,c,rng.uniform(0,400000),rng.uniform(1,12),rng.uniform(0,.3),slip_speed=rng.uniform(-2,2),contact=(rng.random()>.15))
        c=r.state;count+=1
        assert 0<=old.plastic<=c.plastic<=r.z<=c.depth
        assert 0<=r.pressure_pa and r.hard_pa>=0
        max_balance=max(max_balance,abs(c.plastic-c.reservoir-c.compressed))
        assert max_balance<1e-10
# convergence while deforming rather than just near equilibrium
transient=[]
for dt in (.1,.05,.025,.01,.005):
    r=load(30000,.5,dt=dt,T=.5);transient.append(dict(dt_s=dt,total_m=r.z,plastic_m=r.state.plastic))
report=dict(stress=dict(trajectories=100,steps=count,max_equivalent_height_balance_error_m=max_balance),transient=transient,scope='Synthetic arithmetic load-driven proxy, Python single process; no Chrono or Arma',python=platform.python_version(),curves=rows,history_samples=[r for r in history if r['t_s'] in (3.,5.,8.,9.,11.,12.)],convergence=convergence,benchmark=bench)
(ROOT/'results.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='curves'},indent=2));print('CURVE: 30 kPa', [x for x in rows if x['load_pa']==30000])
