if(!isServer)exitWith{};
[] spawn {
 waitUntil{sleep .1;time>0};
 diag_log "Z80_LITE03C4_READY";
 setDate [2035,6,24,12,0];0 setRain 0;0 setOvercast 0;0 setFog 0;
 private _z=getTerrainHeightASL [4000,4000];
 private _root="\z80_mud_lite03c4\models\";
 private _valid=true;private _handles=[];private _state=0;private _rev=0;
 private _queue=[];private _retired=[];private _swaps=0;private _replays=0;private _ms=[];private _rays=0;private _hits=0;private _routes=[];
 private _tileState={params["_i","_j","_s"];(if(_i==1)then{_s mod 2}else{0})+(if(_j==1)then{2*floor(_s/2)}else{0})};
 private _make={
  params["_i","_j","_s"];
  private _name=format["t%1_%2_%3",_i,_j,_s];
  private _p=[3994+6*_i,3994+6*_j,_z+.005];
  private _o=createSimpleObject [_root+_name+".p3d",_p,false];
  if(isNull _o)exitWith{_valid=false;objNull};
  _o setDir 0;_o setPosWorld _p;_o
 };
 for "_i" from 0 to 2 do{for "_j" from 0 to 2 do{_handles pushBack([_i,_j,0]call _make)}};
 // Preload the bounded models. No live P3D generation.
 for "_i" from 0 to 2 do{for "_j" from 0 to 2 do{
  for "_s" from 1 to 3 do{
   if(([_i,_j,_s]call _tileState)==_s)then{private _o=[_i,_j,_s]call _make;deleteVehicle _o;sleep .03};
  };
 }};
 sleep .2;
 private _commit={
  params["_wanted","_dirty"];
  if(_wanted==_state)exitWith{_replays=_replays+1;true};
  if(count _queue>0)exitWith{_valid=false;false};
  private _next=[];
  for "_i" from 0 to 2 do{for "_j" from 0 to 2 do{
   private _a=[_i,_j,_state]call _tileState;private _b=[_i,_j,_wanted]call _tileState;
   if(_a!=_b)then{
    if(!((_i*3+_j)in _dirty))then{_valid=false}else{_next pushBack[_i,_j,_b]};
   };
  }};
  if(!_valid||{count _next!=3})exitWith{false};
  _queue pushBack[_rev+1,_wanted,_next];
  true
 };
 private _flush={
  if(count _queue==0)exitWith{true};
  private _job=_queue deleteAt 0;
  _job params["_revision","_wanted","_entries"];
  if(_revision!=_rev+1)exitWith{_valid=false;false};
  private _new=[];private _t=diag_tickTime;
  // All three compatible neighbor revisions publish together, no sleep inside transaction.
  {private _o=[_x#0,_x#1,_x#2]call _make;_new pushBack _o}forEach _entries;
  if((count _new!=count _entries)||{{isNull _x}count _new>0})exitWith{{deleteVehicle _x}forEach _new;_valid=false;false};
  {
   private _idx=(_x#0)*3+(_x#1);private _old=_handles#_idx;
   _handles set[_idx,_new#_forEachIndex];deleteVehicle _old;_retired pushBack _old;_swaps=_swaps+1;
  }forEach _entries;
  _state=_wanted;_rev=_revision;private _cost=(diag_tickTime-_t)*1000;_ms pushBack _cost;
  diag_log format["Z80_LITE03C4_COMMIT revision=%1 state=%2 entries=%3 ms=%4",_rev,_state,_entries,_cost];
  true
 };
 // Exact observed longitudinal bin coverage, four separate wheels.
 {
  private _label=_x#0;private _axis=_x#1;private _bit=_x#2;
  private _p0=if(_axis==1)then{[4000,3986,0]}else{[3986,4000,0]};
  private _path=[];for "_k" from -14 to 30 do{_path pushBack(if(_axis==1)then{[4000,4000+_k,0,2.4]}else{[4000+_k,4000,0,2.4]})};
  private _c=createVehicle["C_Offroad_01_F",_p0,[],0,"CAN_COLLIDE"];
  _c setDir (if(_axis==1)then{0}else{90});_c setPosATL _p0;_c allowDamage false;_c enableDynamicSimulation false;sleep 1;
  private _names=["wheel_1_1_axis","wheel_2_1_axis","wheel_1_2_axis","wheel_2_2_axis"];
  private _mem=_c selectionNames "Memory";if(({_x in _mem}count _names)!=4)exitWith{_valid=false};
  private _offsets=_names apply {_c selectionPosition[_x,"Memory"]};
  private _driver=createAgent["C_man_1",[3974,3974,0],[],0,"NONE"];_driver moveInDriver _c;_driver setBehaviour "CARELESS";_c engineOn true;sleep .5;
  private _prev=_offsets apply {_c modelToWorldWorld _x};
  private _cov=[[],[],[],[]];private _dirty=[];private _reject=0;private _samples=0;private _segments=0;private _maxDev=0;private _maxStep=0;private _outside=0;
  private _start=time;private _last=time;private _lastLog=time;
  _c setDriveOnPath _path;
  while{time-_start<40 && {({count _x==72}count _cov)!=4} && {_valid}}do{
   sleep .02;_samples=_samples+1;
   private _now=time;private _dt=_now-_last;_last=_now;
   private _curr=_offsets apply {_c modelToWorldWorld _x};
   private _ground=local _c && {isTouchingGround _c};
   for "_k" from 0 to 3 do{
    private _a=_prev#_k;private _b=_curr#_k;private _d=_a distance2D _b;
    private _l0=(_a#_axis)-4000;private _l1=(_b#_axis)-4000;
    private _t0=(_a#(1-_axis))-4000;private _t1=(_b#(1-_axis))-4000;
    private _expect=if(_axis==1)then{(_offsets#_k)#0}else{-((_offsets#_k)#0)};
    private _dev=(abs(_t0-_expect))max(abs(_t1-_expect));
    private _limit=1.6 min (.25+1.6*(abs(speed _c)/3.6+1)*_dt);
    if(_d>=.005 && {(_l0 min _l1)<=9.42} && {(_l0 max _l1)>=-9.42})then{
     _maxStep=_maxStep max _d;_maxDev=_maxDev max _dev;
     if(!_ground||{_d>_limit}||{_dev>.12}||{_l1<_l0})then{_reject=_reject+1}else{
      _segments=_segments+1;
      diag_log format["Z80_LITE03C4_TRACE %1 %2 %3 %4",_label,_k,[(_a#0)-4000,(_a#1)-4000],[(_b#0)-4000,(_b#1)-4000]];
      // Mark affected tiles conservatively using expanded sweep bounds.
      private _x0=floor((((_a#0)min(_b#0))-.42-3991)/6);
      private _x1=floor((((_a#0)max(_b#0))+.42-3991)/6);
      private _y0=floor((((_a#1)min(_b#1))-.42-3991)/6);
      private _y1=floor((((_a#1)max(_b#1))+.42-3991)/6);
      for "_i" from (0 max _x0) to (2 min _x1) do{for "_j" from (0 max _y0)to(2 min _y1)do{_dirty pushBackUnique(_i*3+_j)}};
      // Coverage bins count only if the actual accepted segment crosses their center.
      private _i0=0 max floor((_l0+9)*4);private _i1=71 min floor((_l1+9)*4);
      for "_i" from _i0 to _i1 do{private _v=-9+(_i+.5)*.25;if(_l0<=_v&&{_l1>=_v})then{(_cov#_k)pushBackUnique _i}};
     };
    };
   };
   _prev=_curr;if(time-_lastLog>=4)then{_lastLog=time;diag_log format["Z80_LITE03C4_PROGRESS %1 pos=%2 speed=%3 coverage=%4",_label,getPosWorld _c,speed _c,_cov apply{count _x}]};
  };
  private _counts=_cov apply{count _x};private _ok=({count _x==72}count _cov)==4 && {count _dirty==3} && {_reject==0};
  private _before=_swaps;
  if(_ok)then{
   private _wanted=if(_bit==1)then{_state+1-(_state mod 2)}else{2+(_state mod 2)};
   _ok=[_wanted,_dirty]call _commit;
   if(_ok)then{_ok=call _flush};
  };
  if(!_ok)then{_valid=false};
  _routes pushBack [_label,_ok,_counts,_dirty,_segments,_reject,_maxDev,_maxStep,_swaps-_before,time-_start];
  diag_log format["Z80_LITE03C4_ROUTE %1",_routes#(count _routes-1)];
  deleteVehicle _driver;deleteVehicle _c;sleep .35;
 }forEach [["north",1,1],["east",0,2],["north_repeat",1,1]];
 sleep .3;
 private _gone=({!isNull _x}count _retired)==0;
 private _live=(allSimpleObjects [])select{((getModelInfo _x)#1)find "z80_mud_lite03c4">=0};
 for "_i" from 0 to 2 do{for "_j" from 0 to 2 do{
  private _o=_handles#(_i*3+_j);
  private _p=getPosWorld _o;
  {private _rs=lineIntersectsSurfaces[_p vectorAdd[0,0,1],_p vectorAdd[0,0,-1],objNull,objNull,true,20,_x,_x];_hits=_hits+count(_rs select{(_x#2)isEqualTo _o});_rays=_rays+1}forEach ["GEOM","PHYSX","ROADWAY"];
 }};
 _valid=_valid && {_state==3} && {_rev==2} && {_swaps==6} && {_replays==1} && {_gone} && {count _live==9} && {_hits==0} && {count _routes==3} && {count _queue==0};
 diag_log format["Z80_LITE03C4_RESULT valid=%1 state=%2 rev=%3 swaps=%4 repeats=%5 live=%6 retiredGone=%7 queue=%8 rays=%9 hits=%10 batchMs=%11 fps=%12",_valid,_state,_rev,_swaps,_replays,count _live,_gone,count _queue,_rays,_hits,_ms,diag_fps];
 if(_valid)then{diag_log "Z80_LITE03C4_PASS"}else{diag_log "Z80_LITE03C4_FAIL criteria"};
 if(hasInterface)then{hint "C4: actual wheel sweeps activated two compatible lanes. Repeat drive is idempotent. Inspect the crossing."};
};
