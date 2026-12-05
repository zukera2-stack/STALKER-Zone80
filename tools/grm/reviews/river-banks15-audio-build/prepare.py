from pathlib import Path
import hashlib,json,shutil
root=Path(__file__).parent;a=root.parent
prior=a/'Zone80SteepBankQ3Review01'/'Build01'
old=a/'Zone80NativeWater03'
h=old/'NativeRiverBanks15Review01'/'candidate-height.f32'
h0=old/'NativeSteepBank14Review03'/'candidate-height.f32'
audio=a/'Zone80FreshwaterAudioReview02'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(h)=='8b041bbd5e45d079026777b3e12804b1f04c1ab454bd0c332f6a8e1bee427c83'
assert sha(h0)=='428270115071e37590804a4026326d6ec99043c9e4ec53b478a6de426f4da859'
assert sha(prior/'@Zone80'/'addons'/'zone80.pbo')=='dfcd8e893004d04ae252d6d668f86d3c0f3708989879d4f4993f3b3b2327634e'
review=json.loads((h.parent/'result.json').read_text())
qc=json.loads((h.parent/'independent-qc.json').read_text())
assert review['river_protection_exact'] and review['all_5m_10m_samples_exact'] and qc['native_center_mismatch']==0
b=root/'Build01';b.mkdir();src=b/'vfs'/'z'/'zone80'
oldreceipt=json.loads((prior/'source-receipt.json').read_text())
shutil.copytree(prior/'vfs'/'z'/'zone80',src)
assert all(sha(src/p)==v for p,v in oldreceipt['source_files'].items())
base=src/'zone80.wrp';orig=base.read_bytes();z0=h0.read_bytes();z=h.read_bytes()
offset=24;end=offset+len(z)
assert len(z)==len(z0)==67108864 and orig[offset:end]==z0 and len(orig)==69220360
base.write_bytes(orig[:offset]+z+orig[end:])
check=base.read_bytes()
assert check[:offset]==orig[:offset] and check[offset:end]==z and check[end:]==orig[end:]
wrp=dict(status='EXACT_EDITABLE_WRP_HEIGHT_REPLACEMENT',orientation=0,nodes=16777216,negative=review['negative_nodes'],sha256=sha(base),bytes=len(check),height_offset=offset,source_wrp_sha256=oldreceipt['wrp']['sha256'])
(b/'native-sea-source.json').write_text(json.dumps(wrp,indent=2))
# Keep the already accepted geometry compilation context; audio is config-only at packaging.
files={str(p.relative_to(src)):sha(p) for p in src.rglob('*') if p.is_file()}
assert set(files)==set(oldreceipt['source_files']) and [p for p in files if files[p]!=oldreceipt['source_files'][p]]==['zone80.wrp']
(b/'source-receipt.json').write_text(json.dumps(dict(status='READY_FOR_NATIVE_BINARIZE',source=str(src),source_files=files,satellite_exact=326,new_masks=0,candidate_sha256=sha(h),material_mask_sha256=oldreceipt['material_mask_sha256'],wrp=wrp),indent=2))
# Exact asset checks before native work.
assert sha(audio/'config.bin')=='8b443cc00d0e900a0819976a2b29cdeb9c8794c18f2797969f2f3e2d8f175314'
assert sha(audio/'data'/'sound'/'frog-zones.txt')=='2b86971d8e2ea8ba0e570dd3174d1998493416ec0019a2089ebc2910b3110e71'
for item in json.loads((audio/'audio-manifest.json').read_text()):
 name=item.get('local_filename',item['name']+'.ogg')
 assert sha(audio/'data'/'sound'/name)==item['sha256']
print('BANK15_SOURCE_READY',wrp,flush=True)
