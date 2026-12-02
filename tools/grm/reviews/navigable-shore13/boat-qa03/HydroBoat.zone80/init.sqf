Z80_fnc_boatTest = {
 if (!isNil "Z80_boatRunning" && {Z80_boatRunning}) exitWith {};
 Z80_boatRunning=true;
 [] spawn {
  private _route = call compile preprocessFileLineNumbers "route.sqf";
  private _start = _route select 0;
  private _finish = _route select ((count _route)-1);
  private _minDepth=10000;
  private _bad=0;
  {
   private _a=_x;
   if (_forEachIndex < (count _route)-1) then {
    private _b=_route select (_forEachIndex+1);
    private _steps=ceil ((_a distance2D _b)/5);
    for "_i" from 0 to _steps do {
     private _f=_i/(_steps max 1);
     private _p=[(_a select 0)+_f*((_b select 0)-(_a select 0)),(_a select 1)+_f*((_b select 1)-(_a select 1))];
     private _d=-(getTerrainHeightASL _p);
     _minDepth=_minDepth min _d;
     if (!(surfaceIsWater _p) || {_d<1.0}) then {_bad=_bad+1};
    };
   };
  } forEach _route;
  diag_log format ["Z80_NAV13|ENGINE_ROUTE|depth=%1|bad=%2|segments=%3",_minDepth,_bad,(count _route)-1];
  if (_bad>0) exitWith {Z80_boatRunning=false;hint "Boat QA: route depth failed";diag_log "Z80_NAV13|FAIL|ENGINE_DEPTH"; endMission "LOSER";};
  if !(isClass (configFile >> "CfgVehicles" >> "B_Boat_Transport_01_F")) exitWith {Z80_boatRunning=false;diag_log "Z80_NAV13|FAIL|MISSING_BOAT"; endMission "LOSER";};
  private _boat=createVehicle ["B_Boat_Transport_01_F",[_start select 0,_start select 1,0],[],0,"CAN_COLLIDE"];
  _boat setDir (_start getDir (_route select 1));
  _boat setPosASL [_start select 0,_start select 1,0];
  private _group=createGroup [west,true];
  private _driver=_group createUnit ["B_Soldier_F",[_start select 0,_start select 1,0],[],0,"NONE"];
  _driver moveInDriver _boat;
  _driver disableAI "AUTOCOMBAT";
  _driver disableAI "TARGET";
  _driver disableAI "AUTOTARGET";
  _group setBehaviourStrong "CARELESS";
  _group setCombatMode "BLUE";
  _group setSpeedMode "NORMAL";
  _boat limitSpeed 20;
  // Actual AI propulsion only. No setVelocity, setVelocityModelSpace, setDriveOnPath or teleport during movement.
  {
   if (_forEachIndex>0) then {
    private _wp=_group addWaypoint [_x,0];
    _wp setWaypointType "MOVE";
    _wp setWaypointCompletionRadius 8;
    _wp setWaypointSpeed "NORMAL";
    _wp setWaypointBehaviour "CARELESS";
   };
  } forEach _route;
    _group setCurrentWaypoint [_group,1];
  _boat addEventHandler ["Dammaged", {diag_log format ["Z80_NAV13|DAMAGE_EVENT|%1",_this];}];
  _boat addEventHandler ["Killed", {diag_log format ["Z80_NAV13|KILLED_EVENT|%1",_this];}];
  _boat addEventHandler ["EpeContactStart", {diag_log format ["Z80_NAV13|CONTACT|%1",_this];}];
  Z80_QA_boat=_boat;
  if (hasInterface && {!isNull player}) then {player allowDamage false;};
  private _begin=diag_tickTime;
  private _last=getPosASL _boat;
  private _distance=0;
  private _min=10000;
  private _maxSpeed=0;
  private _dry=0;
  private _reached=false;
  private _stall=0;
  private _initialDamage=damage _boat;
  private _steps=0;
  diag_log format ["Z80_NAV13|START|boat=%1|driver=%2|pos=%3",typeOf _boat,driver _boat,getPosASL _boat];
  while {diag_tickTime-_begin<220 && {alive _boat} && {alive _driver} && {!_reached}} do {
   uiSleep 1;
   private _pos=getPosASL _boat;
   private _speed=abs speed _boat;
   private _depth=-(getTerrainHeightASL _pos);
   _distance=_distance+(_last distance2D _pos);
   _min=_min min _depth;
   _maxSpeed=_maxSpeed max _speed;
   if (!(surfaceIsWater _pos)) then {_dry=_dry+1};
   if (_speed<0.7 && {diag_tickTime-_begin>15}) then {_stall=_stall+1} else {_stall=0};
   _last=_pos;
   _reached=(_pos distance2D _finish)<15;
   _steps=_steps+1;
   if (_steps mod 5==0) then {diag_log format ["Z80_NAV13|SAMPLE|t=%1|pos=%2|speed=%3|depth=%4|wp=%5|sim=%6|damage=%7",diag_tickTime-_begin,_pos,_speed,_depth,currentWaypoint _group,time,damage _boat];};
  };
  private _pass=_reached && {_dry==0} && {_distance>400} && {_maxSpeed>3} && {alive _boat} && {(damage _boat)-_initialDamage<0.1} && {_min>=0.5};
  diag_log format ["Z80_NAV13|RESULT|pass=%1|reached=%2|distance=%3|minDepth=%4|maxKmh=%5|dry=%6|damage=%7|endDistance=%8|elapsed=%9|stall=%10",_pass,_reached,_distance,_min,_maxSpeed,_dry,(damage _boat)-_initialDamage,(getPosASL _boat) distance2D _finish,diag_tickTime-_begin,_stall];
  doStop _driver;
  Z80_boatRunning=false;
  if (hasInterface) then {hint format ["Boat QA: %1 | %2 m",_pass,_distance];}; uiSleep 2; endMission (if (_pass) then {"END1"} else {"LOSER"});
 };
};
[] spawn {
 waitUntil {uiSleep 0.25; time>0 && {if (hasInterface) then {!isNull player && {!isNull findDisplay 46}} else {true}}};
 if (toLower worldName!="zone80" || {worldSize!=81920}) exitWith {diag_log "Z80_NAV13|FAIL|WRONG_WORLD"; endMission "LOSER";};
 if (hasInterface) then {
  player allowDamage false;
  player addAction ["QA: run boat test",{[] call Z80_fnc_boatTest;}];
 };
 diag_log "Z80_NAV13|READY";
 [] call Z80_fnc_boatTest;
};
[] spawn {uiSleep 265; diag_log 'Z80_NAV13|WATCHDOG_TIMEOUT'; endMission 'LOSER';};
