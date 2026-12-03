from pathlib import Path
import hashlib,json,shutil,subprocess
root=Path(__file__).parent;a=root.parent
prior=a/'Zone80RiverBanksAudioQ3Review01'/'Build01'
audio=a/'Zone80FreshwaterAudioReview03'
b=root/'Build01';stage=b/'package-files'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
prior_pbo=prior/'@Zone80'/'addons'/'zone80.pbo'
oldsha='678cc1eef2941b1744681c9a7425c84274f5918b3ad7d11b646e7af7e989d49f'
assert sha(prior_pbo)==oldsha
pins=json.loads((prior/'package-input.json').read_text())['files']
assert len(pins)==988
q=json.loads((audio/'config-result.json').read_text())
assert q['status']=='AUDIO03_SOURCE_AND_CONFIG_PASS' and q['all_80m_eligible_blocks_covered']
assert q['config_sha256']=='06f05b6124a91499b672d781f9700a84b92ecf6e96a2c40ef56c30fdfaf4aebb'
assert q['script_sha256']=='7f76daaee2b57009d4f8bc3e8a402e11f8f2f29385d23ad3e94a4e54699c6e2b'
assert q['index_sha256']=='ced2c3355ebb32307dc8248c1ac9f64c11442366408074040afb43fef7a2eabf'
assert q['river_sha256']=='236a78221fce48323382b9aef1a5bc22d83e9d1b4ba888d840e095e5c84e5d8a'
mapping={'config.bin':audio/'config.bin','data\\sound\\river.ogg':audio/'data'/'sound'/'river.ogg','data\\sound\\frog-zones.txt':audio/'data'/'sound'/'frog-zones.txt','data\\sound\\fn_frogAmbience.sqf':audio/'data'/'sound'/'fn_frogAmbience.sqf','data\\sound\\CREDITS.txt':audio/'data'/'sound'/'CREDITS.txt'}
for key,field in [('config.bin','config_sha256'),('data\\sound\\river.ogg','river_sha256'),('data\\sound\\frog-zones.txt','index_sha256'),('data\\sound\\fn_frogAmbience.sqf','script_sha256')]:
 assert sha(mapping[key])==q[field]
shutil.copytree(prior/'package-files',stage)
assert all(sha(stage/p)==h for p,h in pins.items())
for k,v in mapping.items():shutil.copy2(v,stage/k)
manifest={str(p.relative_to(stage)):sha(p) for p in stage.rglob('*') if p.is_file()}
assert set(manifest)==set(pins)
changed=sorted(p for p in pins if pins[p]!=manifest[p])
assert changed==sorted(mapping),changed
assert manifest['zone80.wrp']==pins['zone80.wrp']
(b/'package-input.json').write_text(json.dumps(dict(status='PREPARED_BINARY_PACKAGE',prefix=r'z\zone80',files=manifest),indent=2))
delta=dict(status='AUDIO_ONLY_REFRESH',changed=changed,unchanged=len(pins)-len(changed),entries=len(pins),wrp_sha256=manifest['zone80.wrp'],prior_pbo_sha256=oldsha,binarize=False,satellite_exact=326,rvmat_binary_reused=324)
(b/'package-delta.json').write_text(json.dumps(delta,indent=2))
print('AUDIO_ONLY_STAGE_READY',json.dumps(delta),flush=True)
dll=prior.parent/'packer'/'bin'/'Debug'/'net11.0'/'NativeAssets.dll'
subprocess.run(['dotnet',str(dll),str(prior/'vfs'/'z'/'zone80'),str(b)],check=True)
r=json.loads((b/'package-result.json').read_text())
assert r['entries']==988 and r['world']['changed_heights']==0 and r['world']['material_exact'] and r['world']['objects']==0
assert sha(prior_pbo)==oldsha and all(sha(prior/'package-files'/p)==h for p,h in pins.items())
assert sha(b/'@Zone80'/'addons'/'zone80.pbo')==r['sha256']
print('AUDIO03_PBO_VERIFIED',r['sha256'],flush=True)
