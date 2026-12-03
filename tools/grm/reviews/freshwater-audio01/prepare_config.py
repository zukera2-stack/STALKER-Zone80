from pathlib import Path
import re,json,hashlib,subprocess
p=Path(__file__).parent;a=p.parent
base=a/'Zone80SteepBankQ3Review01'/'Build01'/'vfs'/'z'/'zone80'/'config.cpp'
s=base.read_text(encoding='utf-8-sig')
assert s.count('class zone80: CAWorld')==1 and 'class EnvSounds' not in s
stock=Path(r'P:\a3\sounds_f\config.cpp').read_text(encoding='utf-8-sig',errors='strict')
sets=re.search(r'class CfgEnvSounds\s*\{\s*soundSetEnvironment\[\]\s*=\s*\{(.*?)\};',stock,re.S)
assert sets
names=re.findall(r'"([^"]+)"',sets.group(1))
assert len(names)==17 and set(['Sea_SoundSet','Coast_SoundSet'])<=set(names)
assert re.search(r'\bclass A3_Sounds_F\b',stock)
retained=[x for x in names if x not in ('Sea_SoundSet','Coast_SoundSet')]
new=retained+['Z80_Freshwater_River_Set','Z80_Freshwater_Frogs_Set']
env='\\n'.join(['class EnvSounds: CfgEnvSounds','{','    soundSetEnvironment[] = {'+', '.join('"'+x+'"' for x in new)+'};','};']).replace('\\n','\n')
s=s.replace('class CfgWorlds','class CfgEnvSounds;\nclass CfgWorlds',1)
needle='class zone80: CAWorld\n\t{'
assert needle in s
s=s.replace(needle,needle+'\n'+env,1)
s=s.replace('requiredAddons[] = { ', 'requiredAddons[] = { "A3_Sounds_F", ',1)
s+='\n'+(p/'freshwater.hpp').read_text()
# Expand existing local includes from pinned package input; stage config includes only.
for name in re.findall(r'#include\s*"([^"]+)"',s):
 q=base.parent/name
 assert q.is_file()
 (p/name).write_bytes(q.read_bytes())
(p/'config.cpp').write_text(s,encoding='utf-8')
assert '"Sea_SoundSet"' not in s and '"Coast_SoundSet"' not in s
assert len(new)==17
converter=Path(r'C:\Program Files (x86)\Steam\steamapps\common\Arma 3 Tools\CfgConvert\CfgConvert.exe')
out=p/'config.bin'
subprocess.run([str(converter),'-bin','-dst',str(out),str(p/'config.cpp')],check=True,cwd=p)
assert out.is_file() and out.stat().st_size>100
subprocess.run([str(converter),'-txt','-dst',str(p/'readback.cpp'),str(out)],check=True,cwd=p)
rb=(p/'readback.cpp').read_text(encoding='utf-8-sig')
assert 'Z80_Freshwater_River_Set' in rb and 'Z80_Freshwater_Frogs_Set' in rb
assert 'Sea_SoundSet' not in rb and 'Coast_SoundSet' not in rb
report=dict(status='CONFIG_CONVERT_READBACK_PASS',retained_soundsets=retained,removed=['Sea_SoundSet','Coast_SoundSet'],added=new[-2:],config_bin_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),geometry_changed=False,runtime='NOT RUN')
(p/'config-result.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
