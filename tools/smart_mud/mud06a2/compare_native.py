"""Compare against recorded MUD06A.1c native measurements; no fitting."""
from unified_soil import *
from run_qa import travel,mean
from pathlib import Path
import statistics as st

def main():
    p=Path(__file__).with_name('native_inputs.json');data=json.loads(p.read_text());out=[]
    for r in data['cases']:
        f=Field(PROFILES[r['profile']],r['grid_m']);v=.6;q=r['slip_cmd'];w=Wheel('native',-2.,0.,.5,.32,r['fz_n'],v,v*(1+q)/.5)
        # Same actual mean normal load and path; no initial stationary dwell,
        # so retained rut sampled after a fresh rolling pass, not identical transient.
        rs=travel(f,w,1.8,r['dt_s']);z=mean(rs,'z');fx=mean(rs,'fx');ty=mean(rs,'ty');power=mean(rs,'power_loss');rut=f.rut(-1.35,-.79,-.025,.025)
        values=dict(depth_m=z,fx_n=fx,ty_nm=ty,power_loss_w=power,rut_plastic_mean_m=rut)
        errors={k:100*(val/r[k]-1) for k,val in values.items() if k!='ty_nm'}
        out.append(dict(profile=r['profile'],slip=q,load_n=r['load_n'],grid_m=r['grid_m'],dt_s=r['dt_s'],actual_load_n=r['fz_n'],native={k:r[k] for k in values},model=values,errors_pct=errors,torque_abs_error_nm=abs(ty-r['ty_nm'])))
    primary=[r for r in out if r['load_n']==2000 and r['grid_m']==.04 and r['dt_s']==.002];assert len(primary)==6
    summary={k:dict(mean_abs=st.mean(abs(r['errors_pct'][k]) for r in primary),max_abs=max(abs(r['errors_pct'][k]) for r in primary)) for k in primary[0]['errors_pct']}
    summary['torque_abs_error_nm']=dict(mean=st.mean(r['torque_abs_error_nm'] for r in primary),max=max(r['torque_abs_error_nm'] for r in primary))
    print(json.dumps(summary,indent=2));Path(__file__).with_name('native_comparison.json').write_text(json.dumps(dict(summary=summary,cases=out),indent=2)+'\n')
if __name__=='__main__':main()
