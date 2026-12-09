"""MUD06A.1c: native SCM rolling mesh, externally controlled vertical load.
Chrono computes all terrain contacts and deformation. Co-simulation: prescribed
x and rotation, damped vertical force-feedback controller (not ChTireTestRig).
No synthetic replacement of forces. All profiles are illustrative, not field data.
"""
import json, math, statistics as st, tempfile
from pathlib import Path
import pychrono as ch
import pychrono.vehicle as veh
from native_chrono_r2 import mesh_obj
from native_chrono_probe import R,B,PROFILES,measured,vec
from contact_reference import root

def clamp(x,a,b):return max(a,min(b,x))
def avg(seq,k):return st.mean(r[k] for r in seq)
def run(path,profile,load,slip,delta=.04,dt=.002):
    kc,kp,n,c,phi,K=PROFILES[profile]
    sys=ch.ChSystemSMC()
    sys.SetCollisionSystemType(ch.ChCollisionSystem.Type_BULLET)
    sys.SetGravitationalAcceleration(ch.ChVector3d(0,0,0))
    mat=ch.ChContactMaterialSMC()
    wheel=ch.ChBodyEasyMesh(str(path),1000,False,False,True,mat,0.)
    wheel.SetMass(load/9.81)
    wheel.SetInertiaXX(ch.ChVector3d(10,10,10))
    wheel.SetFixed(False);sys.AddBody(wheel)
    soil=veh.SCMTerrain(sys,False)
    soil.SetSoilParameters(kp,kc,n,c,phi,K,1e8,0.)
    soil.EnableBulldozing(False);soil.SetCosimulationMode(True)
    soil.SetTestHeight(.1);soil.Initialize(8.,3.,delta)
    soil.AddActiveDomain(wheel,ch.ChVector3d(0,0,0),ch.ChVector3d(1.3,.6,1.3))
    v=.6; om=v*(1+slip)/R
    z=root(R,B,load,PROFILES[profile])
    if z is None:raise ValueError("load outside independent depth domain")
    x=-2.;h=R-z;angle=0.;vz=0.;filt=load
    settle=2.;roll=3.;steps=round((settle+roll)/dt)
    rows=[];clamped=0;bad=0; samples=[]
    for i in range(steps):
        t=i*dt
        rolling=t>=settle
        vx=v if rolling else 0.
        w=om if rolling else 0.
        wheel.SetPos(ch.ChVector3d(x,0,h))
        wheel.SetRot(ch.QuatFromAngleY(angle))
        wheel.SetPosDt(ch.ChVector3d(vx,0,vz))
        wheel.SetAngVelParent(ch.ChVector3d(0,w,0))
        # Free body with no native SCM load application: state is imposed at
        # beginning of each step. Read native forces, then use vertical feedback.
        sys.DoStepDynamics(dt)
        f,m=measured(soil,wheel)
        u=vec(wheel.GetPosDt());omega=vec(wheel.GetAngVelParent())
        if not all(map(math.isfinite,f+m+u+omega+[h])):raise ValueError("nonfinite")
        if abs(u[0]-vx)>1e-6 or abs(omega[1]-w)>1e-6:raise RuntimeError("kinematics not preserved")
        hits=int(soil.GetNumRayHits())
        if hits<1:bad+=1
        # Controller mobility and 20ms filter reduce ray noise. Positive vz
        # lifts the wheel when Fz exceeds target. Not a suspension simulation.
        filt+=(1-math.exp(-dt/.02))*(f[2]-filt)
        vz=clamp((filt-load)/18000.,-.25,.25)
        hnext=clamp(h+dt*vz,R-.42,R-.001)
        if hnext!=h+dt*vz:clamped+=1
        if rolling:
            loss=-(f[0]*vx+m[1]*w)
            if t>=settle+1.5:
                rows.append(dict(t=t,x=x,z=R-h,fx=f[0],fz=f[2],fy=f[1],ty=m[1],power_loss_w=loss,hits=hits,slip=(R*omega[1]-u[0])/u[0]))
        if i%max(1,round(.25/dt))==0:
            samples.append(dict(t=t,x=x,z=R-h,fx=f[0],fz=f[2],ty=m[1],hits=hits))
        h=hnext;x+=dt*vx;angle+=dt*w
    # Retained soil node heights/physical plastic memory on traversed centerline
    # behind current footprint, excluding initial stationary settling location.
    rut=[]
    for j in range(15):
        xx=-1.35+.04*j
        p=ch.ChVector3d(xx,0,0)
        ni=soil.GetNodeInfo(p)
        rut.append(dict(x=xx,height_m=float(soil.GetHeight(p)),plastic_m=float(ni.sinkage_plastic)))
    fz=avg(rows,"fz")
    a=dict(profile=profile,load_n=load,slip_cmd=slip,grid_m=delta,dt_s=dt,samples=len(rows),fz_n=fz,load_error_pct=100*(fz/load-1),fz_std_n=st.pstdev(r["fz"] for r in rows),fx_n=avg(rows,"fx"),fy_n=avg(rows,"fy"),ty_nm=avg(rows,"ty"),depth_m=avg(rows,"z"),power_loss_w=avg(rows,"power_loss_w"),slip_measured=avg(rows,"slip"),hits_mean=avg(rows,"hits"),rut_mean_m=-st.mean(r["height_m"] for r in rut),rut_plastic_mean_m=st.mean(r["plastic_m"] for r in rut),clamp_steps=clamped,no_hit_steps=bad,trace=samples,rut=rut)
    a["accepted"]=abs(a["load_error_pct"])<=10 and clamped==0 and bad==0 and abs(a["slip_measured"]-slip)<1e-6 and a["rut_plastic_mean_m"]>0
    print("Z80_ROLL_CASE "+json.dumps(a,sort_keys=True),flush=True)
    return a
def main():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/"wheel.obj";mesh_obj(path)
        cases=[(p,2000.,s,.04,.002) for p in ("firm","wet") for s in (0.,.3,.6)]
        cases += [(p,2000.,.3,.02,.002) for p in ("firm","wet")]
        cases += [("wet",2000.,.3,.04,.001),("wet",4000.,.3,.04,.002)]
        rows=[run(path,*a) for a in cases]
    print("Z80_ROLL_SUMMARY "+json.dumps(dict(cases=len(rows),accepted=sum(r["accepted"] for r in rows),scope="native SCM co-sim mesh, prescribed motion and external load controller, no bulldozing"),sort_keys=True),flush=True)
if __name__=="__main__":main()
