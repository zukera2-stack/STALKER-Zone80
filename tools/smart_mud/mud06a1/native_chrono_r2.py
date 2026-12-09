"""MUD06A.1b R2: inspect static cylinder ray/contact drift.
A generated 256-sided wheel mesh is a second collision representation.
All forces from Chrono, no fallback synthetic force values.
"""
import math,json,statistics,tempfile
from pathlib import Path
import pychrono as ch
import pychrono.vehicle as veh
from native_chrono_probe import R,B,PROFILES,force,measured,vec
def mesh_obj(path,N=256):
    lines=[]
    for y in (-B/2,B/2):
        for i in range(N):
            t=2*math.pi*i/N
            lines.append(f"v {R*math.cos(t):.12f} {y:.12f} {R*math.sin(t):.12f}")
    for i in range(N):
        a=i+1; b=(i+1)%N+1
        lines.append(f"f {a} {a+N} {b+N}")
        lines.append(f"f {a} {b+N} {b}")
    for i in range(2,N):
        lines.append(f"f 1 {i} {i+1}")
        lines.append(f"f {N+1} {i+1+N} {i+N}")
    path.write_text("\n".join(lines)+"\n")
def run(profile,depth,kind,offset,path,delta=.02):
    kc,kp,n,c,phi,K=PROFILES[profile]
    system=ch.ChSystemSMC()
    system.SetCollisionSystemType(ch.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(ch.ChVector3d(0,0,0))
    mat=ch.ChContactMaterialSMC()
    if kind=="mesh":
        wheel=ch.ChBodyEasyMesh(str(path),1000,False,False,True,mat,0.)
    else:
        wheel=ch.ChBodyEasyCylinder(ch.ChAxis_Y,R,B,1000,False,True,mat)
    pos=ch.ChVector3d(0,0,R-depth)
    wheel.SetPos(pos);wheel.SetFixed(True);system.AddBody(wheel)
    soil=veh.SCMTerrain(system,False)
    soil.SetSoilParameters(kp,kc,n,c,phi,K,1e8,0.)
    soil.EnableBulldozing(False);soil.SetCosimulationMode(True)
    soil.SetTestHeight(offset)
    soil.Initialize(2.,2.,delta)
    soil.AddActiveDomain(wheel,ch.ChVector3d(0,0,0),ch.ChVector3d(1.2,.5,1.2))
    seq=[]
    for i in range(20):
        system.DoStepDynamics(.001)
        f,t=measured(soil,wheel)
        p=vec(wheel.GetPos())
        if abs(p[2]-(R-depth))>1e-8:raise RuntimeError("wheel moved")
        if not all(map(math.isfinite,f+t+p)):raise RuntimeError("nonfinite")
        ni=soil.GetNodeInfo(ch.ChVector3d(0,0,0))
        v={k:float(getattr(ni,k)) for k in ("sinkage","sinkage_plastic","sinkage_elastic","sigma","sigma_yield","kshear") if hasattr(ni,k)}
        seq.append(dict(force_n=f,torque_nm=t,hits=int(soil.GetNumRayHits()),center_height_m=float(soil.GetHeight(ch.ChVector3d(0,0,0))),center=v))
    ref=force(R,B,depth,PROFILES[profile])
    first=seq[0]["force_n"][2];last=seq[-1]["force_n"][2]
    row=dict(profile=profile,depth_m=depth,kind=kind,offset_m=offset,grid_m=delta,reference_n=ref,first_n=first,last_n=last,first_error_pct=100*(ref/first-1) if first>0 else None,last_error_pct=100*(ref/last-1) if last>0 else None,drift_pct=100*(last/first-1) if first>0 else None,final_window_n=[s["force_n"][2] for s in seq[-5:]],samples=[seq[i] for i in (0,1,4,9,19)])
    print("Z80_R2_CASE "+json.dumps(row,sort_keys=True),flush=True)
    return row
def main():
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/"cylinder.obj";mesh_obj(path)
        rows=[run(p,z,k,o,path) for p in ("firm","wet") for z in (.03,.075,.14) for k,o in (("cylinder",.1),("cylinder",.02),("mesh",.1))]
    groups=[]
    for k,o in (("cylinder",.1),("cylinder",.02),("mesh",.1)):
        a=[r for r in rows if r["kind"]==k and r["offset_m"]==o]
        valid=[r for r in a if r["last_error_pct"] is not None]
        groups.append(dict(kind=k,offset_m=o,valid=len(valid),first_mean_abs_pct=statistics.mean(abs(r["first_error_pct"]) for r in valid) if valid else None,last_mean_abs_pct=statistics.mean(abs(r["last_error_pct"]) for r in valid) if valid else None,max_abs_drift_pct=max(abs(r["drift_pct"]) for r in valid) if valid else None))
    print("Z80_R2_SUMMARY "+json.dumps(dict(rows=len(rows),groups=groups)),flush=True)
if __name__=="__main__":main()
