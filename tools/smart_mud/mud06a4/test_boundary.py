from arma_boundary import Boundary,Sample
from dataclasses import replace
import math,random,json
from pathlib import Path

def main():
 b=Boundary();b.authorize('car','server',1)
 s=Sample('car','server',1,0,0.,.05,1500.,(3.,0.,.3),(0.,0.,1.),True,100.,'MEASURED','CALIBRATED')
 checks=[]
 def ck(name,ok):assert ok,name;checks.append(name)
 for name,change,status in [('owner',{'owner':'client'},'OWNER_MISMATCH'),('no contact',{'contact_confirmed':False},'NO_CONTACT'),('unknown baseline',{'baseline_n':None},'UNCALIBRATED'),('estimated baseline',{'baseline_quality':'ESTIMATED'},'UNCALIBRATED'),('unfitted drag',{'drag_quality':'PROXY'},'UNCALIBRATED'),('stale',{'age_s':.06},'TIMING'),('oversized dt',{'dt_s':.2},'TIMING'),('zero mass',{'mass_kg':0},'INVALID'),('nan',{'velocity':(float('nan'),0,0)},'INVALID'),('bad normal',{'normal':(0,0,0)},'INVALID_NORMAL')]:
  ck(name,b.prepare(replace(s,**change),[1000]).status==status)
 d=b.prepare(s,[1000]);ck('nonzero drag',d.status=='READY' and d.work_j<0);ck('one receipt',b.prepare(s,[1000]).status=='DUPLICATE_OR_STALE')
 ck('single baseline subtraction',b.prepare(replace(s,tick=1),[40,50]).status=='ZERO')
 ck('zero tangent speed',b.prepare(replace(s,tick=2,velocity=(0,0,3)),[1000]).status=='ZERO')
 b.authorize('car','client',2);ck('old owner epoch',b.prepare(replace(s,tick=3),[1000]).status=='OWNER_MISMATCH')
 ck('new epoch valid',b.prepare(replace(s,owner='client',epoch=2),[1000]).status=='READY')
 rng=random.Random(60604);maxgain=0.;maxnormal=0.;maxerr=0.;maxacc=0.;stops=0
 for i in range(5000):
  n=[rng.uniform(-1,1) for _ in range(3)];nl=math.hypot(*n);n=tuple(x/nl for x in n);v=tuple(rng.uniform(-15,15) for _ in range(3));m=rng.uniform(100,30000);dt=rng.uniform(.001,.1)
  ss=replace(s,owner='client',epoch=2,tick=i+1,velocity=v,normal=n,mass_kg=m,dt_s=dt,baseline_n=rng.uniform(0,10000));d=b.prepare(ss,[rng.uniform(0,1e6)])
  assert d.status in ('READY','ZERO')
  after=tuple(x+j/m for x,j in zip(v,d.impulse));delta=.5*m*(sum(x*x for x in after)-sum(x*x for x in v));maxgain=max(maxgain,delta);maxnormal=max(maxnormal,abs(sum(x*j for x,j in zip(n,d.impulse))));maxerr=max(maxerr,abs(delta-d.work_j));maxacc=max(maxacc,math.hypot(*d.impulse)/(m*dt))
  assert delta<=1e-7 and d.work_j<=0
 ck('random slope energy',maxgain<=1e-7);ck('tangent only',maxnormal<1e-8);ck('analytic discrete work',maxerr<1e-6);ck('configured acceleration bound',maxacc<=1.+1e-12)
 out=dict(tests=checks,passed=len(checks),random_cases=5000,max_ke_gain_j=maxgain,max_normal_impulse_ns=maxnormal,max_work_error_j=maxerr,max_accel_m_s2=maxacc,scope='offline planning only; no native baseline/calibration or CarX application')
 Path(__file__).with_name('boundary_results.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
