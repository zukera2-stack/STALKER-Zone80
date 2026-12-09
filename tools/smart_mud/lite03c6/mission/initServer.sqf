if(!isServer)exitWith{};
[] spawn {
 waitUntil{sleep .1;time>0};
 setDate[2035,6,24,12,0];0 setRain 0;0 setOvercast 0;0 setFog 0;
 private _ipc="\Z80_C6_QA_20261209\";
 private _hello=parseSimpleArray(loadFile(_ipc+"hello.txt"));
 if(!(_hello isEqualTo [6029]))exitWith{diag_log format["Z80_C6_ABORT ipc hello=%1",_hello]};
 private _root="D:\Zone80\SmartMudLite03C6_20261209\live\";
 private _base="D:\Zone80\SmartMudLite03C4_20261209\source\z80_mud_lite03c4\models\t0_0_0.p3d";
 private _z=getTerrainHeightASL[4000,4000];
 private _valid=true;private _adds=0;private _duplicates=0;private _states=createHashMap;private _seen=createHashMap;private _records=[];
 private _handles=[];private _retired=[];private _rev=0;private _upto=0;private _active=[];private _staged=[];private _swaps=0;private _times=[];private _moving=true;private _movingCommits=0;
 private _pos={params["_i","_j"];[3979+6*_i,3985+6*_j,_z+.005]};
 for "_i" from 0 to 7 do{for "_j" from 0 to 5 do{
  private _p=[_i,_j]call _pos;private _o=createSimpleObject[_base,_p,false];
  if(isNull _o)then{_valid=false}else{_o setDir 0;_o setPosWorld _p};
  _handles pushBack _o;
 }};
 if(!_valid)exitWith{diag_log "Z80_C6_ABORT base"};
 diag_log "Z80_C6_READY";
 private _stamp={
  params["_mode","_wheel","_a","_b"];
  private _p=[round(((_a#0)-4000)*1000),round(((_a#1)-4000)*1000)];
  private _q=[round(((_b#0)-4000)*1000),round(((_b#1)-4000)*1000)];
  if(_p isEqualTo _q)exitWith{};
  private _key=format["%1:%2:%3:%4",_p#0,_p#1,_q#0,_q#1];private _reverse=format["%1:%2:%3:%4",_q#0,_q#1,_p#0,_p#1];
  if(_seen getOrDefault[_key,false] || {_seen getOrDefault[_reverse,false]})exitWith{_duplicates=_duplicates+1};
  _seen set[_key,true];_records pushBack [_mode,_wheel,_a,_b];_adds=_adds+1;
  diag_log format["Z80_C6_TRACE %1 %2 %3 %4 %5",_adds,_mode,_wheel,[(_a#0)-4000,(_a#1)-4000],[(_b#0)-4000,(_b#1)-4000]];
 };
 private _flush={
  if(!_valid)exitWith{};
  if(count _active==0)then{
   private _path=_ipc+format["b%1.txt",_rev+1];
   if(fileExists _path)then{
    private _m=parseSimpleArray(loadFile _path);
    if(count _m!=3)exitWith{_valid=false;diag_log "Z80_C6_ABORT manifest shape"};
    _m params["_r","_n","_entries"];
    if(_r!=_rev+1 || {_n<=_upto} || {_n>_adds} || {count _entries<1} || {count _entries>48})exitWith{_valid=false;diag_log "Z80_C6_ABORT manifest sequence"};
    private _ids=[];
    {if(count _x!=3 || {(_x#0)<0} || {(_x#0)>7} || {(_x#1)<0} || {(_x#1)>5} || {(_x#2)<2} || {(_x#2)>30000})then{_valid=false}else{_ids pushBackUnique((_x#0)*6+(_x#1))}}forEach _entries;
    if(count _ids!=count _entries)then{_valid=false};
    if(_valid)then{_active=_m;_staged=[];diag_log format["Z80_C6_STAGE rev=%1 upto=%2 tiles=%3 moving=%4",_r,_n,count _entries,_moving]}else{diag_log "Z80_C6_ABORT manifest entries"};
   };
  };
  if(count _active==0 || {!_valid})exitWith{};
  _active params["_r","_n","_entries"];
  private _e=_entries#(count _staged);_e params["_i","_j","_tri"];
  private _p=[_i,_j]call _pos;private _below=_p vectorAdd[0,0,-100];
  private _name=format["r%1_%2_%3.p3d",_r,_i,_j];private _t=diag_tickTime;
  private _o=createSimpleObject[_root+_name,_below,false];
  if(isNull _o)exitWith{_valid=false;diag_log "Z80_C6_ABORT load null"};
  _o setDir 0;_o setPosWorld _below;
  private _bb=boundingBoxReal _o;
  if(abs(((_bb#1)#0)-((_bb#0)#0)-6)>.01 || {abs(((_bb#1)#1)-((_bb#0)#1)-6)>.01} || {toLower((getModelInfo _o)#0)!=_name})exitWith{deleteVehicle _o;_valid=false;diag_log format["Z80_C6_ABORT model %1 %2",_name,_bb]};
  _times pushBack((diag_tickTime-_t)*1000);_staged pushBack _o;
  if(count _staged==count _entries)then{
   {
    private _idx=(_x#0)*6+(_x#1);private _old=_handles#_idx;
    private _new=_staged#_forEachIndex;_new setPosWorld ([_x#0,_x#1]call _pos);
    _handles set[_idx,_new];deleteVehicle _old;_retired pushBack _old;_swaps=_swaps+1;
    _states set[str _idx,_r];
   }forEach _entries;
   _rev=_r;_upto=_n;if(_moving)then{_movingCommits=_movingCommits+1};
   _active=[];_staged=[];
   diag_log format["Z80_C6_ACK %1 %2 moving=%3 swaps=%4 fps=%5",_rev,_upto,_moving,_swaps,diag_fps];
  };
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
   if(time-_last>4)then{_last=time;diag_log format["Z80_C6_DRIVE mode=%1 cp=%2 pos=%3 speed=%4 segments=%5 duplicate=%6 crossing=%7 bad=%8 fps=%9",_mode,_cp,getPosWorld _c,speed _c,_adds,_duplicates,count _states,_bad,diag_fps]};
  };
  call _flush;
  private _ok=_cp==count _checkpoints && {_samples>50} && {_adds>_before} && {_bad<.15*_samples*4};
  if(!_ok)then{_valid=false};
  private _row=[_mode,_ok,_cp,_samples,_bad,_wDist,_adds-_before,time-_start];_routeRecords pushBack _row;diag_log format["Z80_C6_ROUTE %1",_row];
  deleteVehicle _agent;deleteVehicle _c;sleep .25;
 }forEach ["circle","eight"];
 _moving=false;
 diag_log format["Z80_C6_CAPTURE_END %1",_adds];
 private _deadline=diag_tickTime+100;private _done=false;
 waitUntil{
  sleep .04;call _flush;
  if(fileExists(_ipc+"done.txt"))then{_done=(parseSimpleArray(loadFile(_ipc+"done.txt")))isEqualTo [_rev,_upto]};
  _done || {!_valid} || {diag_tickTime>_deadline}
 };
 sleep .3;
 private _gone=({!isNull _x}count _retired)==0;
 private _unique=count (_handles arrayIntersect _handles);
 private _live=(allSimpleObjects [])select{private _p=((getModelInfo _x)#1);(_p find "smartmudlite03c6_20261209\live\">=0)||{_p find "smartmudlite03c4_20261209\source\z80_mud_lite03c4\models\t0_0_0.p3d">=0}};
 private _rays=0;private _hits=0;
 {private _o=_x;private _p=getPosWorld _o;{private _a=lineIntersectsSurfaces[_p vectorAdd[0,0,1],_p vectorAdd[0,0,-1],objNull,objNull,true,20,_x,_x];_hits=_hits+count(_a select{(_x#2)isEqualTo _o});_rays=_rays+1}forEach["GEOM","PHYSX","ROADWAY"]}forEach _handles;
 private _before=_adds;{_x call _stamp}forEach +_records;private _same=_before==_adds;
 _times sort true;private _max=if(count _times>0)then{selectMax _times}else{0};
 private _p95=if(count _times>0)then{_times#(floor(.95*((count _times)-1)))}else{0};
 _valid=_valid && {_done} && {_upto==_adds} && {_movingCommits>0} && {_rev>=2} && {_unique==48} && {count _live==48} && {_gone} && {_same} && {_hits==0} && {count _routeRecords==2};
 diag_log format["Z80_C6_RESULT valid=%1 done=%2 trace=%3 upto=%4 rev=%5 movingCommits=%6 swaps=%7 unique=%8 live=%9 retiredGone=%10 replay=%11 rays=%12 hits=%13 maxMs=%14 p95Ms=%15 fps=%16",_valid,_done,_adds,_upto,_rev,_movingCommits,_swaps,_unique,count _live,_gone,_same,_rays,_hits,_max,_p95,diag_fps];
 if(_valid)then{diag_log "Z80_C6_PASS";hint "Live wheel -> P3D -> Arma complete."}else{diag_log "Z80_C6_FAIL criteria";hint "C6 incomplete; see RPT."};
};
