[] spawn {
    waitUntil {uiSleep 0.25; !isNull player && {!isNull findDisplay 46}};
    if (toLower worldName != "zone80" || {worldSize != 81920}) exitWith {hint "Wrong map"; diag_log "Z80_DUCK_DENSE_QA|WRONG_WORLD";};
        player allowDamage false;
    setDetailMapBlendPars [150,500];
    setDate [2035,6,24,12,0];
    0 setOvercast 0;
    0 setFog 0;
    forceWeatherChange;
    setTimeMultiplier 0.1;
    player switchCamera "INTERNAL";
    setViewDistance 4500;
    setObjectViewDistance 2500;
    Z80_QA_sites = [
        ["Audio: river (solo frog)", [40340,41540], [40355,41555]],
        ["Audio: marsh (chorus)", [36200,4440], [36225,4455]],
        ["Audio: dry land", [40000,40000], [40000,40000]],
        ["Audio: lake (chorus)", [1340,32760], [1315,32755]],
        ["Screenshot river", [40320,41520], [40312.4,41636.4]],
        ["New fixed-ocean water", [49780,60], [49820,100]],
        ["Shallow wetland", [36240,4360], [36240,4440]],
        ["Remaining dry mapped water", [49740,120], [49800,120]],
        ["Steep bank corrected - owner site", [36240,4360], [36240,4440]],
        ["Steep bank corrected - wetland 2", [31080,7780], [31120,7780]],
        ["Steep bank corrected - lake", [1100,32780], [1340,32780]]
    ];
    Z80_QA_fnc_jump = {
        params ["_p", ["_look", []]];
        private _x = (_p select 0) max 1 min (worldSize - 1);
        private _y = (_p select 1) max 1 min (worldSize - 1);
        private _xy = [_x,_y];
        private _ground = getTerrainHeightASL _xy;
        private _z = if (surfaceIsWater _xy) then {_ground max 0} else {_ground};
        player setVelocity [0,0,0];
        player setPosASL [_x,_y,_z + 0.1];
        player setVelocity [0,0,0];
        if (count _look >= 2) then {player setDir (_xy getDir _look);};
        openMap false;
        hintSilent format ["Terrain: %1 m ASL | water: %2",_ground,surfaceIsWater _xy];
        diag_log format ["Z80_DUCK_DENSE_QA|JUMP|height=%1|water=%2",_ground,surfaceIsWater _xy];
    };
    addMissionEventHandler ["MapSingleClick", {
        params ["_units","_pos","_alt","_shift"];
        [_pos] call Z80_QA_fnc_jump;
        true
    }];
    {
        _x params ["_label","_spawn","_target"];
        private _m = createMarkerLocal [format ["Z80_HYDRO_%1",_forEachIndex],_target];
        _m setMarkerTypeLocal "mil_dot";
        _m setMarkerColorLocal "ColorBlue";
        _m setMarkerTextLocal format ["%1. %2",_forEachIndex+1,_label];
        player addAction [format ["QA: %1",_label],{
            params ["_target","_caller","_id","_args"];
            _args call Z80_QA_fnc_jump;
        },[_spawn,_target],1.5,false,true];
        diag_log format ["Z80_DUCK_DENSE_QA|SITE|%1|height=%2|water=%3|surface=%4",_label,getTerrainHeightASL _target,surfaceIsWater _target,surfaceType _target];
    } forEach Z80_QA_sites;
    player addAction ["QA: ground information",{
        private _p = getPosWorld player;
        hint format ["Terrain ASL: %1 m\nWater: %2\nSurface: %3",getTerrainHeightASL _p,surfaceIsWater _p,surfaceType _p];
    },nil,1.5,false,true];
    {
        _x params ["_label","_pars"];
        player addAction [format ["Detail: %1",_label],{
            params ["_target","_caller","_id","_args"];
            _args params ["_label","_pars"];
            setDetailMapBlendPars _pars;
            hintSilent format ["Detail %1 | FPS %2",_label,round diag_fps];
            diag_log format ["Z80_DUCK_DENSE_QA|BLEND|%1|%2|FPS=%3",_label,_pars,diag_fps];
        },[_label,_pars],1.3,false,true];
    } forEach [["default",[-1,-1]],["150-500 m",[150,500]],["300-1000 m",[300,1000]],["600-1500 m",[600,1500]]];
    {
        _x params ["_label","_mode"];
        player addAction [format ["Time: %1",_label],{
            params ["_target","_caller","_id","_mode"];
            private _sun = date call BIS_fnc_sunriseSunsetTime;
            private _t = switch (_mode) do {
                case 0: {(_sun select 0) - 0.2};
                case 1: {12};
                case 2: {(_sun select 1) + 0.2};
                case 3: {0};
                case 4: {((daytime + 1) mod 24)};
                default {((daytime + 23) mod 24)};
            };
            _t = (_t + 24) mod 24;
            private _minutes = (round (_t * 60)) mod 1440;
            private _d = date;
            _d set [3,floor (_minutes / 60)];
            _d set [4,_minutes mod 60];
            setDate _d;
            hintSilent format ["Time %1 | sunrise %2 | sunset %3",date,_sun select 0,_sun select 1];
            diag_log format ["Z80_DUCK_DENSE_QA|TIME|%1|sun=%2",date,_sun];
        },_mode,3,false,true];
    } forEach [["Dawn",0],["Noon",1],["Dusk",2],["Night",3],["+1 hour",4],["-1 hour",5]];

    private _rows = call compile preprocessFileLineNumbers "pilot.sqf";
    Z80_DuckObjects = [];
    private _bad = 0;
    private _collision = 0;
    {
        _x params ["_path","_pos","_dir"];
        private _p = _pos select [0,2]; diag_log format ["Z80_DUCK_DENSE_QA|PROBE|%1|water=%2|terrain=%3|path=%4",_p,surfaceIsWater _p,getTerrainHeightASL _p,_path];
        if (!surfaceIsWater _p) then {_bad = _bad + 1;} else {
            private _o = createSimpleObject [_path,_pos,true];
            if (isNull _o) then {_bad = _bad + 1; diag_log format ["Z80_DUCK_DENSE_QA|CREATE_FAILED|%1",_path];} else {
                _o setVectorDirAndUp [[sin _dir,cos _dir,0],[0,0,1]];
                _o setPosWorld _pos;
                Z80_DuckObjects pushBack _o;
                private _actual = getPosWorld _o;
                if (_actual distance _pos > 0.02) then {_bad = _bad + 1;};
                private _hits = lineIntersectsSurfaces [_pos vectorAdd [0,0,1],_pos vectorAdd [0,0,-0.05],objNull,objNull,true,10,"GEOM","NONE"];
                if ((_hits findIf {(_x select 2) isEqualTo _o || {(_x select 3) isEqualTo _o}}) >= 0) then {_collision = _collision + 1;};
                diag_log format ["Z80_DUCK_DENSE_QA|OBJECT|model=%1|pos=%2|bbox=%3",_path,_actual,boundingBoxReal _o];
            };
        };
    } forEach _rows;
    player addAction ["Duckweed: toggle visibility",{
        private _hide = !(missionNamespace getVariable ["Z80_DuckHidden",false]);
        missionNamespace setVariable ["Z80_DuckHidden",_hide];
        {_x hideObject _hide;} forEach Z80_DuckObjects;
    },nil,4,false,true];
    player addAction ["Duckweed: bank view",{
        [[36180,4500],[36220,4500]] call Z80_QA_fnc_jump;
    },nil,4,false,true];
    [[36180,4500],[36220,4500]] call Z80_QA_fnc_jump;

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
    Z80_DuckControl = createSimpleObject ["z\zone80_duckweed\models\medium.p3d",_dry,true];
    Z80_DuckControl setPosWorld _dry;
    Z80_DuckControl hideObject true;
    player addAction ["Duckweed: dry control toggle",{
        private _show = !(missionNamespace getVariable ["Z80_DuckControlVisible",false]);
        missionNamespace setVariable ["Z80_DuckControlVisible",_show];
        Z80_DuckControl hideObject (!_show);
        hintSilent "Dry control is at the bank spawn; look down or step back.";
    },nil,4,false,true];
    player addAction ["Duckweed: close camera (15 s)",{
        if (missionNamespace getVariable ["Z80_DuckCameraBusy",false]) exitWith {};
        missionNamespace setVariable ["Z80_DuckCameraBusy",true];
        [] spawn {
            private _cam = "camera" camCreate [36212,4492,5];
            _cam cameraEffect ["internal","back"];
            _cam camSetTarget [36220,4500,0];
            _cam camSetFov 0.65;
            _cam camCommit 0;
            uiSleep 15;
            _cam cameraEffect ["terminate","back"];
            camDestroy _cam;
            missionNamespace setVariable ["Z80_DuckCameraBusy",false];
        };
    },nil,4,false,true];
    diag_log format ["Z80_DUCK_DENSE_QA|READY|count=%1|bad=%2|geomHits=%3|fps=%4",count Z80_DuckObjects,_bad,_collision,diag_fps];
    hint "Duckweed review: M click teleport; scroll for time, bank view and toggle.";
};
