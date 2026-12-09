"""Compare independent rolling strip against native measured mean load.
No parameter fitting; rows with changed grid/time remain convergence controls.
"""
from pathlib import Path
import json, sys, statistics as st
from rolling_reference import solve, root, PROFILES, R, B

def compare(rows):
    out=[]
    for r in rows:
        p=r['profile'];F=r['fz_n'];s=r['slip_cmd']
        ref=solve(F,s,p);static=root(R,B,F,PROFILES[p]);
        out.append(dict(profile=p,load_n=r['load_n'],slip=s,grid_m=r['grid_m'],dt_s=r['dt_s'],actual_load_n=F,
            native_depth_m=r['depth_m'],static_depth_m=static,rolling_depth_m=ref['depth_m'],
            static_depth_err_pct=100*(static/r['depth_m']-1),rolling_depth_err_pct=100*(ref['depth_m']/r['depth_m']-1),
            native_fx_n=r['fx_n'],ref_fx_n=ref['Fx_n'],fx_err_pct=100*(ref['Fx_n']/r['fx_n']-1),
            native_ty_nm=r['ty_nm'],ref_ty_nm=ref['Ty_nm'],ty_abs_err_nm=abs(ref['Ty_nm']-r['ty_nm']),
            native_loss_w=r['power_loss_w'],ref_loss_w=ref['power_loss_w'],loss_err_pct=100*(ref['power_loss_w']/r['power_loss_w']-1),
            native_plastic_m=r['rut_plastic_mean_m'],ref_plastic_m=ref['rut_plastic_m'],rut_err_pct=100*(ref['rut_plastic_m']/r['rut_plastic_mean_m']-1)))
    # Six primary cases; 4kN case independent load check, other three convergence controls.
    a=[r for r in out if r['load_n']==2000 and r['grid_m']==.04 and r['dt_s']==.002]
    assert len(a)==6
    def err(key):return dict(mean_abs=st.mean(abs(r[key]) for r in a),max_abs=max(abs(r[key]) for r in a))
    return dict(scope='no-fit 1D rolling strip compared with actual mean native reaction; not production or real soil calibration',primary={k:err(k) for k in ('static_depth_err_pct','rolling_depth_err_pct','fx_err_pct','ty_abs_err_nm','loss_err_pct','rut_err_pct')},rows=out)
if __name__=='__main__':
    d=json.loads(Path(sys.argv[1]).read_text());print(json.dumps(compare(d['cases']),indent=2))
