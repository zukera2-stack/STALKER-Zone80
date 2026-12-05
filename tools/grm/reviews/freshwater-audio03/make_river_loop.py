from pathlib import Path
import sys,ctypes as C,os,json,hashlib
import numpy as np
p=Path(__file__).parent
src=p.parent/'Zone80FreshwaterAudioReview02'/'data'/'sound'/'river.ogg'
dst=p/'data'/'sound'/'river.ogg'
def sha(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
assert sha(src)=='6cab6c85a0b9159aa9e98f30bef16e5f8976a3154d8cec4e00925aac21289f0b'
libdir=r'C:\Program Files\Blender Foundation\Blender 5.2\blender.shared'
dllsearch=os.add_dll_directory(libdir)
lib=C.CDLL(str(Path(libdir)/'sndfile.dll'))
class Info(C.Structure):
 _fields_=[('frames',C.c_int64),('samplerate',C.c_int),('channels',C.c_int),('format',C.c_int),('sections',C.c_int),('seekable',C.c_int)]
lib.sf_open.argtypes=[C.c_char_p,C.c_int,C.POINTER(Info)];lib.sf_open.restype=C.c_void_p
lib.sf_close.argtypes=[C.c_void_p];lib.sf_close.restype=C.c_int
lib.sf_readf_float.argtypes=[C.c_void_p,C.POINTER(C.c_float),C.c_int64];lib.sf_readf_float.restype=C.c_int64
lib.sf_writef_float.argtypes=lib.sf_readf_float.argtypes;lib.sf_writef_float.restype=C.c_int64
lib.sf_format_check.argtypes=[C.POINTER(Info)];lib.sf_format_check.restype=C.c_int
lib.sf_strerror.argtypes=[C.c_void_p];lib.sf_strerror.restype=C.c_char_p
lib.sf_command.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_int];lib.sf_command.restype=C.c_int
def read(f):
 info=Info();h=lib.sf_open(os.fsencode(f),0x10,C.byref(info))
 assert h,lib.sf_strerror(None)
 try:
  x=np.empty((info.frames,info.channels),dtype=np.float32)
  assert lib.sf_readf_float(h,x.ctypes.data_as(C.POINTER(C.c_float)),len(x))==len(x)
 finally:assert lib.sf_close(h)==0
 return x,info.samplerate
x,sr=read(src);assert sr==44100 and x.shape[1]==2 and np.isfinite(x).all()
L=round(2.5*sr);w=np.linspace(0,np.pi/2,L,dtype=np.float64)[:,None]
y=np.concatenate([x[L:-L],x[-L:]*np.cos(w)+x[:L]*np.sin(w)],axis=0).astype(np.float32)
assert np.array_equal(y[0],x[L]) and np.array_equal(y[-1],x[L-1]) and np.isfinite(y).all()
peak=float(np.max(np.abs(y)))
gain=min(1.,.85/max(peak,1e-12));y*=gain
# The encoded file may have a small boundary discontinuity even when the PCM is cyclic.
# Test quiet cuts, not arbitrary truncation or a silence gap; retain the internal crossfade.
def encode(f,v):
 info=Info(len(v),sr,2,0x200000|0x0060,0,0)
 assert lib.sf_format_check(C.byref(info))
 h=lib.sf_open(os.fsencode(f),0x20,C.byref(info));assert h,lib.sf_strerror(None)
 try:
  quality=C.c_double(.8);lib.sf_command(h,0x1300,C.byref(quality),C.sizeof(quality))
  for start in range(0,len(v),4096):
   chunk=np.ascontiguousarray(v[start:start+4096]);assert lib.sf_writef_float(h,chunk.ctypes.data_as(C.POINTER(C.c_float)),len(chunk))==len(chunk)
 finally:assert lib.sf_close(h)==0

def rms(v):return float(np.sqrt(np.mean(v.astype(np.float64)**2)))
# Choose positions with small PCM sample transition, locally stable energy, and no near silence.
N=len(y);win=round(.025*sr);base=rms(y);candidates=[]
for i in range(win,N-win,127):
 a0=rms(y[i-win:i]);a1=rms(y[i:i+win]);delta=float(np.max(np.abs(y[i]-y[i-1])))
 if min(a0,a1)>=base*.45 and max(a0,a1)<=base*1.35 and max(a0,a1)/min(a0,a1)<1.25:
  candidates.append((delta+abs(a0-a1)*.1,i))
assert candidates
# Include several separated candidates plus the unrotated original crossfade.
cuts=[0]
for _,i in sorted(candidates):
 if all(min(abs(i-j),N-abs(i-j))>=sr*.25 for j in cuts):cuts.append(i)
 if len(cuts)==10:break
trials=[];best=None
for i in cuts:
 v=np.concatenate([y[i:],y[:i]],axis=0);trial=p/'river-loop-trial.ogg'
 encode(trial,v);decoded,sr2=read(trial);assert sr2==sr and decoded.shape==y.shape and np.isfinite(decoded).all()
 seam=float(np.max(np.abs(decoded[0]-decoded[-1])));step=float(np.quantile(np.abs(np.diff(decoded,axis=0)),.99))
 level0=rms(decoded[:win]);level1=rms(decoded[-win:]);ratio=max(level0,level1)/max(1e-12,min(level0,level1));
 score=seam+abs(level0-level1)*.25
 trials.append(dict(cut=i,seam_delta=seam,internal_step_p99=step,edge_rms_ratio=ratio,score=score))
 if ratio<=1.5 and min(level0,level1)>=base*.3 and (best is None or score<best[0]):
  best=(score,i,trial.read_bytes(),trials[-1])
assert best is not None
assert best[3]['seam_delta']<=.02,best[3]
dst.write_bytes(best[2]);trial.unlink()
d,sr2=read(dst);assert sr2==sr and d.shape==y.shape and np.isfinite(d).all()
steps=np.abs(np.diff(d,axis=0));seam=float(np.max(np.abs(d[0]-d[-1])));limit=float(np.quantile(steps,.999))
assert seam<=limit and float(np.max(np.abs(d)))<1
report=dict(status='VORBIS_LOOP_DECODE_PASS',source_sha256=sha(src),output_sha256=sha(dst),duration_s=len(d)/sr,source_duration_s=len(x)/sr,channels=2,sample_rate=sr,crossfade_s=L/sr,peak=float(np.max(np.abs(d))),rms=rms(d),seam_delta=seam,internal_step_p999=limit,original_seam_delta=float(np.max(np.abs(x[0]-x[-1]))),gain=gain,config_gain_old=.32,config_gain_new=.12,config_gain_delta_db=20*np.log10(.12/.32),cut_sample=best[1],trials=trials,edge_rms_ratio=best[3]['edge_rms_ratio'],audible_acceptance='NOT RUN')
(p/'river-loop-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
