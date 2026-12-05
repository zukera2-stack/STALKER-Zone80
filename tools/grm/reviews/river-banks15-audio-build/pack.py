from pathlib import Path
import hashlib,json,subprocess,shutil
root=Path(__file__).parent;a=root.parent;build=root/'Build01'
src=build/'vfs'/'z'/'zone80';stage=build/'package-files'
prior=a/'Zone80SteepBankQ3Review01'/'Build01';audio=a/'Zone80FreshwaterAudioReview02'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
pins=json.loads((prior/'package-input.json').read_text())['files']
q=json.loads((build/'binarize.json').read_text())
assert q['exit']==0 and all(q[k] for k in ('shared_preserved','source_preserved','installed_preserved'))
assert sha(stage/'zone80.wrp')==sha(build/'binary'/'zone80.wrp')
assert sha(audio/'config.bin')=='8b443cc00d0e900a0819976a2b29cdeb9c8794c18f2797969f2f3e2d8f175314'
shutil.copy2(audio/'config.bin',stage/'config.bin')
d=stage/'data'/'sound';d.mkdir()
names=['river.ogg','frog_solo.ogg','frog_chorus.ogg','frog-zones.txt','CREDITS.txt','fn_frogAmbience.sqf']
for name in names:shutil.copy2(audio/'data'/'sound'/name,d/name)
# Addon paths must not start with a backslash (BIKI playSound3D); add runtime logging.
p=d/'fn_frogAmbience.sqf';s=p.read_text()
s=s.replace('private _index = createHashMapFromArray _rows;','private _index = createHashMapFromArray _rows; diag_log format ["Z80_FROG|READY|tiles=%1",count _rows];')
s=s.replace('_id = -1; _kind = _bestKind; _anchor = _best; _nextSolo = diag_tickTime + 2 + random 4;','_id = -1; _kind = _bestKind; _anchor = _best; _nextSolo = diag_tickTime + 2 + random 4; diag_log format ["Z80_FROG|ZONE|kind=%1|twilight=%2|daytime=%3",_kind,_twilight,daytime];')
s=s.replace('_endSolo = diag_tickTime + 9.3;','diag_log format ["Z80_FROG|PLAY|solo|id=%1",_id]; _endSolo = diag_tickTime + 9.3;')
s=s.replace('0,true,true];','0,true,true]; diag_log format ["Z80_FROG|PLAY|chorus|id=%1",_id];')
p.write_text(s,encoding='utf-8')
manifest={str(p.relative_to(stage)):sha(p) for p in stage.rglob('*') if p.is_file()}
changed=sorted(p for p in pins if pins[p]!=manifest[p]);added=sorted(set(manifest)-set(pins))
assert changed==['config.bin','zone80.wrp'] and len(added)==6 and len(manifest)==988
assert set(added)=={'data\\sound\\'+x for x in names}
(build/'package-input.json').write_text(json.dumps(dict(status='PREPARED_BINARY_PACKAGE',prefix=r'z\zone80',files=manifest),indent=2))
(build/'package-delta.json').write_text(json.dumps(dict(changed=changed,added=added,unchanged=980,satellite_exact=326,rvmat_binary_reused=324),indent=2))
pc=root/'packer';pc.mkdir()
old=a/'Zone80NativeWater03'/'Build01'/'pack'
for n in ['NativeAssets.csproj','NuGet.Config','Program.cs']:shutil.copy2(old/n,pc/n)
p=pc/'Program.cs';s=p.read_text(encoding='utf-8-sig');s=s.replace('entries.Count==982','entries.Count==988').replace('required?.Length==42&&required.All(n=>n.StartsWith("A3_"))','required?.Length==43&&required.Contains("A3_Sounds_F")&&required.All(n=>n.StartsWith("A3_"))')
assert 'entries.Count==988' in s and 'required?.Length==43' in s
p.write_text(s)
binroot=Path(r'D:\Zone80\Production\S04_03\V04Review_20261129\native-own-world-fixture\bin\Debug\net11.0')
subprocess.run(['dotnet','build',str(pc/'NativeAssets.csproj'),'--configfile',str(pc/'NuGet.Config'),'-p:GrmBin='+str(binroot),'--verbosity','quiet'],check=True)
subprocess.run(['dotnet',str(pc/'bin'/'Debug'/'net11.0'/'NativeAssets.dll'),str(src),str(build)],check=True)
r=json.loads((build/'package-result.json').read_text())
assert r['entries']==988 and r['world']['changed_heights']==0 and r['world']['material_exact']
assert sha(prior/'@Zone80'/'addons'/'zone80.pbo')=='dfcd8e893004d04ae252d6d668f86d3c0f3708989879d4f4993f3b3b2327634e'
print('BANK15_AUDIO_PBO_VERIFIED',r['sha256'],flush=True)
