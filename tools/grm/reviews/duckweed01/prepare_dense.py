from pathlib import Path
import struct,json,math,hashlib,shutil,functools
p=Path(__file__).parent;a=p.parent
old=a/'Zone80DuckweedNativeQA01';src=a/'Zone80NativeWater03'
flags=src/'NativeMaskShore11Review01'/'geometry-flags.u8'
water=src/'NativeRiverBanks15Review01'/'water-centers.u8'
height=src/'NativeRiverBanks15Review01'/'candidate-height.f32'
def sha(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
for f,h in [(flags,'b30d23cec539c81181467e6a5cf9a9f917d60fccac41f99d61141b00497fc140'),(water,'1b395ec488e8840f1ddbf9effbea922a3877822acb7d96463fae60c4857d2e19'),(height,'8b041bbd5e45d079026777b3e12804b1f04c1ab454bd0c332f6a8e1bee427c83')]:
 assert sha(f)==h
with flags.open('rb') as ff,water.open('rb') as ww,height.open('rb') as hh:
 @functools.lru_cache(None)
 def cell(x,y):
  o=(8191-y)*8192+x;ff.seek(o);ww.seek(o);return ff.read(1)[0],ww.read(1)[0]
 @functools.lru_cache(None)
 def z(x,y):
  hh.seek((y*4096+x)*4);return struct.unpack('<f',hh.read(4))[0]
 def admit(x,y,r):
  for j in range(math.floor((y-r)/10),math.floor((y+r)/10)+1):
   for i in range(math.floor((x-r)/10),math.floor((x+r)/10)+1):
    f,w=cell(i,j)
    if not(f&4 and not(f&10) and w):return False
  return all(-1.4<=z(i,j)<=-.08 for j in range(math.floor((y-r)/20),math.floor((y+r)/20)+2) for i in range(math.floor((x-r)/20),math.floor((x+r)/20)+2))
 # grid is packed at 4.4m, square rotations only, water and terrain bounds checked conservatively.
 best=None
 for cy in range(4456,4519,4):
  for cx in range(36200,36281,4):
   rows=[(cx+4.4*i,cy+4.4*j) for j in range(-3,4) for i in range(-3,4) if admit(cx+4.4*i,cy+4.4*j,math.sqrt(8))]
   if len(rows)<24:continue
   banks=[]
   for y in range((cy//20)*20-40,(cy//20)*20+41,20):
    for x in range((cx//20)*20-40,(cx//20)*20+41,20):
     h=z(x//20,y//20);dist=math.hypot(x-cx,y-cy)
     if .35<=h<=8 and 13<=dist<=40:banks.append((dist,x,y,h))
   if not banks:continue
   bank=min(banks)
   score=len(rows)-.17*bank[0]-.02*math.hypot(cx-36240,cy-4480)
   if best is None or score>best[0]:best=(score,cx,cy,rows,bank)
 assert best
 _,cx,cy,rows,bank=best
 assert len(rows)<=49 and all(admit(x,y,math.sqrt(8)) for x,y in rows)
 # place each square without overlap; cardinal rotations keep extents fixed
 data=[[r'z\zone80_duckweed\models\medium.p3d',[round(x,3),round(y,3),.20],90*(i%4)] for i,(x,y) in enumerate(rows)]
 bankxy=[bank[1],bank[2]]
r=p/'ManualQA03';assert not r.exists();r.mkdir();(r/'profiles').mkdir()
m=r/'DuckweedQA.zone80';shutil.copytree(old/'ManualQA02'/'DuckweedQA.zone80',m)
def sq(v):return json.dumps(v,separators=(',',':')).replace('\\\\','\\')
(m/'pilot.sqf').write_text(sq(data),encoding='ascii')
s=(m/'init.sqf').read_text(encoding='utf-8-sig')
s=s.replace('Z80_DUCK_QA','Z80_DUCK_DENSE_QA')
s=s.replace('[[36200,4440],[36240,4480]]',sq([bankxy,[cx,cy]]))
needle='    diag_log format ["Z80_DUCK_DENSE_QA|READY'
i=s.index(needle)
s=s[:i]+'''
    {
        private _height = _x;
        player addAction [format ["Duckweed: height %1 cm",round (_height*100)],{
            params ["_target","_caller","_id","_h"];
            {private _p = getPosWorld _x; _p set [2,_h]; _x setPosWorld _p;} forEach Z80_DuckObjects;
            hintSilent format ["Duckweed ASL: %1 m",_h];
            diag_log format ["Z80_DUCK_DENSE_QA|HEIGHT|%1",_h];
        },_height,4,false,true];
    } forEach [0.035,0.2,0.5];
    // Isolated dry-land control: can distinguish water occlusion from material/face visibility.
    private _dry = getPosWorld player;
    _dry = _dry vectorAdd [0,0,0.65];
    Z80_DuckControl = createSimpleObject ["z\\zone80_duckweed\\models\\medium.p3d",_dry,true];
    Z80_DuckControl setPosWorld _dry;
    Z80_DuckControl hideObject true;
    player addAction ["Duckweed: dry control toggle",{
        private _show = !(missionNamespace getVariable ["Z80_DuckControlVisible",false]);
        missionNamespace setVariable ["Z80_DuckControlVisible",_show];
        Z80_DuckControl hideObject (!_show);
        hintSilent "Dry control is at the bank spawn; look down or step back.";
    },nil,4,false,true];
'''+s[i:]
# Python literal backslash in SQF string above must not become escape sequences.
assert 'z\\zone80_duckweed\\models\\medium.p3d' in s
(m/'init.sqf').write_text(s,encoding='utf-8')
(r/'autotest.cfg').write_text('class TestMissions { class Duckweed03 { campaign=""; mission="'+str(m)+'"; }; };',encoding='ascii')
report=dict(status='DENSE_VISUAL_DIAGNOSTIC_PREPARED',count=len(rows),footprint_m2=round((6*4.4+4)**2,2),opaque_area_m2=round(len(rows)*16*.621525764465332,2),old_opaque_area_m2=round(14*4*.40531253814697266+16*16*.621525764465332+2*64*.2523927688598633,2),bank_distance_m=round(bank[0],2),initial_height_asl=.2,diagnostic_heights=[.035,.2,.5],dry_control=True,map_unchanged=True,asset_pbo_unchanged=True,engine='NOT RUN')
(p/'dense-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
