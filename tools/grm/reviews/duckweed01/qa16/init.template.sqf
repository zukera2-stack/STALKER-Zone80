// QA16: same-session paired renderer benchmark. Pilot only.
[] spawn {
 waitUntil {uiSleep 0.1; !isNull player && {!isNull findDisplay 46}};
 if (toLower worldName != "zone80") exitWith {diag_log "Z80_AB FAIL world"; endMission "LOSER"};
 player allowDamage false;
 setDate [2035,6,24,12,0];
 0 setOvercast 0.05; 0 setFog 0; 0 setWaves 0; forceWeatherChange;
 setViewDistance 1500; setObjectViewDistance 1000;
 private _rows=call compile preprocessFileLineNumbers "layout.sqf";
 private _samples=call compile preprocessFileLineNumbers "samples.sqf";
 private _dry={!(surfaceIsWater _x)} count _samples;
 if (_dry!=0 || {count _rows!=23}) exitWith {diag_log format ["Z80_AB FAIL dry=%1 rows=%2",_dry,count _rows]; endMission "LOSER"};
 private _a=[]; private _b=[];
 {
  _x params ["_name","_px","_py","_nf","_nv"];
  private _paths=[format ["z80_dw_compare14\models\%1.p3d",_name],format ["z80_dw_shore\models\%1.p3d",_name]];
  {
   private _o=createSimpleObject [_x,[_px,_py,0.035],true];
   if (!isNull _o) then {
    _o setVectorDirAndUp [[0,1,0],[0,0,1]];
    _o setPosWorld [_px,_py,0.035];
    _o hideObject true;
    if (_forEachIndex==0) then {_a pushBack [_o,_px,_py]} else {_b pushBack [_o,_px,_py]};
   };
  } forEach _paths;
 } forEach _rows;
 if (count _a!=23 || {count _b!=23}) exitWith {diag_log format ["Z80_AB FAIL create a=%1 b=%2",count _a,count _b]; endMission "LOSER"};
 private _bank=call compile preprocessFileLineNumbers "bank.sqf";
 player setPosASL [_bank#0,_bank#1,(getTerrainHeightASL _bank)+0.15];
 player enableSimulation false;
 private _cam="camera" camCreate [0,0,0];
 _cam cameraEffect ["INTERNAL","BACK"];
 showCinemaBorder false; _cam camSetFov 0.75;
 Z80_AB_SAMPLE=false; Z80_AB_TIMES=[]; Z80_AB_LAST=-1;
 Z80_AB_WAVES=false; Z80_AB_ACTIVE=[];
 private _eh=addMissionEventHandler ["EachFrame",{
  if (Z80_AB_WAVES) then {
   {_x params ["_o","_px","_py"];_o setPosASLW [_px,_py,0.035]} forEach Z80_AB_ACTIVE;
  };
  if (Z80_AB_SAMPLE) then {
   private _now=diag_tickTime;
   if (Z80_AB_LAST>=0) then {Z80_AB_TIMES pushBack (_now-Z80_AB_LAST)};
   Z80_AB_LAST=_now;
  };
 }];
 diag_log format ["Z80_AB READY a=%1 b=%2 samples=%3 dry=%4 resolution=%5 distance=%6 objectDistance=%7",count _a,count _b,count _samples,_dry,getResolution,viewDistance,getObjectViewDistance];
 private _views=call compile preprocessFileLineNumbers "camera_plan.sqf";
 private _failed=false;
 {
  _x params ["_view","_pos","_target","_waves"];
  _cam camSetPos (ASLToAGL _pos); _cam camSetTarget (ASLToAGL _target); _cam camCommit 0;
  Z80_AB_WAVES=_waves;
  0 setWaves (if (_waves) then {0.3} else {0});
  forceWeatherChange;
  private _order=if (_forEachIndex mod 2==0) then {[0,1,1,0]} else {[1,0,0,1]};
  {
   private _label=if (_x==0) then {"v14"} else {"v15"};
   private _active=if (_x==0) then {_a} else {_b};
   private _inactive=if (_x==0) then {_b} else {_a};
   {(_x#0) hideObject true} forEach _inactive;
   {(_x#0) hideObject false} forEach _active;
   Z80_AB_ACTIVE=_active;
   if (!_waves) then {{_x params ["_o","_px","_py"];_o setPosWorld [_px,_py,0.035]} forEach _active};
   if (({isObjectHidden (_x#0)} count _active)!=0 || {({isObjectHidden (_x#0)} count _inactive)!=23}) then {_failed=true};
   uiSleep 1.5;
   Z80_AB_TIMES=[]; Z80_AB_LAST=-1; Z80_AB_SAMPLE=true;
   uiSleep 4;
   Z80_AB_SAMPLE=false;
   private _times=+Z80_AB_TIMES;
   private _n=count _times;
   if (_n<15) then {_failed=true;diag_log format ["Z80_AB FAIL too_few_frames %1 %2 %3",_view,_label,_n]} else {
    private _total=0; {_total=_total+_x} forEach _times;
    _times sort true;
    private _median=_times#(floor (_n/2));
    private _p95=_times#((ceil (_n*0.95))-1);
    diag_log format ["Z80_AB SAMPLE view=%1 variant=%2 order=%3 n=%4 fps=%5 median_ms=%6 p95_ms=%7",_view,_label,_forEachIndex,_n,_n/_total,1000*_median,1000*_p95];
   };
   if (_forEachIndex<2) then {diag_log format ["Z80_AB SHOT %1 %2 %3",_view,_label,screenshot format ["Z80_AB16_%1_%2.png",_view,_label]]};
  } forEach _order;
 } forEach _views;
 Z80_AB_SAMPLE=false; Z80_AB_WAVES=false;
 removeMissionEventHandler ["EachFrame",_eh];
 {deleteVehicle (_x#0)} forEach (_a+_b);
 _cam cameraEffect ["TERMINATE","BACK"]; camDestroy _cam;
 player enableSimulation true;
 diag_log format ["Z80_AB DONE failed=%1",_failed];
 uiSleep 1;
 endMission (if (_failed) then {"LOSER"} else {"END1"});
};