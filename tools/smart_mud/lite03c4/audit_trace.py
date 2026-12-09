import sys,json,re,math
from pathlib import Path
from collections import defaultdict
from shapely.geometry import LineString,box
from shapely.ops import unary_union
root=Path(sys.argv[1]);rpt=Path(sys.argv[2])
text=rpt.read_text(encoding='utf-8',errors='replace')
pattern=re.compile(r'Z80_LITE03C4_TRACE (\w+) (\d) (\[[^\]]+\]) (\[[^\]]+\])')
runs=defaultdict(lambda:defaultdict(list))
for label,w,a,b in pattern.findall(text):
    runs[label][int(w)].append((json.loads(a),json.loads(b)))
patch=box(-9,-9,9,9);out={}
for label,wheels in runs.items():
    axis=0 if label=='east' else 1
    cov=[];lines=[];max_dev=0;counts=[]
    for w in range(4):
        segs=wheels[w];counts.append(len(segs));expected=(-.917186,.849944)[w%2]*(1 if axis==1 else -1)
        bins=set()
        for a,b in segs:
            max_dev=max(max_dev,abs(a[1-axis]-expected),abs(b[1-axis]-expected))
            assert b[axis]>=a[axis]
            for i in range(72):
                if a[axis]<=-9+(i+.5)*.25<=b[axis]:bins.add(i)
            lines.append(LineString([a,b]))
        cov.append(len(bins))
    observed=unary_union([l.buffer(.1,quad_segs=6) for l in lines]).intersection(patch)
    influence=unary_union([l.buffer(.42,quad_segs=6) for l in lines]).intersection(patch)
    expected=unary_union([LineString([(x,-12),(x,12)] if axis==1 else [(-12,-x),(12,-x)]) .buffer(.1,quad_segs=6) for x in (-.917186,.849944)]).intersection(patch)
    dirty=[]
    for i in range(3):
        for j in range(3):
            if influence.intersection(box(-9+6*i,-9+6*j,-3+6*i,-3+6*j)).area>1e-8:dirty.append(i*3+j)
    out[label]=dict(segments=sum(counts),wheel_segments=counts,coverage=cov,dirty=dirty,max_lateral_mm=max_dev*1000,observed_water_area_m2=observed.area,ideal_water_area_m2=expected.area,water_symdiff_m2=observed.symmetric_difference(expected).area)
print(json.dumps(out,indent=2))
(root/'trace_audit.json').write_text(json.dumps(out,indent=2))
if 'Z80_LITE03C4_PASS' in text:
    assert set(out)=={'north','east','north_repeat'}
    assert all(v['coverage']==[72]*4 and len(v['dirty'])==3 for v in out.values())
    print('INDEPENDENT_TRACE_PASS')
else:print('PARTIAL_OR_FAILED_RUN')
