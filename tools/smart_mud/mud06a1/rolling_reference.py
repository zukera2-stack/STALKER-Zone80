"""Independent steady one-dimensional SCM-inspired rolling strip model.
Prescribed rigid wheel trajectory, fresh homogeneous soil, rate-independent
Bekker loading, elastic unloading, scalar shear history. Not Chrono itself.
No soil calibration; integrate native-matched synthetic coefficients only.
"""
import math, json, sys
from pathlib import Path
import numpy as np
from scipy.integrate import cumulative_trapezoid, trapezoid
from scipy.optimize import brentq
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'mud06a1'))
from contact_reference import PROFILES,root
R,B=.5,.32

def calc(z,slip,profile,ke=1e8,N=8193,v=.6):
    kc,kp,n,c,phi,K=PROFILES[profile]
    a=math.sqrt(z*(2*R-z));L=2*a
    x=np.linspace(a,-a,N);u=-x
    r=np.sqrt(R*R-x*x);penetration=np.maximum(0,z-R+r)
    E=kc*(1/B+1/L)+kp
    pb=E*penetration**n
    zp=np.maximum(0,z-E*z**n/ke)
    p=np.where(x>=0,pb,np.maximum(0,ke*(penetration-zp)))
    vrel=v-v*(1+slip)*r/R
    j=cumulative_trapezoid(abs(vrel)/v,u,initial=0.)
    tau=np.where(p>0,(c+p*math.tan(math.radians(phi)))*(-np.expm1(-j/K)),0.)
    fx_density=-np.sign(vrel)*tau
    Fz=B*trapezoid(p,u);Fx=B*trapezoid(fx_density,u)
    Ty=B*trapezoid(-r*fx_density-x*p,u)
    return dict(depth_m=z,Fz_n=float(Fz),Fx_n=float(Fx),Ty_nm=float(Ty),power_loss_w=float(-(Fx*v+Ty*v*(1+slip)/R)),rut_plastic_m=zp)

def solve(load,slip,profile,**kw):
    a=brentq(lambda z:calc(z,slip,profile,**kw)['Fz_n']-load,1e-8,.7*R,xtol=1e-11)
    return calc(a,slip,profile,**kw)
if __name__=='__main__':
    rows=[]
    for p in ['firm','wet']:
        for s in [0,.3,.6]:
            v=solve(2000.,s,p);fine=solve(2000.,s,p,N=16385)
            assert abs(v['Fz_n']-2000)<.001 and abs(v['depth_m']-fine['depth_m'])<1e-5
            assert v['power_loss_w']>=0
            rows.append(dict(profile=p,load_n=2000.,slip=s,static_depth_m=root(R,B,2000.,PROFILES[p]),**v))
    v=solve(4000.,.3,'wet');rows.append(dict(profile='wet',load_n=4000.,slip=.3,static_depth_m=root(R,B,4000.,PROFILES['wet']),**v))
    print(json.dumps(rows,indent=2))
