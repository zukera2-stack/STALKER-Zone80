"""MUD06A.4 native repeated-track/reverse and release audit.
Uses prior native mesh, pinned PyChrono and co-simulation feedback.
Not a freely suspended wheel; energies are boundary work, not a closed soil budget.
"""
import json,math,statistics as st,tempfile,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"mud06a1"))
from native_chrono_r2 import mesh_obj
from native_chrono_probe import R,B,PROFILES,vec
from native_chrono_rolling import clamp
from contact_reference import root
import pychrono as ch
import pychrono.vehicle as veh

def mean(a,k):return st.mean(r[k] for r in a)
def run(path,profile,slip,delta=.04,dt=.002):
    load=2000.;kc,kp,n,c,phi,K=PROFILES[profile]
    system=ch.ChSystemSMC();system.SetCollisionSystemType(ch.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(ch.ChVector3d(0,0,0))
    mat=ch.ChContactMaterialSMC()
    wheel=ch.ChBodyEasyMesh(str(path),1000,False,False,True,mat,0.)
    wheel.SetMass(load/9.81);wheel.SetInertiaXX(ch.ChVector3d(10,10,10));wheel.SetFixed(False);system.AddBody(wheel)
    soil=veh.SCMTerrain(system,False);soil.SetSoilParameters(kp,kc,n,c,phi,K,1e8,0.)
    soil.EnableBulldozing(False);soil.SetCosimulationMode(True);soil.SetTestHeight(.1);soil.Initialize(8.,3.,delta)
    soil.AddActiveDomain(wheel,ch.ChVector3d(0,0,0),ch.ChVector3d(1.3,.6,1.3))
    x=-2.;h=R-root(R,B,load,PROFILES[profile]);angle=0.;vz=0.;filt=load
    phases=[("settle",2.,0.),("forward1",3.,.6),("hold1",.5,0.),("reverse",3.,-.6),("hold2",.5,0.),("forward2",3.,.6),("release",2.,0.)]
    results=[]
    def track():
        nodes=[]
        # Common central segment: outside end footprints at both ends.
        for j in range(13):
            xx=-1.34+.04*j;pt=ch.ChVector3d(xx,0,0)
            ni=soil.GetNodeInfo(pt)
            nodes.append(dict(x=xx,plastic=float(ni.sinkage_plastic),height=float(soil.GetHeight(pt))))
        return nodes
    for name,dur,v in phases:
        rows=[];sample=[];work={k:0. for k in ("horizontal_rot_j","vertical_j","total_j","positive_horizontal_j","positive_vertical_j","positive_total_j","negative_total_j")}
        min_loss=math.inf;bad=0;clamps=0;miss=0
        start=x;release=name=="release"
        w=v*(1+slip)/R
        for i in range(round(dur/dt)):
            if release:vz=.25
            wheel.SetPos(ch.ChVector3d(x,0,h));wheel.SetRot(ch.QuatFromAngleY(angle));wheel.SetPosDt(ch.ChVector3d(v,0,vz));wheel.SetAngVelParent(ch.ChVector3d(0,w,0))
            system.DoStepDynamics(dt)
            f=ch.ChVector3d(0,0,0);m=ch.ChVector3d(0,0,0)
            ok=soil.GetContactForceBody(wheel,f,m);hits=int(soil.GetNumRayHits())
            ff=vec(f);mm=vec(m);u=vec(wheel.GetPosDt());om=vec(wheel.GetAngVelParent())
            if not all(map(math.isfinite,ff+mm+u+om+[h])):raise ValueError("nonfinite")
            if max(abs(u[0]-v),abs(u[2]-vz),abs(om[1]-w))>1e-6:raise RuntimeError("kinematics")
            if not ok or hits<1:
                miss+=1
                if not release:bad+=1
                if not ok:ff=[0.,0.,0.];mm=[0.,0.,0.]
            # Work on wheel from native ground. Use actual step velocities.
            ph=ff[0]*u[0]+mm[1]*om[1];pv=ff[2]*u[2];pt=ph+pv
            for key,val in (("horizontal_rot_j",ph),("vertical_j",pv),("total_j",pt),("positive_horizontal_j",max(ph,0)),("positive_vertical_j",max(pv,0)),("positive_total_j",max(pt,0)),("negative_total_j",max(-pt,0))):work[key]+=val*dt
            min_loss=min(min_loss,-ph)
            row=dict(t=i*dt,x=x,z=R-h,fx=ff[0],fz=ff[2],ty=mm[1],vz=u[2],horizontal_loss_w=-ph,vertical_work_w=pv,hits=hits)
            if i>=round(dur*.5/dt):rows.append(row)
            if i%max(1,round(.1/dt))==0:sample.append(row)
            if not release:
                filt+=(1-math.exp(-dt/.02))*(ff[2]-filt)
                next_vz=clamp((filt-load)/18000.,-.25,.25)
                # advance by velocity actually used, not next controller output
                hnext=clamp(h+dt*vz,R-.42,R-.001)
                if hnext!=h+dt*vz:clamps+=1
                h=hnext;vz=next_vz
            else:h+=dt*vz
            x+=dt*v;angle+=dt*w
        nodes=track()
        fz=mean(rows,"fz")
        r=dict(name=name,x_start=start,x_end=x,v=v,omega=w,mean_fz=fz,mean_fx=mean(rows,"fx"),mean_ty=mean(rows,"ty"),mean_z=mean(rows,"z"),mean_horiz_loss=mean(rows,"horizontal_loss_w"),min_horiz_loss=min_loss,work=work,track_mean_plastic=st.mean(n["plastic"] for n in nodes),track=nodes,no_hit=miss,bad=bad,clamps=clamps,final_fz=ff[2],final_hits=hits,final_z=R-h,trace=sample)
        results.append(r)
    rolling=[r for r in results if r["v"]]
    accepted=all(abs(r["mean_fz"]/load-1)<=.1 and r["bad"]==0 and r["clamps"]==0 for r in rolling) and results[-1]["final_hits"]==0 and abs(results[-1]["final_fz"])<1e-6
    row=dict(profile=profile,slip=slip,load=load,dx=delta,dt=dt,accepted=accepted,phases=results)
    print("Z80_A4_CASE "+json.dumps(row,separators=(",",":"),allow_nan=False),flush=True)
    return row
def main():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/"wheel.obj";mesh_obj(path)
        rows=[run(path,p,s,dx,dt) for p,s,dx,dt in [("firm",.3,.04,.002),("wet",.3,.04,.002),("wet",0.,.04,.002),("wet",.3,.02,.002),("wet",.3,.04,.001)]]
    print("Z80_A4_SUMMARY "+json.dumps(dict(cases=len(rows),accepted=sum(r["accepted"] for r in rows))),flush=True)
if __name__=="__main__":main()
