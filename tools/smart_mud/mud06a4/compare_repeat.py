"""MUD06A.4 load-driven replay; compare archived native repeated-track case means.
Not a matched displacement/velocity controller; no fitting to native data.
"""
import sys, json, math, statistics as st
from pathlib import Path
from dataclasses import replace
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'mud06a3'
sys.path.insert(0,str(BASE))
from coupled_soil import Field, Wheel, PROFILES, Cell
from energy import residual

def run(profile,q,dx=.04,dt=.02):
    f=Field(PROFILES[profile],dx=dx)
    x=-2.;oldz=None;out=[];tick=0
    phases=[('settle',2.,0.),('forward1',3.,.6),('hold1',.5,0.),('reverse',3.,-.6),('hold2',.5,0.),('forward2',3.,.6)]
    def track():
        keys=[(math.floor((-1.34+.04*j)/dx),0) for j in range(13)]
        return st.mean(f.store.get(k,Cell()).plastic for k in keys)
    for name,dur,v in phases:
        rows=[];wh=wv=pos=neg=0.;safe=0.;minloss=math.inf
        omega=v*(1+q)/.5
        for i in range(round(dur/dt)):
            r=f.apply(tick,[Wheel('w',x,0,.5,.32,2000.,v,omega)],dt)[0][0];tick+=1
            # Signed estimated vertical boundary work: load-controlled root, no native suspension.
            vertical=0. if oldz is None else -r.fz*(r.z-oldz)
            horizontal=-r.power_loss*dt
            total=vertical+horizontal
            wh+=horizontal;wv+=vertical;pos+=max(total,0.);neg+=max(-total,0.);minloss=min(minloss,r.power_loss)
            # Illustrative safety guard only: no calibrated CarX baseline available.
            demand=max(0.,-r.fx*math.copysign(1,v)) if v else 0.
            impulse=residual([demand],0.,(v,0.,0.),400.,dt)
            assert impulse.work_j<=0.;safe+=impulse.removed_j
            if i>=round(dur*.5/dt):rows.append(r)
            oldz=r.z;x+=dt*v
        out.append(dict(name=name,mean_fz=st.mean(r.fz for r in rows),mean_fx=st.mean(r.fx for r in rows),mean_ty=st.mean(r.ty for r in rows),mean_z=st.mean(r.z for r in rows),mean_horiz_loss=st.mean(r.power_loss for r in rows),track_mean_plastic=track(),min_horiz_loss=minloss,work=dict(horizontal_rot_j=wh,estimated_vertical_j=wv,positive_total_j=pos,negative_total_j=neg),illustrative_safe_removed_j=safe))
    f.store.close();return dict(profile=profile,slip=q,dx=dx,dt=dt,phases=out)
if __name__=='__main__':
    rows=[run(p,s) for p,s in [('firm',.3),('wet',.3),('wet',0.)]]
    (HERE/'offline_repeat.json').write_text(json.dumps(rows,indent=2)+'\n')
    print(json.dumps([{**{k:v for k,v in r.items() if k!='phases'},'phases':[{k:v for k,v in q.items() if k!='work'} for q in r['phases']]} for r in rows],indent=2))
