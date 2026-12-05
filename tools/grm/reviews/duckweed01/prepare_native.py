from pathlib import Path
import json,hashlib,shutil,subprocess
root=Path(__file__).parent;a=root.parent
source=a/'Zone80DuckweedReview01';s=source/'asset'/'zone80_duckweed'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
prior=a/'Zone80RiverBanksAudioQ3Review02'/'Build01'/'@Zone80'/'addons'/'zone80.pbo'
assert sha(prior)=='14ea52719f2a621ca48ce52038b2e30472eb201973650d91a91ef6260ca49015'
stage=root/'stage';stage.mkdir();(stage/'models').mkdir();(stage/'data').mkdir()
for q in json.loads((source/'native-source-qc.json').read_text()):
 n=q['name']
 for sub,name,key in [('models',n+'.p3d','model_sha256'),('data',n+'_ca.paa','paa_sha256')]:
  f=s/sub/name;assert sha(f)==q[key];shutil.copy2(f,stage/sub/name)
shutil.copy2(source/'readback'/'config.bin',stage/'config.bin')
shutil.copy2(source/'readback'/'duckweed.rvmat',stage/'data'/'duckweed.rvmat')
plan=json.loads((source/'pilot-plan.local.json').read_text());rows=plan['instances'];assert len(rows)==32
r=root/'ManualQA01';r.mkdir();(r/'profiles').mkdir()
m=r/'DuckweedQA.zone80'
shutil.copytree(a/'Zone80RiverBanksAudioQ3Review02'/'ManualAudioQA03'/'HydroAudio.zone80',m)
init=(m/'init.sqf').read_text(encoding='utf-8-sig').replace('Z80_AUDIO03_QA','Z80_DUCK_QA')
# Keep the already-tested controls, remove unrelated initial audio tour.
i=init.index('    // Brief engine smoke test')
init=init[:i]+'''
    private _rows = call compile preprocessFileLineNumbers "pilot.sqf";
    Z80_DuckObjects = [];
    private _bad = 0;
    private _collision = 0;
    {
        _x params ["_path","_pos","_dir"];
        private _p = _pos select [0,2];
        if (!surfaceIsWater _p) then {_bad = _bad + 1;} else {
            private _o = createSimpleObject [_path,_pos,true];
            if (isNull _o) then {_bad = _bad + 1;} else {
                _o setVectorDirAndUp [[sin _dir,cos _dir,0],[0,0,1]];
                _o setPosWorld _pos;
                Z80_DuckObjects pushBack _o;
                private _actual = getPosWorld _o;
                if (_actual distance _pos > 0.02) then {_bad = _bad + 1;};
                private _hits = lineIntersectsSurfaces [_pos vectorAdd [0,0,1],_pos vectorAdd [0,0,-0.05],objNull,objNull,true,10,"GEOM","NONE"];
                if ((_hits findIf {(_x select 2) isEqualTo _o || {(_x select 3) isEqualTo _o}}) >= 0) then {_collision = _collision + 1;};
                diag_log format ["Z80_DUCK_QA|OBJECT|model=%1|pos=%2|bbox=%3",_path,_actual,boundingBoxReal _o];
            };
        };
    } forEach _rows;
    player addAction ["Duckweed: toggle visibility",{
        private _hide = !(missionNamespace getVariable ["Z80_DuckHidden",false]);
        missionNamespace setVariable ["Z80_DuckHidden",_hide];
        {_x hideObject _hide;} forEach Z80_DuckObjects;
    },nil,4,false,true];
    player addAction ["Duckweed: bank view",{
        [[36200,4440],[36240,4480]] call Z80_QA_fnc_jump;
    },nil,4,false,true];
    player addAction ["Duckweed: overhead view",{
        player setPosASL [36240,4480,18];
        player setVelocity [0,0,0];
    },nil,3,false,true];
    [[36200,4440],[36240,4480]] call Z80_QA_fnc_jump;
    diag_log format ["Z80_DUCK_QA|READY|count=%1|bad=%2|geomHits=%3|fps=%4",count Z80_DuckObjects,_bad,_collision,diag_fps];
    hint "Duckweed review: M click teleport; scroll for time, bank view and toggle.";
};
'''
# overhead teleport would fall under gravity; omit this misleading control.
i=init.index('    player addAction ["Duckweed: overhead view"')
j=init.index('    [[36200,4440],[36240,4480]] call Z80_QA_fnc_jump;',i)
init=init[:i]+init[j:]
(m/'init.sqf').write_text(init,encoding='utf-8')
data=[[r'z\zone80_duckweed\models'+'\\'+v['model']+'.p3d',[round(v[k],5) for k in ('x','y','z_asl')],round(v['azimuth'],3)] for v in rows]
(m/'pilot.sqf').write_text(json.dumps(data,separators=(',',':')).replace('\\\\','\\'),encoding='ascii')
(r/'autotest.cfg').write_text('class TestMissions { class Duckweed01 { campaign=""; mission="'+str(m)+'"; }; };',encoding='ascii')
print('STAGE_AND_MISSION_READY',flush=True)
