if(!isServer)exitWith{};
[] spawn {
 waitUntil{sleep .1;time>0};
 diag_log "Z80_LITE03B_READY";
 setDate [2035,6,24,12,0];0 setRain 0;0 setOvercast 0;0 setFog 0;
 private _oldObjects=[];private _first=true;missionNamespace setVariable ["Z80_LITE03B_busy",true]; while{true}do{ if(!_first)then{waitUntil{sleep .1;missionNamespace getVariable ["Z80_LITE03B_start",false]};missionNamespace setVariable ["Z80_LITE03B_start",false];missionNamespace setVariable ["Z80_LITE03B_busy",true];{deleteVehicle _x}forEach _oldObjects}; private _x0=4000;private _y0=4000;private _n=24;private _z=getTerrainHeightASL [_x0,_y0];
 private _objects=[];private _valid=true;private _swaps=0;private _rays=0;private _maxMs=0;private _records=[];
 private _flat=true;
 for "_j" from 0 to _n do {
  {if(abs(getTerrainHeightASL [_x0+_x,_y0+_j]-_z)>.01)then{_flat=false}}forEach [-2,0,2];
 };
 if(!_flat)exitWith{diag_log "Z80_LITE03B_FAIL nonflat"};
 private _spawn={
  params ["_class","_i"];
  private _pos=[_x0,_y0+_i+.5,_z+.005];
  private _model=getText(configFile>>"CfgVehicles">>_class>>"model");private _obj=createSimpleObject [_model,_pos,false];
  _obj setVectorDirAndUp [[0,1,0],[0,0,1]];_obj setPosWorld _pos;
  _obj
 };
 for "_i" from 0 to (_n-1) do{_objects pushBack (["Z80_MudLite03B_Intact",_i]call _spawn)};
 if(({isNull _x}count _objects)>0)exitWith{diag_log "Z80_LITE03B_FAIL initial_object"};
 if(_first)then{missionNamespace setVariable ["Z80_LITE03B_visualReady",true];diag_log "Z80_LITE03B_PREVIEW_READY";hint "Watch the road: automatic drive begins shortly.";sleep 6;_first=false}; private _done=0;
 for "_pass" from 1 to 2 do{
  private _c=createVehicle ["C_Offroad_01_F",[_x0,_y0-7,0],[],0,"CAN_COLLIDE"];
  _c setDir 0;_c setPosATL [_x0,_y0-7,0];_c allowDamage false;_c enableDynamicSimulation false;_c setFuel 1;
  sleep 2;
  private _names=_c selectionNames "Memory";private _wNames=["wheel_1_1_axis","wheel_2_1_axis","wheel_1_2_axis","wheel_2_2_axis"];
  if(({_x in _names}count _wNames)!=4)exitWith{_valid=false;diag_log "Z80_LITE03B_FAIL wheel_names"};
  private _offsets=_wNames apply {_c selectionPosition [_x,"Memory"]};
  private _positions={_offsets apply {_c modelToWorldWorld _x}};
  private _before=_swaps;
  private _stationaryA=call _positions;sleep 1;private _stationaryB=call _positions;
  private _stationary=(_stationaryA#0 distance2D (_stationaryB#0))<.04 && {(_stationaryA#1 distance2D (_stationaryB#1))<.04} && {_swaps==_before};
  if(!_stationary)then{_valid=false};
  private _agent=createAgent ["C_man_1",[_x0,_y0-7,0],[],0,"NONE"];_agent moveInDriver _c;_agent setBehaviour "CARELESS";
  _c engineOn true;sleep .5;
  private _path=[];for "_d" from -6 to 32 step 2 do{_path pushBack [_x0,_y0+_d,0,4]};
  _c setDriveOnPath _path;
  private _previous=[];private _frontier=[-1,-1];private _samples=0;private _invalid=0;private _maxLat=0;private _maxStep=0;private _maxY=-100;private _reached=false;private _end=time+24;private _lastLog=time;private _begin=time;
  while{time<_end && {!_reached}}do{
   sleep .05;_samples=_samples+1;
   private _p=call _positions;private _f0=_p#0;private _f1=_p#1;private _rel=[(_f0#1)-_y0,(_f1#1)-_y0];
   _maxY=_maxY max ((_rel#0) min (_rel#1));
   private _lat=(abs((_f0#0)-(_x0-.917186))) max (abs((_f1#0)-(_x0+.849944)));
   _maxLat=_maxLat max _lat;
   private _heading=abs(((getDir _c+180) mod 360)-180);
   private _vel=(velocity _c)#1;
   private _ok=local _c && {isTouchingGround _c} && {_lat<=.16} && {_heading<=6} && {_vel>=-.02};
   if(!_ok)then{_invalid=_invalid+1;_previous=[];_frontier=[-1,-1]}else{
    if(count _previous==2)then{
     private _steps=[(_rel#0)-(_previous#0),(_rel#1)-(_previous#1)];
     _maxStep=_maxStep max (abs(_steps#0) max abs(_steps#1));
     if((_steps#0)>=-.005 && {(_steps#1)>=-.005} && {(_steps#0)<=.65} && {(_steps#1)<=.65})then{
      for "_k" from 0 to 1 do{
       private _a=_previous#_k;private _b=_rel#_k;
       if(_a<=0 && {_b>=0} && {_b>_a})then{_frontier set [_k,_b]};
       if((_frontier#_k)>=0 && {_a<=(_frontier#_k)+.01} && {_b>=_a})then{_frontier set [_k,(_frontier#_k) max _b]};
      };
      private _complete=floor(((_frontier#0) min (_frontier#1)) min _n);
      if(_complete>_done)then{
       for "_j" from _done to (_complete-1) do{
        private _t=diag_tickTime;private _class=format["Z80_MudLite03B_Rut%1",_j mod 8];
        private _new=[_class,_j]call _spawn;
        if(isNull _new)exitWith{_valid=false;diag_log "Z80_LITE03B_FAIL spawn"};
        private _old=_objects#_j;_objects set [_j,_new];deleteVehicle _old;
        _swaps=_swaps+1;_done=_done+1;
        private _ms=(diag_tickTime-_t)*1000;_maxMs=_maxMs max _ms;
        if((_rel#0)<(_j+1) || {(_rel#1)<(_j+1)})then{_valid=false};
        private _q=[_x0,_y0+_j+.5,_z];
        private _hit=0;{private _a=lineIntersectsSurfaces [_q vectorAdd [0,0,2],_q vectorAdd [0,0,-1],objNull,objNull,true,20,_x,_x];_hit=_hit+count(_a select {(_x#2) isEqualTo _new})}forEach ["GEOM","PHYSX","ROADWAY"];
        _rays=_rays+3;if(_hit!=0)then{_valid=false};
        diag_log format["Z80_LITE03B_SWAP pass=%1 i=%2 phase=%3 wheels=%4 ms=%5 hit=%6",_pass,_j,_j mod 8,_rel,_ms,_hit];
       };
      };
     }else{_frontier=[-1,-1]};
    };
    _previous=_rel;
   };
   if(time-_lastLog>=2)then{_lastLog=time;diag_log format["Z80_LITE03B_DRIVE pass=%1 y=%2 speed=%3 lat=%4 heading=%5 contact=%6 frontier=%7 done=%8",_pass,_rel,speed _c,_lat,_heading,isTouchingGround _c,_frontier,_done]};
   _reached=(_rel#0)>=_n+.2 && {(_rel#1)>=_n+.2};
  };
  private _replayOk=if(_pass==1)then{_swaps==_n && {_done==_n}}else{_swaps==_before && {_done==_n}};
  private _passOk=_reached && {_replayOk} && {_stationary} && {_maxLat<.16};
  if(!_passOk)then{_valid=false};
  private _row=[_pass,_passOk,_reached,_samples,_invalid,_maxLat,_maxStep,_maxY,_done,_swaps-_before,time-_begin,_stationary];
  _records pushBack _row;diag_log format["Z80_LITE03B_PASSDATA %1",_row];
  deleteVehicle _agent;deleteVehicle _c;sleep .25;
 };
 private _unique=count (_objects arrayIntersect _objects);
 private _finalTypes=_objects apply {getModelInfo _x};
 if(_unique!=_n || {_swaps!=_n} || {count _records!=2} || {({isNull _x}count _objects)!=0})then{_valid=false};
 diag_log format["Z80_LITE03B_RESULT valid=%1 swaps=%2 unique=%3 rays=%4 maxSwapMs=%5 rows=%6 types=%7 fps=%8",_valid,_swaps,_unique,_rays,_maxMs,_records,_finalTypes,diag_fps];
 if(_valid)then{diag_log "Z80_LITE03B_PASS";hint "24m track complete. Scroll menu: Replay mud test."}else{diag_log "Z80_LITE03B_FAIL criteria";hint "Test failed. Scroll menu: Replay mud test."}; _oldObjects=_objects;missionNamespace setVariable ["Z80_LITE03B_busy",false]; };
};
