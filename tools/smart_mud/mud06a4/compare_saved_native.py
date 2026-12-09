"""Compare offline A.3 target-load routes with archived measured native means.
Accept either full GitHub raw result JSON or compact primary records from package.
Different force controller and normal load; this is NOT a matched constitutive fit.
"""
from pathlib import Path
import json, statistics as st,sys
p=Path(__file__).resolve().parent
raw=json.loads(Path(sys.argv[1] if len(sys.argv)>1 else p/'native_primary.json').read_text())
off=json.loads((p/'offline_repeat.json').read_text())
rows=[]
for o in off:
    n=next(r for r in raw['cases'] if r['profile']==o['profile'] and r['slip']==o['slip'] and r['dx']==.04 and r['dt']==.002)
    for name in ('forward1','reverse','forward2'):
        a=next(r for r in o['phases'] if r['name']==name);b=next(r for r in n['phases'] if r['name']==name)
        q=dict(profile=o['profile'],slip=o['slip'],phase=name,native_load_n=b['mean_fz'],offline_load_n=a['mean_fz'])
        for k in ('mean_z','mean_fx','mean_horiz_loss','track_mean_plastic'):
            q['native_'+k]=b[k];q['offline_'+k]=a[k];q[k+'_abs_error_pct']=abs(100*(a[k]/b[k]-1))
        rows.append(q)
groups={}
for label,seq in [('first',[r for r in rows if r['phase']=='forward1']),('repeated',[r for r in rows if r['phase']!='forward1']),('all',rows)]:
    groups[label]={k:dict(mean=st.mean(r[k] for r in seq),maximum=max(r[k] for r in seq)) for k in rows[0] if k.endswith('_abs_error_pct')}
out=dict(scope='target-load A.3 versus external load controller native Chrono; not equal measured normal load; no fit',groups=groups,cases=rows)
(p/'comparison_results.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(groups,indent=2))
