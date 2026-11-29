import json, pathlib, hashlib, sys, numpy as np
root=pathlib.Path(sys.argv[1])
h=root/'Height_4c13134616284ca18e0ee25d07aae0c1'
g=root/'GRM_7323eaf5d776412d86659f1aa88e20b6'
s=root/'SourceReview_73a162145f5947e7aa785838ab4b4d1d'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(h/'height_grm.asc')=='86f00551cd1f5031cf607ffe6c956260e1c223b713c8088290be11b8549d3b07'
a=np.loadtxt(h/'height_grm.asc',skiprows=6,dtype=np.float32)
b=np.fromfile(g/'output'/'height_grm_native.f32',dtype='<f4').reshape(512,512)
assert np.array_equal(a[::-1],b)
f=json.loads((g/'output'/'contours.geojson').read_text(encoding='utf-8'))
assert f['type']=='FeatureCollection'
lines=[x['geometry']['coordinates'] for x in f['features']]
assert all(len(p)>=2 for p in lines)
xy=np.array([v for p in lines for v in p])
assert np.isfinite(xy).all() and (xy[:,0]>29.90).all() and (xy[:,0]<30.08).all() and (xy[:,1]>51.39).all() and (xy[:,1]<51.51).all()
# The deliberately broader acquisition bbox is entirely inside the selected STAC footprint, if all corners inside and polygon convex.
cat=json.loads((s/'sentinel-catalog.json').read_text(encoding='utf-8-sig'))
item=next(x for x in cat['features'] if x['id']=='S2B_T35UQT_20210815T085845_L2A')
poly=np.array(item['geometry']['coordinates'][0])
def cross(a,b,c):return float((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
def inside(pt):
 crossings=0
 for a,b in zip(poly[:-1],poly[1:]):
  if (a[1]>pt[1])!=(b[1]>pt[1]) and pt[0]<(b[0]-a[0])*(pt[1]-a[1])/(b[1]-a[1])+a[0]:crossings+=1
 return crossings%2==1
turns=[cross(poly[i],poly[(i+1)%(len(poly)-1)],poly[(i+2)%(len(poly)-1)]) for i in range(len(poly)-1)]
convex=all(t>=0 for t in turns) or all(t<=0 for t in turns)
cover=all(inside(p) for p in [(29.90,51.39),(29.90,51.51),(30.08,51.39),(30.08,51.51)])
oam=json.loads((s/'oam-catalog.json').read_text(encoding='utf-8-sig'))
result={'status':'PASS','nodes':int(a.size),'float32_values_identical':True,'native_f32_sha256':sha(g/'output'/'height_grm_native.f32'),'contours':len(lines),'vertices':len(xy),'geojson_sha256':sha(g/'output'/'contours.geojson'),'geojson_bbox':[*xy.min(axis=0).tolist(),*xy.max(axis=0).tolist()],'sentinel_candidate':item['id'],'candidate_polygon_convex':convex,'review_bbox_corners_inside':cover,'visual_gsd':item['assets']['visual']['gsd'],'visual_bytes':item['assets']['visual']['file:size'],'oam_catalog_found':oam['meta']['found'],'source_catalog_sha256':sha(s/'sentinel-catalog.json'),'oam_catalog_sha256':sha(s/'oam-catalog.json'),'osm_query_sha256':sha(s/'osm-query.txt')}
print(json.dumps(result,allow_nan=False))
