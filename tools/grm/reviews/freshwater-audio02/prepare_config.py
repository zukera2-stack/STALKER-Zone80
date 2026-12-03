from pathlib import Path
import json,hashlib,shutil,re,subprocess
p=Path(__file__).parent;a=p.parent;old=a/'Zone80FreshwaterAudioReview01'
# Existing 15 stock ambience + river; remove old global frog loop. Add local postInit.
s=(old/'config.cpp').read_text(encoding='utf-8-sig')
assert s.count('"Z80_Freshwater_Frogs_Set"')==1
s=s.replace(', "Z80_Freshwater_Frogs_Set"','')
for cls in ['Z80_Freshwater_Frogs_Shader','Z80_Freshwater_Frogs_Set']:
 s,n=re.subn(r'\s*class '+cls+r'\s*\{.*?\n    \};','',s,flags=re.S);assert n==1
s+='\nclass CfgFunctions { class Z80_Audio { class Freshwater { class frogAmbience { file = "z\\zone80\\data\\sound\\fn_frogAmbience.sqf"; postInit = 1; }; }; }; };\n'
for name in re.findall(r'#include\s*"([^"]+)"',s):
 shutil.copy2(old/name,p/name)
(p/'config.cpp').write_text(s,encoding='utf-8')
converter=Path(r'C:\Program Files (x86)\Steam\steamapps\common\Arma 3 Tools\CfgConvert\CfgConvert.exe')
for mode,source,dest in [('-bin','config.cpp','config.bin'),('-txt','config.bin','readback.cpp')]:
 subprocess.run([str(converter),mode,'-dst',str(p/dest),str(p/source)],check=True,cwd=p)
rb=(p/'readback.cpp').read_text(encoding='utf-8-sig')
assert 'Z80_Freshwater_River_Set' in rb and 'frogAmbience' in rb and 'postInit=1' in rb.replace(' ','')
assert all(v not in rb for v in ('Sea_SoundSet','Coast_SoundSet','Z80_Freshwater_Frogs_Set'))
(p/'config-result.json').write_text(json.dumps(dict(status='CFGCONVERT_READBACK_PASS',config_sha256=hashlib.sha256((p/'config.bin').read_bytes()).hexdigest(),runtime='NOT RUN',retained_stock_sets=15,global_frog_loop_removed=True,local_frog_postinit=True),indent=2))
print('CONFIG_PASS',flush=True)
