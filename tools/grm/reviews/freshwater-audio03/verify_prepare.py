from pathlib import Path
import numpy as np,json,hashlib,shutil,subprocess,re
p=Path(__file__).parent;a=p.parent;old=a/'Zone80FreshwaterAudioReview02'
def sha(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
d=p/'data'/'sound';q=json.loads((d/'zone-report.json').read_text());loop=json.loads((p/'river-loop-report.json').read_text())
assert sha(d/'river.ogg')==loop['output_sha256']
assert loop['seam_delta']<.02 and loop['edge_rms_ratio']<1.5
m=json.loads((old/'audio-manifest.json').read_text())
for item in m[1:]:
 assert sha(d/item['local_filename'])==item['sha256']
m[0].update(local_filename='river.ogg',source_audio_sha256=m[0]['sha256'],sha256=sha(d/'river.ogg'),duration_s=loop['duration_s'],bytes=(d/'river.ogg').stat().st_size,changes='2.5s equal-power cyclic overlap and rotated quiet seam; Vorbis re-encode. Volume reduced in world-local config only.')
(p/'audio-manifest.json').write_text(json.dumps(m,indent=2))
s=(old/'data'/'sound'/'CREDITS.txt').read_text(encoding='utf-8')
(d/'CREDITS.txt').write_text(s+'\nRiver derivative: 2.5 s cyclic crossfade, rotated seamless-loop candidate, re-encoded Ogg Vorbis; game gain reduced separately. Original public-domain recording unchanged in audio02.\n',encoding='utf-8')
# Source-validated coverage by independent per-block predicate, plus source type counts.
b=a/'Zone80NativeWater03';f=np.memmap(b/'NativeMaskShore11Review01'/'geometry-flags.u8',dtype='u1',mode='r',shape=(8192,8192))[::-1];w=np.memmap(b/'NativeRiverBanks15Review01'/'water-centers.u8',dtype='u1',mode='r',shape=f.shape)[::-1]
rows=json.loads((d/'frog-zones.txt').read_text());pts=np.array([v for _,vs in rows for v in vs],dtype=np.int64)
seen=np.zeros((2,1024,1024),bool)
for k in (1,2):
 xy=pts[pts[:,2]==k,:2];xx=xy[:,0]//10;yy=xy[:,1]//10
 assert len(set(zip(yy//8,xx//8)))==len(xy)
 seen[k-1,yy//8,xx//8]=True
 ff=f[yy,xx];ww=w[yy,xx]!=0
 if k==1:assert np.all((ff&2!=0)&(ff&5==0)&ww)
 else:
  assert np.all((ff&4!=0)|((ff&1!=0)&ww))
  lake_only=int(np.count_nonzero((ff&1!=0)&(ff&4==0)))
  wetland=int(np.count_nonzero(ff&4!=0))
  assert lake_only+wetland==len(xy)
# full-grid independent coverage, bounded strip processing
for by in range(0,1024,32):
 v=f[by*8:(by+32)*8];wet=w[by*8:(by+32)*8]!=0
 for k,mask in ((1,(v&2!=0)&(v&5==0)&wet),(2,(v&4!=0)|((v&1!=0)&wet))):
  expected=mask.reshape(32,8,1024,8).any(axis=(1,3))
  assert np.array_equal(expected,seen[k-1,by:by+32])
assert len(pts)==q['counts']['1']+q['counts']['2']
# Retain tested script paths and calls. Suppress repeated silent zone logging.
sq=(a/'Zone80RiverBanksAudioQ3Review01'/'Build01'/'package-files'/'data'/'sound'/'fn_frogAmbience.sqf').read_text()
assert 'private _same = _bestKind == _kind' in sq
sq=sq.replace('private _same = _bestKind == _kind && {_kind > 0} && {count _anchor == 3} &&\n            {_pos distance _anchor <= ([0,80,100] select _kind)};', 'private _same = (_bestKind == 0 && {_kind == 0}) || {_bestKind == _kind && {_kind > 0} && {count _anchor == 3} &&\n            {_pos distance _anchor <= ([0,80,100] select _kind)}};')
assert '(_bestKind == 0 && {_kind == 0})' in sq
sq=sq.replace('marsh chorus has priority','closed-water chorus has priority')
(d/'fn_frogAmbience.sqf').write_text(sq,encoding='utf-8')
s=(old/'config.cpp').read_text(encoding='utf-8-sig')
assert s.count('volumeFactor = 0.32;')==1
s=s.replace('volumeFactor = 0.32;','volumeFactor = 0.12;')
for name in re.findall(r'#include\s*"([^"]+)"',s):
 shutil.copy2(old/name,p/name)
(p/'config.cpp').write_text(s,encoding='utf-8')
conv=Path(r'C:\Program Files (x86)\Steam\steamapps\common\Arma 3 Tools\CfgConvert\CfgConvert.exe')
for mode,source,dest in [('-bin','config.cpp','config.bin'),('-txt','config.bin','readback.cpp')]:
 subprocess.run([str(conv),mode,'-dst',str(p/dest),str(p/source)],check=True,cwd=p)
rb=(p/'readback.cpp').read_text(encoding='utf-8-sig')
assert 'Z80_Freshwater_River_Set' in rb and 'frogAmbience' in rb
assert all(v not in rb for v in ('Sea_SoundSet','Coast_SoundSet','Z80_Freshwater_Frogs_Set'))
match=re.search(r'class Z80_Freshwater_River_Set\s*\{([^}]*\}[^}]*?)\};',rb,re.S)
# Separate check for gain token because the readback has nested soundShaders arrays.
match=re.search(r'volumeFactor\s*=\s*([0-9.]+)\s*;',rb[rb.index('class Z80_Freshwater_River_Set'):])
assert match and abs(float(match.group(1))-.12)<1e-6
report=dict(status='AUDIO03_SOURCE_AND_CONFIG_PASS',solo=q['counts']['1'],chorus=q['counts']['2'],chorus_lake_only=lake_only,chorus_wetland_or_overlap=wetland,all_80m_eligible_blocks_covered=True,config_sha256=sha(p/'config.bin'),script_sha256=sha(d/'fn_frogAmbience.sqf'),index_sha256=sha(d/'frog-zones.txt'),river_sha256=sha(d/'river.ogg'),river_gain=.12,actual_audio_runtime='NOT RUN')
(p/'config-result.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
