"""MUD06A.1b: native Chrono SCM fixed-depth cylindrical wheel contact test.
Requires official PyChrono 10.0.0 release build. No Arma, no external assets.
Prescribed-depth normal force benchmark; NOT load-controlled rolling rig.
"""
import json, math, sys, hashlib, statistics
from pathlib import Path
import pychrono as ch
import pychrono.vehicle as veh
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"mud06a1"))
from contact_reference import force, PROFILES, root
R,B=.50,.32
DEPTHS=(.03,.075,.14)
GRIDS=(.08,.04,.02)
def vec(v):
    return [float(v.x),float(v.y),float(v.z)]
def measured(terrain, wheel):
    f,t=ch.ChVector3d(0,0,0),ch.ChVector3d(0,0,0)
    ok=terrain.GetContactForceBody(wheel,f,t)
    if not ok: raise RuntimeError("no SCM force for rigid cylinder")
    return vec(f),vec(t)
def run(profile,depth,delta,dt=.001):
    kc,kp,n,c,phi,K=PROFILES[profile]
    sys=ch.ChSystemSMC()
    sys.SetCollisionSystemType(ch.ChCollisionSystem.Type_BULLET)
    sys.SetGravitationalAcceleration(ch.ChVector3d(0,0,0))
    mat=ch.ChContactMaterialSMC()
    wheel=ch.ChBodyEasyCylinder(ch.ChAxis_Y,R,B,1000,False,True,mat)
    wheel.SetPos(ch.ChVector3d(0,0,R-depth))
    wheel.SetFixed(True)
    sys.AddBody(wheel)
    soil=veh.SCMTerrain(sys,False)
    soil.SetSoilParameters(kp,kc,n,c,phi,K,1e8,0.)
    soil.EnableBulldozing(False)
    soil.SetCosimulationMode(True)
    soil.Initialize(2.,2.,delta)
    soil.AddActiveDomain(wheel,ch.ChVector3d(0,0,0),ch.ChVector3d(1.2,.5,1.2))
    seq=[]
    for _ in range(5):
        sys.DoStepDynamics(dt)
        f,t=measured(soil,wheel)
        if not all(map(math.isfinite,f+t)): raise ValueError("nonfinite force")
        seq.append({"force_n":f,"torque_nm":t,"hits":int(soil.GetNumRayHits()),"patches":int(soil.GetNumContactPatches())})
    f=seq[-1]["force_n"][2]
    ref=force(R,B,depth,PROFILES[profile])
    if not f>0 or seq[-1]["hits"]<1 or seq[-1]["patches"]<1:raise RuntimeError("invalid native contact")
    # Compare measured force with independent reference at identical geometry/depth.
    # Inversion uses native measured force, not an actual load-controlled test.
    z=root(R,B,f,PROFILES[profile])
    row=dict(profile=profile,radius_m=R,width_m=B,prescribed_depth_m=depth,grid_m=delta,dt_s=dt,native_force_n=f,reference_force_n=ref,force_error_pct=100*(ref/f-1),reference_inverted_depth_m=z,depth_error_pct=None if z is None else 100*(z/depth-1),samples=seq)
    print("Z80_NATIVE_CASE "+json.dumps(row,sort_keys=True),flush=True)
    return row
def main():
    print("Z80_CHRONO_IMPORT_OK "+str(getattr(ch,"CHRONO_VERSION","see conda metadata")),flush=True)
    rows=[run(p,z,d) for p in ("firm","wet") for z in DEPTHS for d in GRIDS]
    finest=[r for r in rows if r["grid_m"]==.02]
    out={"status":"NATIVE_STATIC_CONTACT_MEASURED","scope":"fixed depth, fresh homogeneous soil, normal force; no rolling/slip or actual load-controlled rig","rows":len(rows),"finest_mean_abs_force_pct":statistics.mean(abs(r["force_error_pct"]) for r in finest),"finest_max_abs_force_pct":max(abs(r["force_error_pct"]) for r in finest),"cases":rows}
    Path("native_results.json").write_text(json.dumps(out,indent=2)+"\n")
    print("Z80_NATIVE_SUMMARY "+json.dumps({k:v for k,v in out.items() if k!="cases"},sort_keys=True),flush=True)
if __name__=="__main__":main()
