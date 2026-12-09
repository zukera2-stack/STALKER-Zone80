if(!isServer)exitWith{};
[] spawn {
 waitUntil{sleep .1;time>0};
 diag_log "Z80_LITE03C5_READY";
 private _valid=true;private _adds=0;private _duplicates=0;private _states=createHashMap;private _pendingKeys=[];private _seen=createHashMap;private _records=[];private _commits=0;private _maxQueue=0;private _timings=[];private _maxBatch=0;
 // Conservative 6m dirty tile bounds with 0.42m influence, no prescribed direction.
 private _stamp={
  params["_mode","_wheel","_a","_b"];
  private _p=[round(((_a#0)-4000)*1000),round(((_a#1)-4000)*1000)];
  private _q=[round(((_b#0)-4000)*1000),round(((_b#1)-4000)*1000)];
  if(_p isEqualTo _q)exitWith{};
  private _key=format["%1:%2:%3:%4",_p#0,_p#1,_q#0,_q#1];
  private _reverse=format["%1:%2:%3:%4",_q#0,_q#1,_p#0,_p#1];
  if(_seen getOrDefault[_key,false] || {_seen getOrDefault[_reverse,false]})exitWith{_duplicates=_duplicates+1};
  _seen set[_key,true];_records pushBack [_mode,_wheel,_a,_b];_adds=_adds+1;
  diag_log format["Z80_LITE03C5_TRACE %1 %2 %3 %4",_mode,_wheel,[(_a#0)-4000,(_a#1)-4000],[(_b#0)-4000,(_b#1)-4000]];
  private _x0=floor((((_a#0)min(_b#0))-.42-3976)/6);private _x1=floor((((_a#0)max(_b#0))+.42-3976)/6);
  private _y0=floor((((_a#1)min(_b#1))-.42-3982)/6);private _y1=floor((((_a#1)max(_b#1))+.42-3982)/6);
  for "_i" from _x0 to _x1 do{for "_j" from _y0 to _y1 do{
   private _k=format["%1:%2",_i,_j];private _rec=_states getOrDefault[_k,[0,0]];
   _rec set[0,(_rec#0)+1];_states set[_k,_rec];_pendingKeys pushBackUnique _k;
  }};
  _maxQueue=_maxQueue max count _pendingKeys;
 };
 private _flush={
  private _t=diag_tickTime;private _n=0;
  // Bounded logical commits only. No renderer claims.
  while{count _pendingKeys>0 && {_n<4}}do{
   private _k=_pendingKeys deleteAt 0;private _r=_states get _k;
   _r set[1,_r#0];_states set[_k,_r];_commits=_commits+1;_n=_n+1;
  };
  _maxBatch=_maxBatch max _n;_timings pushBack((diag_tickTime-_t)*1000);
 }; private _routeRecords=[];
 {
  private _mode=_x;private _path=[];private _checkpoints=[];private _heading=0;
  if(_mode=="circle")then{
   for "_t" from 0 to 450 step 5 do{_path pushBack [4000+8*sin _t,4000-8*cos _t,0,2.4]};
   _heading=90;_checkpoints=[[4008,4000],[4000,4008],[3992,4000],[4000,3992]];
  }else{
   private _a=11;private _r=7;private _theta=acos(-_r/_a);
   private _tx=_a+_r*cos _theta;private _ty=_r*sin _theta;
   _heading=_tx atan2 _ty;
   for "_j" from 0 to 9 do{_path pushBack [4000+_tx*_j/9,4000+_ty*_j/9,0,2.4]};
   for "_side" from 1 to 2 do{
    private _sgn=if(_side==1)then{1}else{-1};
    for "_j" from 1 to 54 do{private _ang=_theta*(1-2*_j/54);_path pushBack [4000+_sgn*(_a+_r*cos _ang),4000+_r*sin _ang,0,2.4]};
    for "_j" from 1 to 9 do{_path pushBack [4000+_sgn*_tx*(1-_j/9),4000-_ty*(1-_j/9),0,2.4]};
    if(_side==1)then{for "_j" from 1 to 9 do{_path pushBack [4000-_tx*_j/9,4000+_ty*_j/9,0,2.4]}};
   };
   for "_j" from 1 to 9 do{_path pushBack [4000+_tx*_j/9,4000+_ty*_j/9,0,2.4]};
   for "_j" from 1 to 18 do{private _ang=_theta*(1-2*_j/54);_path pushBack [4000+_a+_r*cos _ang,4000+_r*sin _ang,0,2.4]};
   _checkpoints=[[4018,4000],[4000,4000],[3982,4000],[4000,4000]];
  };
  private _p0=_path#0;private _c=createVehicle ["C_Offroad_01_F",[_p0#0,_p0#1,0],[],0,"CAN_COLLIDE"];
  _c setDir _heading;_c setPosATL [_p0#0,_p0#1,0];_c allowDamage false;_c enableDynamicSimulation false;_c setFuel 1;sleep 2;
  private _names=["wheel_1_1_axis","wheel_2_1_axis","wheel_1_2_axis","wheel_2_2_axis"];
  private _mem=_c selectionNames "Memory";if(({_x in _mem}count _names)!=4)exitWith{_valid=false};
  private _offsets=_names apply {_c selectionPosition [_x,"Memory"]};
  private _agent=createAgent ["C_man_1",[3974,3980,0],[],0,"NONE"];_agent moveInDriver _c;_agent setBehaviour "CARELESS";
  _c engineOn true;sleep .5;
  private _prev=_offsets apply {_c modelToWorldWorld _x};
  private _anchors=+_prev;private _pending=[[],[],[],[]];
  private _samples=0;private _bad=0;private _cp=0;private _start=time;private _last=time;private _lastSample=time;private _before=_adds;private _wDist=[0,0,0,0];
  _c setDriveOnPath _path;
  while{time-_start<100 && {_cp<count _checkpoints} && {_adds<20000} && {_valid}}do{
   sleep .02;_samples=_samples+1;
   private _dt=time-_lastSample;_lastSample=time;private _curr=_offsets apply {_c modelToWorldWorld _x};
   private _good=local _c && {isTouchingGround _c};
   for "_k" from 0 to 3 do{
    private _a=_prev#_k;private _b=_curr#_k;private _d=_a distance2D _b;
    private _limit=1.6 min (.25+1.6*(abs(speed _c)/3.6+1)*_dt);
    if(!_good||{_d>_limit})then{_bad=_bad+1;_anchors set[_k,_b];_pending set[_k,[]]}else{
     if(_d>=.005)then{
      _wDist set[_k,(_wDist#_k)+_d];
      [_mode,_k,_a,_b]call _stamp;

     };
    };
   };
   _prev=_curr;call _flush;
   if((getPosWorld _c)distance2D (_checkpoints#_cp)<2.1)then{_cp=_cp+1};
   if(time-_last>4)then{_last=time;diag_log format["Z80_LITE03C5_DRIVE mode=%1 cp=%2 pos=%3 speed=%4 segments=%5 duplicate=%6 crossing=%7 bad=%8 fps=%9",_mode,_cp,getPosWorld _c,speed _c,_adds,_duplicates,count _states,_bad,diag_fps]};
  };
  call _flush;
  private _ok=_cp==count _checkpoints && {_samples>50} && {_adds>_before} && {_bad<.15*_samples*4};
  if(!_ok)then{_valid=false};
  private _row=[_mode,_ok,_cp,_samples,_bad,_wDist,_adds-_before,time-_start];_routeRecords pushBack _row;diag_log format["Z80_LITE03C5_ROUTE %1",_row];
  deleteVehicle _agent;deleteVehicle _c;sleep .25;
 }forEach ["circle","eight"];
 while{count _pendingKeys>0}do{call _flush;sleep .01};
 private _before=_adds;private _oldCommits=_commits;private _replay=+_records;
 {_x call _stamp}forEach _replay;
 private _same=_before==_adds && {_oldCommits==_commits} && {count _pendingKeys==0};
 private _sync=true;{private _r=_states get _x;if((_r#0)!=(_r#1))then{_sync=false};diag_log format["Z80_LITE03C5_TILE %1 %2",_x,_r]}forEach keys _states;
 _valid=_valid && {_same} && {_sync} && {count _routeRecords==2} && {_adds>1000} && {_maxBatch<=4};
 _timings sort true;private _p95=_timings#(floor(.95*((count _timings)-1)));
 diag_log format["Z80_LITE03C5_RESULT valid=%1 segments=%2 tiles=%3 commits=%4 maxQueue=%5 maxBatch=%6 replay=%7 duplicates=%8 p95Ms=%9 fps=%10",_valid,_adds,count _states,_commits,_maxQueue,_maxBatch,_same,_duplicates,_p95,diag_fps];
 if(_valid)then{diag_log "Z80_LITE03C5_PASS"}else{diag_log "Z80_LITE03C5_FAIL criteria"};
};
