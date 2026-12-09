import json,math,statistics as st,time,random
from dataclasses import replace,asdict
from pathlib import Path
from unified_soil import *

def travel(f,w,distance,dt=.02, start=0, stop=False):
    n=math.ceil(distance/abs(w.speed)/dt); rows=[]
    for i in range(n):
        ww=replace(w,x=w.x+w.speed*dt*i*math.cos(w.yaw),y=w.y+w.speed*dt*i*math.sin(w.yaw))
        r=f.apply(f.tick+1,[ww],dt)[0];rows.append(r)
    return rows[n//2:]
def mean(rs,k):return st.mean(getattr(r,k) for r in rs)
def test():
    tests=[]
    def ck(name,ok):
        assert ok,name;tests.append(name)
    f=Field(PROFILES['wet']);w=Wheel('a',.02,.02,.5,.32,2000,0,0)
    a=f.apply(0,[w],.02)[0];p0=f.digest();b=f.apply(1,[w],.02)[0]
    ck('stationary load',abs(a.fz-w.load)<1e-5)
    ck('stationary repeated depth',abs(a.z-b.z)<1e-10)
    ck('stationary zero horizontal power',b.fx==0 and b.power_loss==0)
    saved=f.snapshot();g=Field.restore(saved);ck('snapshot roundtrip',g.snapshot()==saved)
    unload=f.apply(2,[replace(w,load=0)],.02)[0];ck('unload preserves plastic',unload.contact_cells==0 and f.cells==g.cells)
    a=f.apply(3,[w],.02)[0];ck('reload same depth',abs(a.z-b.z)<1e-10)
    old=f.digest()
    try:f.apply(4,[w,replace(w,id='b')],.02);raise AssertionError('overlap not rejected')
    except ValueError:pass
    ck('overlap atomic reject',f.digest()==old)
    try:f.apply(3,[w],.02);raise AssertionError('stale not rejected')
    except ValueError:pass
    ck('stale tick atomic reject',f.digest()==old)
    try:f.apply(4,[replace(w,load=1e9)],.02);raise AssertionError('domain not rejected')
    except ValueError:pass
    ck('excess load atomic reject',f.digest()==old)
    try:f.apply(4,[replace(w,speed=10)],.02);raise AssertionError('substep not rejected')
    except ValueError:pass
    ck('oversized step atomic reject',f.digest()==old)
    z=Field(replace(PROFILES['wet'],depth=0));r=z.apply(0,[w],.02)[0];ck('hard ground no mud',r.status=='NO_SOFT_CONTACT' and not z.cells)
    a=Field(PROFILES['firm']);b=Field(PROFILES['firm']);ww=replace(w,y=2,id='b')
    ra=a.apply(0,[w,ww],.02);rb=b.apply(0,[ww,w],.02);ck('two actors order deterministic',a.digest()==b.digest() and ra==rb)
    ck('two actors independent load',all(abs(r.fz-2000)<1e-5 for r in ra))
    # Mirrored grid around zero, forward/reverse same nominal slip.
    a=Field(PROFILES['wet']);b=Field(PROFILES['wet']);w=replace(w,x=0,y=0,speed=.6,omega=1.56)
    rs=travel(a,w,1.5);rr=travel(b,replace(w,speed=-.6,omega=-1.56),1.5)
    ck('reverse depth symmetry',abs(mean(rs,'z')-mean(rr,'z'))<1e-10)
    ck('reverse force symmetry',abs(mean(rs,'fx')+mean(rr,'fx'))<1e-6)
    ck('reverse torque symmetry',abs(mean(rs,'ty')+mean(rr,'ty'))<1e-6)
    ck('reverse power symmetry',abs(mean(rs,'power_loss')-mean(rr,'power_loss'))<1e-6)
    # stop/restart on retained field, then a different wheel same track.
    end=replace(w,x=1.5,speed=0,omega=0);before=a.rut(.4,1,-.08,.08)
    hold=[a.apply(a.tick+1,[end],.02)[0] for _ in range(20)]
    ck('stop finite and zero power',all(math.isfinite(r.z) and r.power_loss==0 for r in hold))
    ck('stop depth stable',max(r.z for r in hold)-min(r.z for r in hold)<1e-10)
    rr2=travel(a,replace(w,id='vehicle2'),1.5);after=a.rut(.4,1,-.08,.08)
    ck('second actor retains rut',after>=before-1e-12 and before>0)
    ck('bounded shared history',all(0<=c.plastic<=c.peak<=a.soil.depth+1e-10 for c in a.cells.values()))
    ck('resume from snapshot',Field.restore(a.snapshot()).digest()==a.digest())
    return tests,dict(first_rut_m=before,second_rut_m=after,first_mean_z=mean(rs,'z'),second_mean_z=mean(rr2,'z'),second_mean_fx=mean(rr2,'fx'),first_mean_fx=mean(rs,'fx'),stop_depth=hold[-1].z,reverse_mean_fx=mean(rr,'fx'))

def main():
    t=time.perf_counter();tests,history=test();rows=[];excluded=[]
    for p,s in PROFILES.items():
        for R,B in [(.35,.22),(.5,.32),(.65,.45)]:
            for F in [1000,2000,4000]:
                for v in [.3,.6,1.2]:
                    for q in [0,.3]:
                        f=Field(s);dt=min(.02,.019/v);w=Wheel('a',0,0,R,B,F,v,v*(1+q)/R)
                        try:rs=travel(f,w,1.2,dt)
                        except ValueError as e:
                            if str(e)!='outside soft-layer domain':raise
                            excluded.append(dict(profile=p,R=R,B=B,F=F,v=v,q=q,reason=str(e)));continue
                        r=dict(profile=p,R=R,B=B,F=F,v=v,q=q,depth_m=mean(rs,'z'),fx_n=mean(rs,'fx'),ty_nm=mean(rs,'ty'),loss_w=mean(rs,'power_loss'),rut_m=f.rut(.25,.65,-B/4,B/4),max_load_error_n=max(abs(x.fz-F) for x in rs))
                        assert r['max_load_error_n']<.001 and r['rut_m']>0 and all(math.isfinite(x) for x in [r['depth_m'],r['fx_n'],r['ty_nm'],r['loss_w']]);rows.append(r)
    out=dict(tests=tests,history=history,cases=rows,excluded=excluded,elapsed_s=time.perf_counter()-t,max_load_error_n=max(r['max_load_error_n'] for r in rows))
    Path(__file__).with_name('results.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('cases','excluded')},indent=2));print('cases',len(rows),'excluded',len(excluded))
if __name__=='__main__':main()
