"""Direct actual MUD06A.0 kernel comparison against native R2 mesh force.
Input native_r2_results.json from recorded GitHub run. Offline load inversion,
not a dynamic rig. Baseline pinned in contact_reference.py.
"""
import json,sys,statistics,math
from pathlib import Path
here=Path(__file__).resolve().parent
for p in (here.parent/'mud06a1',here):
 if (p/'contact_reference.py').exists(): sys.path.insert(0,str(p));break
from contact_reference import root,geometry,alpha_parabola,PROFILES,Soil,Cell,step
R,B=.5,.32
C=.14137309927529118

def compare(data):
 rows=[]
 for r in data['cases']:
  if r['kind']!='mesh':continue
  profile=r['profile'];soil=PROFILES[profile];kc,kp,n,coh,phi,K=soil
  for phase,F in [('initial',r['first_n']),('hold20',r['last_n'])]:
   for name in ('flat','calibrated'):
    z=root(R,B,F,soil,name,C)
    if z is None: raise ValueError('outside domain')
    L=geometry(R,z);alpha=1 if name=='flat' else alpha_parabola(n)*(1+C*z/R)
    m=Soil(kc=kc*alpha,kphi=kp*alpha,n=n,ke=1e8,damping=0,cohesion=coh,phi_deg=phi,shear_k=K,relax_s=.25,wet_softening=0,compaction_gain=0)
    s=Cell(depth=1.,moisture=0)
    for _ in range(120):
      a=step(m,s,F/(B*L),1/B+1/L,.05);s=a.state
    assert abs(a.z-z)<1e-8
    rows.append(dict(profile=profile,phase=phase,model=name,native_force_n=F,native_prescribed_depth_m=r['depth_m'],kernel_depth_m=a.z,error_pct=100*(a.z/r['depth_m']-1)))
 groups=[]
 for phase in ('initial','hold20'):
  for name in ('flat','calibrated'):
   x=[abs(r['error_pct']) for r in rows if r['phase']==phase and r['model']==name]
   groups.append(dict(phase=phase,model=name,n=len(x),mean_abs_pct=statistics.mean(x),max_abs_pct=max(x)))
 return dict(scope='actual MUD06A.0 load-driven kernel, with geometry imposed self-consistently by numerical inversion; not rolling or physical parameter fitting',groups=groups,cases=rows)
if __name__=='__main__':
 data=json.loads(Path(sys.argv[1]).read_text());print(json.dumps(compare(data),indent=2))
