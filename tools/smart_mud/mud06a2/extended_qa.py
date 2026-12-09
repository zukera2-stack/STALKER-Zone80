"""Extended dynamic regression; separate from initial 22 tests."""
from unified_soil import *
from run_qa import travel,mean
from dataclasses import replace
from pathlib import Path
import statistics as st

def main():
    tests=[]
    def ck(name,ok):assert ok,name;tests.append(name)
    f=Field(PROFILES['wet']);w=Wheel('lead',0,0,.5,.32,2000,.6,1.56);g=Field(PROFILES['wet']);dt=.02
    rows=[];reverse_order=True
    for i in range(250):
        x=i*dt*.6;a=replace(w,x=x);b=replace(a,id='follow',x=x-1.5)
        r=f.apply(i,[a,b],dt);r2=g.apply(i,[b,a],dt)
        if r!=r2:reverse_order=False
        rows.append(r)
    ck('moving convoy deterministic batch order',reverse_order and f.digest()==g.digest())
    ck('moving convoy each wheel load',max(abs(r.fz-2000) for batch in rows for r in batch)<1e-5)
    tail={w.id:w for w in rows[-1]};ck('convoy shared track',tail['follow'].z>tail['lead'].z)
    ck('persistent history volume bounded',all(0<=c.plastic<=c.peak<=f.soil.depth+1e-10 for c in f.cells.values()))
    # Hold, spin, reverse on SAME field (no teleport). Prescribed motion.
    a=Field(PROFILES['firm']);p=replace(w,id='a',speed=.6,omega=1.56)
    for i in range(101):a.apply(i,[replace(p,x=i*.012)],dt)
    x=1.2;stop=replace(p,x=x,speed=0,omega=0);r0=a.apply(a.tick+1,[stop],dt)[0]
    spin=[a.apply(a.tick+1,[replace(stop,omega=2)],dt)[0] for _ in range(25)]
    ck('stationary spin dissipates',all(r.power_loss>0 and r.fx>0 and r.ty<0 for r in spin))
    ck('spin normal depth stable',max(abs(r.z-r0.z) for r in spin)<1e-10)
    rr=[]
    for i in range(75):rr.append(a.apply(a.tick+1,[replace(p,x=x-i*.012,speed=-.6,omega=-1.56)],dt)[0])
    ck('reverse on existing rut finite',all(math.isfinite(r.z) and r.z<=.35 and abs(r.fz-2000)<1e-5 for r in rr))
    # Roundtrip during a moving contact, exact continuation
    g=Field.restore(a.snapshot());nextw=replace(p,x=x-75*.012,speed=-.6,omega=-1.56)
    ck('roundtrip preserves live shear contact',a.apply(a.tick+1,[nextw],dt)==g.apply(g.tick+1,[nextw],dt) and a.digest()==g.digest())
    convergence=[]
    for p in PROFILES:
        for dx,dt in [(.04,.02),(.02,.01),(.04,.01)]:
            f=Field(PROFILES[p],dx);rs=travel(f,w,1.8,dt);convergence.append(dict(profile=p,dx=dx,dt=dt,z=mean(rs,'z'),fx=mean(rs,'fx'),loss=mean(rs,'power_loss')))
    pairs=[]
    for i,j in [(0,1),(0,2),(3,4),(3,5)]:
        a,b=convergence[i],convergence[j];pairs.append(dict(profile=a['profile'],dx=b['dx'],dt=b['dt'],errors_pct={k:100*(b[k]/a[k]-1) for k in ('z','fx','loss')}))
    ck('local convergence within 10 percent',max(abs(v) for p in pairs for v in p['errors_pct'].values())<10)
    result=dict(tests=tests,convoy={k:asdict(v) for k,v in tail.items()},convoy_ticks=len(rows),convergence=convergence,pairs=pairs,reverse_same_track=dict(mean_z=mean(rr,'z'),mean_fx=mean(rr,'fx'),min_power=min(r.power_loss for r in rr)))
    Path(__file__).with_name('extended_results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
