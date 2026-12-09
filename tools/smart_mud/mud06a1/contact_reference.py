"""MUD06A.1a: independent quasi-static rigid cylindrical wheel benchmark.
NOT Chrono runtime, NOT an Arma vehicle. SI units; illustrative soil parameters.
Reference: integrated local Bekker pressure over a circular footprint with
SCM-inspired effective inverse width 1/b+1/L. No dynamic tire, no rut history
in reference, no drawbar/rolling resistance claim. Requires NumPy and SciPy.
"""
from pathlib import Path
import sys, json, csv, math, hashlib
from dataclasses import replace
import numpy as np
from scipy.special import beta
from scipy.optimize import brentq
from numpy.polynomial.legendre import leggauss

HERE=Path(__file__).resolve().parent
BASELINE=HERE/'baseline'
if not (BASELINE/'soil_core.py').is_file(): BASELINE=HERE.parent/'mud06a0'
PIN='cb31599ed84157c0155e8dabc6ace5750aeeecfbf079537c34d43a5b93e36275'
if hashlib.sha256((BASELINE/'soil_core.py').read_bytes()).hexdigest()!=PIN: raise RuntimeError('baseline SHA256 mismatch')
sys.path.insert(0,str(BASELINE))
from soil_core import Soil,Cell,step

G,W=leggauss(128)
PROFILES={'firm':(2000.,800000.,1.0,1500.,30.,.015),
          'wet':(1500.,250000.,1.1,1000.,20.,.03),
          'soft':(700.,120000.,1.3,500.,12.,.05)}
WHEELS=[(.35,.22),(.50,.32),(.65,.45)]
LOADS=[1000.,4000.,10000.,20000.]

def geometry(R,z):
    a=math.sqrt(z*(2*R-z));return 2*a

def shape(u,t):
    return (1-t*t)*(2-u)/(np.sqrt(1-u*(2-u)*t*t)+1-u)

def alpha_ref(u,n):
    return float(np.dot(W,shape(u,G)**n)/2)

def alpha_parabola(n):return .5*float(beta(.5,n+1))

def coeff(R,b,z,soil):
    kc,kp,n,*_=soil;L=geometry(R,z);return kc*(1/b+1/L)+kp

def force(R,b,z,soil,kind='reference',c=0.):
    if z<=0:return 0.
    n=soil[2];u=z/R;L=geometry(R,z)
    alpha={'reference':lambda:alpha_ref(u,n),'flat':lambda:1.,'parabola':lambda:alpha_parabola(n),'calibrated':lambda:alpha_parabola(n)*(1+c*u)}[kind]()
    return b*L*coeff(R,b,z,soil)*z**n*alpha

def root(R,b,F,soil,kind='reference',c=0.):
    limit=.7*R
    if force(R,b,limit,soil,kind,c)<F:return None
    return brentq(lambda z:force(R,b,z,soil,kind,c)-F,1e-10,limit,xtol=1e-13)

def shear(R,b,z,soil,q):
    """Prescribed tangential displacement exposure j=q*(x+a); q=|vrel|/V.
    Capacity integral, NOT actual drawbar pull. Uniform slip and virgin soil."""
    kc,kp,n,cohesion,phi,K=soil;L=geometry(R,z);p=coeff(R,b,z,soil)*z**n*shape(z/R,G)**n
    cap=(cohesion+p*math.tan(math.radians(phi)))*(-np.expm1(-abs(q)*(G+1)*L/2/K))
    ref=float(np.dot(W,cap)*b*L/2)
    avg=force(R,b,z,soil)/(b*L)
    center=b*L*(cohesion+avg*math.tan(math.radians(phi)))*(-math.expm1(-abs(q)*L/2/K))
    return ref,center

def mesh_force(R,b,z,soil,delta,phase):
    # Strip quadrature along travel, exact transverse width; not a 2D grid benchmark.
    L=geometry(R,z);a=L/2
    x=(np.arange(math.floor(-a/delta)-1,math.ceil(a/delta)+2)+phase)*delta
    x=x[np.abs(x)<a]
    return float(b*delta*coeff(R,b,z,soil)*z**soil[2]*np.sum(shape(z/R,x/a)**soil[2]))

