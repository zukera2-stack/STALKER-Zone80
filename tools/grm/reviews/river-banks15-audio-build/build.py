from pathlib import Path
import hashlib,json,subprocess,shutil,time,ctypes
root=Path(__file__).parent;a=root.parent
build=root/'Build01';vfs=build/'vfs';src=vfs/'z'/'zone80'
prior=a/'Zone80SteepBankQ3Review01'/'Build01';old=a/'Zone80NativeWater03'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
receipt=json.loads((build/'source-receipt.json').read_text())
assert receipt['status']=='READY_FOR_NATIVE_BINARIZE'
assert all(sha(src/p)==h for p,h in receipt['source_files'].items())
assert receipt['wrp']['negative']==json.loads((old/'NativeRiverBanks15Review01'/'result.json').read_text())['negative_nodes']
pins=json.loads((prior/'package-input.json').read_text())['files']
assert all(sha(prior/'package-files'/p)==h for p,h in pins.items())
assert sha(prior/'@Zone80'/'addons'/'zone80.pbo')=='dfcd8e893004d04ae252d6d668f86d3c0f3708989879d4f4993f3b3b2327634e'
assert sha(old/'Build01'/'@Zone80'/'addons'/'zone80.pbo')=='ed54411c14576fbb5792db48286d203012bec5a779e72112670f01fa02340dc3'
tools=Path(r'C:\Program Files (x86)\Steam\steamapps\common\Arma 3 Tools')
exe=tools/'Binarize'/'binarize_x64.exe'
assert sha(exe)=='a1c69cd60bd9676ff51bb3c94d3193363d671f7f7cf7b62fd9260b10a8c52d81'
guard=[Path(r'P:\bin\config.bin'),Path(r'P:\buldozer.cfg'),tools/'Binarize'/'bin'/'config.cpp',tools/'Binarize'/'bin'/'config.bin']
shared={str(p):sha(p) for p in guard if p.is_file()}
installed=Path(r'P:\z\zone80')
oldpins=json.loads((a/'Zone80MainSource01'/'installation.json').read_text())['sha256']
assert all(sha(installed/p)==h for p,h in oldpins.items())
# D: local root gives binarize the new z/zone80 virtual path. Only stock dependency directories are junction references.
for name in ['a3','core','dta','dll']:
 dest=vfs/name;target=Path('P:/')/name
 assert target.is_dir() and not dest.exists()
 r=subprocess.run(['cmd','/c','mklink','/J',str(dest),str(target)],capture_output=True,timeout=10)
 assert r.returncode==0 and dest.is_dir(),(name,r.returncode)
# Keep bin config local (do not link shared bin directory).
if Path(r'P:\bin\config.bin').is_file():
 (vfs/'bin').mkdir();shutil.copy2(Path(r'P:\bin\config.bin'),vfs/'bin'/'config.bin')
binary=build/'binary';binary.mkdir()
args=[str(exe),'-always','-silent','-maxProcesses=1','-binpath='+str(exe.parent),r'-addon=a3\map_data',r'-addon=a3\sounds_f',str(src),str(binary),'*.wrp']
(build/'binarize-input.json').write_text(json.dumps(dict(args=args,cwd=str(vfs),shared=shared,source_sha256=receipt['wrp']['sha256']),indent=2))
class MemoryStatus(ctypes.Structure):
 _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(s,ctypes.c_ulonglong) for s in ('total','available','page_total','page_available','virtual_total','virtual_available','extended')]
def free_ram():
 m=MemoryStatus();m.length=ctypes.sizeof(m)
 if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):raise OSError('memory query')
 return m.available
assert free_ram()>=9*1024**3
(build/'resource-budget.json').write_text(json.dumps(dict(preflight_free=free_ram(),reserve=5*1024**3,budget=4*1024**3,reason='single process native compiler; monitor free RAM and abort own compiler if reserve violated'),indent=2))
start=time.monotonic()
print('BINARIZE_START',flush=True)
with (build/'binarize.log').open('wb') as log:
 ch=subprocess.Popen(args,cwd=str(vfs),stdout=log,stderr=subprocess.STDOUT)
 try:
  while ch.poll() is None:
   if free_ram()<5*1024**3:
    ch.kill();ch.wait();raise MemoryError('own binarize reserve guard')
   if time.monotonic()-start>1200:
    ch.kill();ch.wait();raise TimeoutError('own binarize time budget')
   time.sleep(2)
   if int(time.monotonic()-start)%20 in (0,1):print('BINARIZE_PROGRESS',int(time.monotonic()-start),'sec',flush=True)
 finally:
  if ch.poll() is None:ch.kill();ch.wait()
out=binary/'zone80.wrp'
result=dict(exit=ch.returncode,seconds=time.monotonic()-start,bytes=out.stat().st_size if out.exists() else 0,shared_preserved=all(sha(Path(p))==h for p,h in shared.items()),source_preserved=all(sha(src/p)==h for p,h in receipt['source_files'].items()),installed_preserved=all(sha(installed/p)==h for p,h in oldpins.items()),no_entry=(build/'binarize.log').read_text(encoding='utf-8',errors='replace').count('No entry'),virtual_root=str(vfs))
(build/'binarize.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
assert ch.returncode==0 and out.is_file() and out.open('rb').read(4)==b'OPRW' and result['shared_preserved'] and result['source_preserved'] and result['installed_preserved']
# Reuse unchanged config binary and all non-layer package entries. Replace masks, RVMAT, WRP only.
stage=build/'package-files';shutil.copytree(prior/'package-files',stage)
shutil.copy2(out,stage/'zone80.wrp')
print('BINARIZE_STAGE_READY',flush=True)