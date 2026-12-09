import json, math, random, time, tempfile, statistics, tracemalloc, os
from pathlib import Path
from dataclasses import replace,asdict
from coupled_soil import Field, Wheel, PROFILES, Cell
from baseline import Field as OldField
from tile_store import Tiles
from energy import residual,ImpulseLedger

def main():
    tests=[];report={};rng=random.Random(60603)
    def ck(name,ok):
        assert ok,name;tests.append(name)
    def reject(fun,types=(ValueError,)):
        try:fun()
        except types:return True
        return False
    w=Wheel('a',.02,.02,.5,.32,2000,.6,1.56);dt=.02
    # Unchanged disjoint physics versus A.2 for 120 steps, two wheels, across tile seam.
    a=Field(PROFILES['firm'],capacity=2);b=OldField(PROFILES['firm']);err=0
    for i in range(120):
        p=replace(w,x=15.3+i*.012);q=replace(p,id='b',y=1.5)
        r,m=a.apply(i,[p,q],dt);old=b.apply(i,[p,q],dt)
        err=max(err,max(abs(getattr(x,k)-getattr(y,k)) for x,y in zip(r,old) for k in ('z','fz','fx','ty','power_loss')))
    ck('disjoint baseline regression',err<1e-6);report['baseline_max_abs_component_error']=err
    ck('disjoint physical state identical within rounding',max(abs(a.store.get(k).plastic-v.plastic) for k,v in b.cells.items())<1e-10)
    a.store.close()
    # Shared contact: exact coincident synthetic overlap and partial/oblique overlap,
    # intentionally abstract (real wheel geometry cannot occupy identical space).
    overlaps=[]
    for p in PROFILES:
        for shift,yaw,load in [(0.,0.,1000),(.1,0.,2000),(.16,.3,1000),(.25,0.,1500)]:
            f=Field(PROFILES[p],capacity=2);g=Field(PROFILES[p],capacity=1)
            u=replace(w,speed=0,omega=0,load=load);v=replace(u,id='b',x=u.x+shift,yaw=yaw)
            r,m=f.apply(0,[u,v],dt);r2,m2=g.apply(0,[v,u],dt)
            overlaps.append(dict(profile=p,shift=shift,yaw=yaw,load=load,shared=m['shared_cells'],z=[x.z for x in r],max_load_err=max(abs(x.fz-load) for x in r),cap_err_pa=m['max_capacity_error_pa']))
            ck(f'{p} overlap {shift} load/cap',m['shared_cells']>0 and max(abs(x.fz-load) for x in r)<load*1e-6 and m['max_capacity_error_pa']<1e-7)
            ck(f'{p} overlap {shift} order/cache invariant',r==r2 and f.store.digest()==g.store.digest())
            before=f.store.digest();ck(f'{p} overlap {shift} invalid load atomic',reject(lambda:f.apply(1,[replace(u,load=1e9),v],dt)) and f.store.digest()==before and f.tick==0)
            f.store.close();g.store.close()
    report['overlap_cases']=overlaps
    # Same contact moving pair with partial shared footprints, fresh path. 
    f=Field(PROFILES['firm'],capacity=2);g=Field(PROFILES['firm'],capacity=1);pair_rows=[]
    for i in range(80):
        u=replace(w,x=i*.012,load=1000);v=replace(u,id='b',x=u.x+.14)
        r,m=f.apply(i,[u,v],dt);rr,mm=g.apply(i,[v,u],dt)
        assert r==rr and m==mm
        pair_rows.append((r,m))
    ck('moving overlap deterministic',f.store.digest()==g.store.digest())
    ck('moving overlap load capacity',max(abs(r.fz-1000) for rs,m in pair_rows for r in rs)<.001 and max(m['max_capacity_error_pa'] for rs,m in pair_rows)<1e-7)
    ck('moving overlap exists',sum(m['shared_cells'] for rs,m in pair_rows)>0)
    report['moving_overlap']=dict(ticks=len(pair_rows),shared_cell_events=sum(m['shared_cells'] for rs,m in pair_rows),max_load_err_n=max(abs(r.fz-1000) for rs,m in pair_rows for r in rs))
    f.store.close();g.store.close()
    # Energy: same direction-reversal case as A.2. Raw diagnostic versus exported drag only.
    f=Field(PROFILES['firm'],capacity=2);p=replace(w,x=0,y=0)
    for i in range(101):f.apply(i,[replace(p,x=i*.012)],dt)
    x=1.2;stop=replace(p,x=x,speed=0,omega=0);f.apply(f.tick+1,[stop],dt)
    for i in range(25):f.apply(f.tick+1,[replace(stop,omega=2)],dt)
    raw=[];safe=[]
    for i in range(75):
        u=replace(p,x=x-i*.012,speed=-.6,omega=-1.56)
        rs,_=f.apply(f.tick+1,[u],dt);r=rs[0];raw.append(r.power_loss)
        # Uncalibrated conservative illustration: only already-resisting part of net Fx;
        # zero baseline in test, never export positive thrust or axial torque.
        req=max(0.,-r.fx*math.copysign(1,u.speed));safe.append(residual([req],0.,(u.speed,0.,0.),400.,dt))
    ck('raw return retained diagnostic',min(raw)<0 and f.ledger['raw_return_j']>0)
    ck('export never adds energy',max(v.work_j for v in safe)<=0)
    ck('signed raw work ledger',abs(f.ledger['raw_work_j']-(f.ledger['raw_return_j']-f.ledger['raw_loss_j']))<1e-7)
    report['reverse']=dict(raw_min_loss_w=min(raw),raw_return_j=f.ledger['raw_return_j'],raw_loss_j=f.ledger['raw_loss_j'],safe_total_removed_j=sum(v.removed_j for v in safe),safe_max_work_j=max(v.work_j for v in safe))
    f.store.close()
    # Exact impulse work: random 10,000 independent vector/mass/time/force cases.
    maxerr=0.;maxgain=0.;stops=0
    for i in range(10000):
        m=10**rng.uniform(1,5);v=tuple(rng.uniform(-25,25) for _ in range(3));t=10**rng.uniform(-3,0);d=[10**rng.uniform(-1,7) for _ in range(rng.randrange(1,9))];base=rng.uniform(0,1e4)
        q=residual(d,base,v,m,t);after=tuple(a+j/m for a,j in zip(v,q.impulse));old=.5*m*sum(a*a for a in v);new=.5*m*sum(a*a for a in after)
        maxerr=max(maxerr,abs((old-new)-q.removed_j));maxgain=max(maxgain,new-old)
        assert new<=old+1e-7*max(1,old) and sum(a*b for a,b in zip(v,after))>=-1e-8 and q.removed_j>=0
        stops+=math.hypot(*after)<1e-10
    ck('random energy 10000 cases',maxgain<=1e-8)
    ck('exact discrete work vs KE',maxerr<1e-6)
    ck('standing vehicle no linear impulse',residual([1e8],0,(0,0,0),1000,.02).impulse==(0,0,0))
    ck('subtract native baseline once',residual([100,200],350,(1,0,0),1000,.02).effective_n==0)
    ck('oversized force stops without reverse',residual([1e9],0,(1,0,0),1000,.02).remaining_ke_j==0)
    ck('invalid energy input rejected',reject(lambda:residual([-1],0,(1,0,0),1000,.02)))
    report['energy_random']=dict(n=10000,maximum_energy_gain_j=maxgain,max_work_error_j=maxerr,full_stop_cases=stops)
    # Measured synthetic rolling resistance exported through safety boundary.
    g=Field(PROFILES['firm']);adapter=ImpulseLedger();work=[]
    for i in range(100):
        r=g.apply(i,[replace(w,x=i*.012,omega=1.2)],dt)[0][0]
        q=adapter.dispatch('car',i,[max(0.,-r.fx)],0.,(.6,0.,0.),400.,dt)
        work.append(q.removed_j)
    ck('no-slip roll produces nonzero safe drag',sum(work)>0 and min(work)>=0)
    ck('duplicate impulse blocked',reject(lambda:adapter.dispatch('car',99,[100],0.,(.6,0,0),400.,dt)))
    ck('export ledger exact total',abs(adapter.receipts['car']['removed_j']-sum(work))<1e-9)
    report['rolling_safe_export']=dict(ticks=len(work),removed_j=sum(work),positive_drag_ticks=sum(x>0 for x in work),max_export_work_j=-min(work))
    g.store.close()
    # Unequal and three-way synthetic contact allocation, including infeasible aggregate.
    g=Field(PROFILES['firm']);a=replace(w,speed=0,omega=0,load=1200);b=replace(a,id='b',x=a.x+.08,load=1700);c=replace(a,id='c',x=a.x+.19,load=800)
    r,m=g.apply(0,[a,b,c],dt)
    ck('three unequal shared loads',m['shared_cells']>0 and max(abs(x.fz-y.load) for x,y in zip(r,(a,b,c)))<.002)
    report['three_wheel']=dict(shared_cells=m['shared_cells'],loads=[x.fz for x in r],max_capacity_error_pa=m['max_capacity_error_pa'])
    g.store.close()
    g=Field(PROFILES['wet']);a=replace(w,speed=0,omega=0);aa=g.prepare(a,dt);cap=g.pressure(aa,aa['zmax'])[0].sum()*g.dx**2;a=replace(a,load=.75*cap);b=replace(a,id='b');before=g.store.digest()
    ck('aggregate infeasible shared load fails atomically',reject(lambda:g.apply(0,[a,b],dt)) and g.store.digest()==before and g.tick==-1)
    g.store.close()

    # On-disk exact persistence, negative coordinates, transactional failure, reload during active contact.
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'state.sqlite';f=Field(PROFILES['wet'],path,capacity=1);g=Field(PROFILES['wet'],capacity=8)
        for i in range(65):
            u=replace(w,x=-.35+i*.012,y=15.97)
            r,_=f.apply(i,[u],dt);rr,_=g.apply(i,[u],dt);assert r==rr
        ck('negative tile and seam exact state',f.store.digest()==g.store.digest())
        before=f.store.digest();tick=f.tick
        ck('injected transaction rollback',reject(lambda:f.apply(tick+1,[replace(w,x=.5,y=15.97)],dt,inject_fail=True),(RuntimeError,)) and f.store.digest()==before and f.tick==tick)
        f.store.close();f=Field(PROFILES['wet'],path,capacity=1)
        ck('restart exact state incl contact/ledger',f.store.digest()==before and f.tick==tick)
        u=replace(w,x=-.35+65*.012,y=15.97);ck('restart exact continuation',f.apply(65,[u],dt)==g.apply(65,[u],dt) and f.store.digest()==g.store.digest())
        ck('LRU capacity held',len(f.store.cache)<=1 and f.store.evictions>0)
        f.store.close();g.store.close()
        ck('incompatible config rejected',reject(lambda:Field(PROFILES['firm'],path,capacity=1)))
        # 512 sparse tiles, exact per-cell state persisted. Compare cache at scale;
        # payload statistics exclude SQLite page overhead (separate file size recorded).
        path2=Path(d)/'scale.sqlite';t=Tiles(path2,PROFILES['wet'],capacity=8)
        st=t.state();N=512;cells_per=64;sample=Cell(.12,.13,25000.,.02)
        t0=time.perf_counter();tracemalloc.start()
        for i in range(N):
            ix=i-256;k=ix*t.n
            t.commit({(k+a,b):sample for a in range(8) for b in range(8)},st)
        sec=time.perf_counter()-t0;cur,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
        ck('512 tile cache bounded',t.stats()['tiles']==N and len(t.cache)<=8 and t.stats()['cached_cells']<=8*cells_per)
        ck('coarse exact mean and max',t.coarse((-256,0))[(0,0)]==dict(mean_m=.12,max_m=.12,coverage=1.))
        ck('evicted fine value exact',t.get((-256*t.n,0))==sample)
        h=t.digest();stats=t.stats();t.close();disk=path2.stat().st_size
        t=Tiles(path2,PROFILES['wet'],capacity=8);ck('512 tile restart checksum',h==t.digest())
        # Explicit corruption: test persisted checksum on read, not cached.
        with t.db:t.db.execute("UPDATE tiles SET sha='broken' WHERE x=-256 AND y=0")
        ck('corrupted tile rejected',reject(lambda:t.get((-256*t.n,0))))
        t.close()
        report['storage']=dict(**stats,fine_cells=N*cells_per,cache_capacity=8,coarse_spacing_m=.32,tile_m=16,fine_spacing_m=.04,db_bytes=disk,write_seconds=sec,python_tracemalloc_peak_bytes=peak)
        # Varied (non-identical) cells and hard decoded-cell cache budget.
        path3=Path(d)/'varied.sqlite';t=Tiles(path3,PROFILES['wet'],capacity=8,max_cached_cells=2500)
        st=t.state();N=16;cnt=0;peak_cache=0
        for i in range(N):
            k=i*t.n;cells={}
            for j in range(4096):
                v=.02+.15*rng.random();cells[k+j//64,j%64]=Cell(v,v+.002,10000+20000*rng.random(),rng.random())
            t.commit(cells,st);cnt+=len(cells);peak_cache=max(peak_cache,t.stats()['cached_cells'])
        ck('oversized tiles bypass bounded decoded cache',peak_cache<=2500 and t.stats()['tiles']==N)
        first=t.get((0,0));ck('large tile can reload exact cell',first.plastic>0 and t.stats()['cached_cells']<=2500)
        var=t.stats();t.close();report['varied_storage']=dict(**var,fine_cells=cnt,peak_cached_cells=peak_cache,db_bytes=path3.stat().st_size)

    report['tests']=tests;report['status']='SCOPED_OFFLINE_PASS';Path(__file__).with_name('results.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