def main():
    # Fit a single geometry correction on a separate synthetic training grid,
    # not wheel force data or holdout loads. No claim of real soil calibration.
    train=[(u,n) for u in [.05,.15,.25,.35,.45,.55,.65] for n in [.8,1.2,1.6]]
    xs=np.array([u for u,n in train]);ys=np.array([alpha_ref(u,n)/alpha_parabola(n)-1 for u,n in train]);c=float(xs@ys/(xs@xs))
    rows=[];skips=[];mesh=[];shears=[]
    for name,p in PROFILES.items():
      for R,b in WHEELS:
       for F in LOADS:
        z=root(R,b,F,p)
        if z is None:
            skips.append(dict(soil=name,R=R,width=b,load_n=F,reason='outside z/R<=0.7 reference domain'));continue
        zz={k:root(R,b,F,p,k,c) for k in ['flat','parabola','calibrated']}
        L=geometry(R,z);kc,kp,n,coh,phi,K=p
        # Actual baseline code: use exact reference footprint as a controlled input.
        # Correct the pressure envelope by the geometry-only alpha approximation.
        alpha=alpha_parabola(n)*(1+c*z/R)
        soil=Soil(kc=kc*alpha,kphi=kp*alpha,n=n,ke=1e8,damping=0,cohesion=coh,phi_deg=phi,shear_k=K,relax_s=.25,wet_softening=0,compaction_gain=0)
        state=Cell(depth=1.,moisture=0)
        for _ in range(120):
            r=step(soil,state,F/(b*L),1/b+1/L,.05);state=r.state
        fixed=(F/(b*L)/((kc*(1/b+1/L)+kp)*alpha))**(1/n)
        assert abs(r.z-fixed)<1e-8
        row=dict(soil=name,R=R,width=b,load_n=F,reference_z_m=z,footprint_m=L,reference_force_n=force(R,b,z,p),kernel_at_reference_footprint_z_m=r.z)
        for k,v in zz.items():row[k+'_z_m']=v;row[k+'_error_pct']=None if v is None else 100*(v/z-1)
        rows.append(row)
        for d in [.25,.10,.05,.025,.0125]:
            for phase in [0,.25,.5,.75]:
                fm=mesh_force(R,b,z,p,d,phase);mesh.append(dict(soil=name,R=R,width=b,load_n=F,step_m=d,phase=phase,force_n=fm,error_pct=100*(fm/F-1)))
        for q in [0,.1,.3,.6,-.3]:
            a,m=shear(R,b,z,p,q);assert a>=0 and m>=0 and (q!=0 or a==m==0)
            shears.append(dict(soil=name,R=R,width=b,load_n=F,q=q,integrated_capacity_n=a,midpoint_capacity_n=m,error_pct=None if a==0 else 100*(m/a-1)))
    def errors(seq,key):
        a=np.array([abs(r[key]) for r in seq if r[key] is not None]);return dict(n=len(a),mean_abs_pct=float(a.mean()),p95_abs_pct=float(np.percentile(a,95)),max_abs_pct=float(a.max()))
    summary=dict(status='PARTIAL_INDEPENDENT_CONTACT_REFERENCE_PASS__NATIVE_CHRONO_NOT_RUN',training_points=len(train),geometry_fit_c=c,reference_cases=len(rows),out_of_domain=len(skips),baseline_hash=hashlib.sha256((BASELINE/'soil_core.py').read_bytes()).hexdigest(),errors={k:errors(rows,k+'_error_pct') for k in ['flat','parabola','calibrated']},fixed_footprint_kernel_error=errors([dict(e=100*(r['kernel_at_reference_footprint_z_m']/r['reference_z_m']-1)) for r in rows],'e'),mesh={str(d):errors([r for r in mesh if r['step_m']==d],'error_pct') for d in [.25,.10,.05,.025,.0125]},shear_midpoint=errors(shears,'error_pct'),max_reference_force_residual_n=max(abs(r['reference_force_n']-r['load_n']) for r in rows),limits=['not Chrono executable','not dynamic rolling; no tire deflection, traction torque, drawbar pull, rut history in reference','illustrative coefficients; fit is geometry correction only','mesh comparison is 1D strip integration, not full 2D contact'])
    assert summary['max_reference_force_residual_n']<1e-5
    assert summary['errors']['calibrated']['max_abs_pct']<5
    assert summary['errors']['calibrated']['mean_abs_pct']<summary['errors']['flat']['mean_abs_pct']
    assert summary['mesh']['0.025']['mean_abs_pct']<summary['mesh']['0.25']['mean_abs_pct']
    out=Path(__file__).parent
    for name,data in [('wheel_cases',rows),('excluded_cases',skips),('mesh_cases',mesh),('shear_cases',shears)]:
        with (out/(name+'.csv')).open('w',newline='') as f:
            wr=csv.DictWriter(f,fieldnames=data[0].keys());wr.writeheader();wr.writerows(data)
    (out/'results.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
