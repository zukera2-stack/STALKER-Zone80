from pathlib import Path
p=Path(__file__).parent
s=(p.parent/'NativeSteepBank14Review03'/'solve.py').read_text()
s=s.replace("t0=time.monotonic()", """h14=p/'NativeSteepBank14Review03'/'candidate-height.f32'
assert sha(h14)=='428270115071e37590804a4026326d6ec99043c9e4ec53b478a6de426f4da859'
t0=time.monotonic()""")
s=s.replace("wl=near(4);ow=near(3);hydro=wl|ow", """wl=near(4);ow=near(3);river=near(2);lake=near(1);hydro=wl|ow
# Restore all admitted tagged river polygons and their 100m Manhattan neighbourhood.
# River priority on overlap. Recompute non-river corrections from shore13,
# rather than splice the smoothed bank14 field at a hard boundary.
b14=np.memmap(h14,dtype='<f4',mode='r',shape=(n,n))
floor=np.maximum(floor,b14)
floor[river]=old[river]
eligible=(wl|lake)&~river
print('RIVER_PROTECTED',int(river.sum()),'bank14 previously changed there',int(np.count_nonzero(river&(b14!=old))),flush=True)""")
s=s.replace("adjacent=(hydro[:-1,:]|hydro[1:,:]) if axis==0 else (hydro[:,:-1]|hydro[:,1:])","adjacent=(eligible[:-1,:]|eligible[1:,:]) if axis==0 else (eligible[:,:-1]|eligible[:,1:])")
# Monotone raise constraint to avoid a new cliff larger than pre-14 or natural +2.
s=s.replace("assert np.all(g<=old) and", """# Repair newly worsened edges using sparse monotone raising only; preserve
# original13 steep river banks and never lower beyond bank14.
raises=[];initial_new_edges=0
for axis in (0,1):
 d=np.diff(g,axis=axis)
 cap=np.maximum(np.abs(np.diff(old,axis=axis)),np.abs(np.diff(raw,axis=axis))+2)
 y,x=np.nonzero(np.abs(d)>cap+1e-5)
 initial_new_edges+=len(y)
 i=y*n+x;j=i+(n if axis==0 else 1);hi=np.where(gf[i]>gf[j],i,j);lo=np.where(gf[i]>gf[j],j,i)
 target=np.minimum(of[lo],gf[hi]-cap[y,x])
 change=target>gf[lo]+1e-5
 np.maximum.at(gf,lo[change],target[change]);raises.append(lo[change])
front=np.unique(np.concatenate(raises))
for cycle in range(100):
 if not len(front):break
 new=[]
 for shift in (-n,n,-1,1):
  y=front//n;x=front%n
  valid=(y>0 if shift==-n else y<n-1 if shift==n else x>0 if shift==-1 else x<n-1)
  i=front[valid];j=i+shift
  cap=np.maximum(np.abs(of[i]-of[j]),np.abs(rf[i]-rf[j])+2)
  v=np.minimum(of[j],gf[i]-cap)
  change=v>gf[j]+1e-5
  np.maximum.at(gf,j[change],v[change]);new.append(j[change])
 front=np.unique(np.concatenate(new))
else:raise RuntimeError('transition guard did not converge')
new_edges=0
for axis in (0,1):
 cap=np.maximum(np.abs(np.diff(old,axis=axis)),np.abs(np.diff(raw,axis=axis))+2)
 new_edges+=int(np.count_nonzero(np.abs(np.diff(g,axis=axis))>cap+2e-5))
assert new_edges==0
assert np.array_equal(g[river],old[river])
assert np.all(g>=b14)
assert np.all(g<=old) and""")
s=s.replace("('open_water_or_overlap',ow)","('river_protected',river),('lake_or_wetland_nonriver',(wl|lake)&~river),('open_water_or_overlap',ow)")
s=s.replace("status='TARGETED_ARTIFICIAL_BANK_REVIEW'", "status='RESTORED_RIVER_BANKS_REVIEW15',river_protected_vertices=int(river.sum()),river_restored_vertices=int(np.count_nonzero(river&(b14!=old))),raised_from_14_vertices=int(np.count_nonzero(g!=b14)),initial_new_edges=int(initial_new_edges),remaining_new_edges=int(new_edges),river_protection_exact=True,bank14_sha256=sha(h14)")
s=s.replace("Only lower dry vertices seeded by >=10m drop and >=5m excess over original, propagate original absolute slope plus 2m per 20m edge, constrained by wet vertices, dry sample lower bounds, and world edge floor 0.25m. No guarantee continuous exact contour or every slope reduced.","Recompute 14 non-river correction from 13, keep exact tagged river 100m Manhattan proxy, preserve all wet vertices and sampled masks. Bound output between 14 and 13, raise transition cells to prevent new edges exceeding max(original13 drop, original GM drop+2m). River priority at overlaps. Not exact continuous contour guarantee.")
assert "RESTORED_RIVER_BANKS_REVIEW15" in s and "river_protection_exact=True" in s and "assert new_edges==0" in s
(p/'solve.py').write_text(s,encoding='utf-8')
