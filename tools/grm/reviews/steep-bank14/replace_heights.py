from pathlib import Path
import hashlib,json,os,time
root=Path(__file__).parent;a=root.parent
prior=a/'Zone80NavigableQ3Review01'/'Build01';old=a/'Zone80NativeWater03'
h=old/'NativeSteepBank14Review03'/'candidate-height.f32';h0=old/'NativeNavigable13Review01'/'candidate-height.f32'
review=json.loads((h.parent/'result.json').read_text())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(h)=='428270115071e37590804a4026326d6ec99043c9e4ec53b478a6de426f4da859'
assert sha(h0)=='48e92b3dd9c1503743883208e1429b15f03a9e004efb7fcc9cffdc140fb08f0e'
assert review['all_wet_vertices_exact'] and review['all_5m_10m_samples_exact']
b=root/'Build01';src=b/'vfs'/'z'/'zone80';oldreceipt=json.loads((prior/'source-receipt.json').read_text())
assert not (src/'zone80.wrp').exists() and not (b/'source-receipt.json').exists()
assert all(sha(src/p)==v for p,v in oldreceipt['source_files'].items() if p!='zone80.wrp')
base=prior/'vfs'/'z'/'zone80'/'zone80.wrp'
assert sha(base)==oldreceipt['source_files']['zone80.wrp']
orig=base.read_bytes();z0=h0.read_bytes();z=h.read_bytes()
offset=24;end=offset+len(z)
assert len(z)==len(z0)==67108864 and orig[offset:end]==z0 and len(orig)==69220360
out=src/'zone80.wrp'
with out.open('xb') as f:
 f.write(orig[:offset]);f.write(z);f.write(orig[end:])
check=out.read_bytes()
assert check[:offset]==orig[:offset] and check[offset:end]==z and check[end:]==orig[end:]
wrp=dict(status='EXACT_EDITABLE_WRP_HEIGHT_REPLACEMENT',orientation=0,nodes=16777216,negative=review['negative_nodes'],sha256=sha(out),bytes=len(check),height_offset=offset,source_wrp_sha256=sha(base))
(b/'native-sea-source.json').write_text(json.dumps(wrp,indent=2))
files={str(p.relative_to(src)):sha(p) for p in src.rglob('*') if p.is_file()}
assert set(files)==set(oldreceipt['source_files']) and [p for p in files if files[p]!=oldreceipt['source_files'][p]]==['zone80.wrp']
(b/'source-receipt.json').write_text(json.dumps(dict(status='READY_FOR_NATIVE_BINARIZE',source=str(src),source_files=files,satellite_exact=326,new_masks=0,candidate_sha256=sha(h),material_mask_sha256=oldreceipt['material_mask_sha256'],wrp=wrp),indent=2))
print('EXACT_SOURCE_READY',wrp,flush=True)
