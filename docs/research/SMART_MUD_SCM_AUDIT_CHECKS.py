"""Independent arithmetic checks of observed SCM 10.0.0 source expressions.
Not a Chrono build, integration or native simulation."""
import math,json
# Positive elastic trial stress can become negative after the damping update.
p_trial=2000.; vn=.2; damping=30000.
raw_p=p_trial-vn*damping
assert raw_p==-4000 and max(0,raw_p)==0
# Effective inverse width of rectangular patch (SCM hull formula).
w,l=.25,.40
area=w*l; perimeter=2*(w+l)
oob=perimeter/(2*area)
assert math.isclose(oob,6.5)
# Separate material remainder and terrain height; compare source branch
# where remainder > requested amount and exact equality.
def source_remove(level,remainder,amount):
    if remainder>amount: remainder-=amount
    elif 0<remainder<amount:
        amount-=remainder;remainder=0.
    level-=amount
    return level,remainder
def conservative_remove(level,remainder,amount):
    use=min(remainder,amount)
    return level-(amount-use),remainder-use
checks=[]
for level,rem,amount in [(1.,.04,.01),(1.,.01,.01),(1.,.005,.01)]:
    a,b=source_remove(level,rem,amount);c,d=conservative_remove(level,rem,amount)
    source_loss=level+rem-a-b;correct_loss=level+rem-c-d
    assert math.isclose(correct_loss,amount,abs_tol=1e-12)
    checks.append(dict(remainder=rem,requested=amount,source_loss=source_loss,conservative_loss=correct_loss))
assert math.isclose(checks[0]['source_loss'],.02,abs_tol=1e-12)
# Elastic/plastic loading history illustration with positive parameters.
K=1e6; kphi=2e5;n=1.
plastic=yield_p=0.; hist=[]
for z in [.10,.03,.10,.12]:
    trial=max(0.,K*(z-plastic))
    if trial>yield_p:
        p=kphi*z**n;yield_p=p;plastic=z-p/K
    else:p=trial
    hist.append(dict(sinkage=z,pressure_pa=p,plastic_m=plastic,yield_pa=yield_p))
assert math.isclose(hist[0]['plastic_m'],.08)
assert hist[1]['pressure_pa']==0 and math.isclose(hist[2]['pressure_pa'],20000)
assert hist[3]['plastic_m']>hist[2]['plastic_m']
# Reference grid and memory, distinct from persistent tile storage.
rows=[]
for step in [.25,.5]:
    cells=(81920/step)**2
    for b in [8,24,32]:
        rows.append(dict(step_m=step,bytes_per_cell=b,global_gib=cells*b/2**30,active_256_tiles_mib=256*(16/step)**2*b/2**20))
print(json.dumps(dict(scope='arithmetic-only; no Chrono runtime',damping_raw_pa=raw_p,rect_oob_per_m=oob,nominal_inv_width_per_m=1/w,remove_cases=checks,loading_history=hist,memory=rows,empty_boundary='division by zero unless checked',passed=True),indent=2))
