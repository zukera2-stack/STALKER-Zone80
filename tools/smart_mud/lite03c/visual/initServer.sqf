if(!isServer)exitWith{};
[] spawn {
 waitUntil{sleep .1;time>0};
 diag_log "Z80_LITE03C_READY";
 setDate [2035,6,24,12,0];0 setRain 0;0 setOvercast 0;0 setFog 0;
 private _x0=3980;private _y0=3986;private _nx=160;private _ny=112;private _s=.25;private _stride=_nx+1;
 private _z=getTerrainHeightASL [_x0,_y0];private _flat=true;
 for "_i" from 0 to _nx step 8 do{for "_j" from 0 to _ny step 8 do{if(abs(getTerrainHeightASL [_x0+_i*_s,_y0+_j*_s]-_z)>.01)then{_flat=false}}};
 if(!_flat)exitWith{diag_log "Z80_LITE03C_FAIL nonflat"};
 private _state=createHashMap;private _nodes=createHashMap;private _codes=createHashMap;private _dirty=createHashMap;private _queue=[];
 private _valid=true;private _creates=0;private _deletes=0;private _writes=0;private _cutOverBerm=0;private _repeat=0;private _peak=0;private _maxMs=0;private _timings=[];private _rays=0;private _badHits=0;
 private _nodeKey={params["_i","_j","_d"];format["%1:%2:%3",_i,_j,_d]};
 private _spawn={
  params["_i","_j","_d","_code"];
  private _name=if(_d==1)then{format["cell%1",_code]}else{format["flat%1",round(ln(_d)/ln(2))]};
  private _p=[_x0+(_i+_d*.5)*_s,_y0+(_j+_d*.5)*_s,_z+.005];
  private _obj=createSimpleObject [format["\z80_mud_lite03c\models\%1.p3d",_name],_p,false];
  if(isNull _obj)then{_valid=false}else{_obj setVectorDirAndUp [[0,1,0],[0,0,1]];_obj setPosWorld _p;_creates=_creates+1};
  _nodes set [[_i,_j,_d]call _nodeKey,_obj];_obj
 };
 for "_i" from 0 to (_nx-1)step 8 do{for "_j" from 0 to (_ny-1)step 8 do{[_i,_j,8,0]call _spawn}};
 _peak=count _nodes;
 private _leaf={
  params["_i","_j","_code"];
  private _d=8;
  while{_d>1}do{
   private _a=floor(_i/_d)*_d;private _b=floor(_j/_d)*_d;private _key=[_a,_b,_d]call _nodeKey;
   private _parent=_nodes getOrDefault [_key,objNull];
   if(!isNull _parent)then{
    private _h=_d/2;
    {[_a+(_x#0)*_h,_b+(_x#1)*_h,_h,0]call _spawn}forEach [[0,0],[1,0],[0,1],[1,1]];
    deleteVehicle _parent;_nodes deleteAt _key;_deletes=_deletes+1;
   };
   _d=_d/2;
  };
  private _key=[_i,_j,1]call _nodeKey;private _old=_nodes getOrDefault [_key,objNull];
  if(isNull _old)exitWith{_valid=false};
  private _new=[_i,_j,1,_code]call _spawn;deleteVehicle _old;_deletes=_deletes+1;
  if(_rays<150 && {_code>0})then{
   private _p=[_x0+(_i+.5)*_s,_y0+(_j+.5)*_s,_z];
   {private _hits=lineIntersectsSurfaces [_p vectorAdd [0,0,1],_p vectorAdd [0,0,-1],objNull,objNull,true,20,_x,_x];_badHits=_badHits+count(_hits select {(_x#2) isEqualTo _new});_rays=_rays+1}forEach ["GEOM","PHYSX","ROADWAY"];
  };
 };
 private _stamp={
  params["_a","_b"];
  private _dx=(_b#0)-(_a#0);private _dy=(_b#1)-(_a#1);private _l2=_dx*_dx+_dy*_dy;
  if(_l2<.0004 || {_l2>1.6*1.6})exitWith{};
  private _loX=0 max floor((((_a#0)min(_b#0))-.42-_x0)/_s);private _hiX=_nx min ceil((((_a#0)max(_b#0))+.42-_x0)/_s);
  private _loY=0 max floor((((_a#1)min(_b#1))-.42-_y0)/_s);private _hiY=_ny min ceil((((_a#1)max(_b#1))+.42-_y0)/_s);
  for "_i" from _loX to _hiX do{for "_j" from _loY to _hiY do{
   private _px=_x0+_i*_s-(_a#0);private _py=_y0+_j*_s-(_a#1);
   private _t=0 max (1 min ((_px*_dx+_py*_dy)/_l2));
   private _d2=(_px-_t*_dx)^2+(_py-_t*_dy)^2;
   private _v=if(_d2<=.18^2)then{2}else{if(_d2<=.42^2)then{1}else{0}};
   if(_v>0)then{
    private _key=_i+_j*_stride;private _old=_state getOrDefault [_key,0];
    if(_v>_old)then{
     _state set [_key,_v];_writes=_writes+1;if(_old==1 && {_v==2})then{_cutOverBerm=_cutOverBerm+1};
     {private _aI=_i+(_x#0);private _aJ=_j+(_x#1);if(_aI>=0 && {_aI<_nx} && {_aJ>=0} && {_aJ<_ny})then{private _dk=_aI+_aJ*_nx;if(!(_dirty getOrDefault [_dk,false]))then{_dirty set [_dk,true];_queue pushBack _dk}}}forEach [[-1,-1],[-1,0],[0,-1],[0,0]];
    }else{_repeat=_repeat+1};
   };
  }};
 };
 private _flush={
  private _start=diag_tickTime;
  private _keys=_queue select [0,6 min count _queue];_queue deleteRange [0,count _keys];
  {private _i=_x mod _nx;private _j=floor(_x/_nx);private _k=_i+_j*_stride;
   private _code=(_state getOrDefault [_k,0])+3*(_state getOrDefault [_k+1,0])+9*(_state getOrDefault [_k+_stride+1,0])+27*(_state getOrDefault [_k+_stride,0]);
   if(_code!=(_codes getOrDefault [_x,0]))then{[_i,_j,_code]call _leaf;_codes set [_x,_code]};_dirty deleteAt _x;
  }forEach _keys;
  _peak=_peak max count _nodes;
  private _ms=(diag_tickTime-_start)*1000;_maxMs=_maxMs max _ms;if(count _keys>0)then{_timings pushBack _ms};
 };
 diag_log "Z80_LITE03C_PREVIEW_READY";if(hasInterface)then{hint "Circle and figure-eight test: watch the vehicle.";sleep 4}; private _routeRecords=[];private _traces=[];private _activeCar=objNull;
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
    for "_j" from 1 to 54 do{
     private _ang=_theta*(1-2*_j/54);
     _path pushBack [4000+_sgn*(_a+_r*cos _ang),4000+_r*sin _ang,0,2.4];
    };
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
  private _agent=createAgent ["C_man_1",[3978,3984,0],[],0,"NONE"];_agent moveInDriver _c;_agent setBehaviour "CARELESS";
  _c engineOn true;sleep .5;
  private _previous=_offsets apply {_c modelToWorldWorld _x};
  private _samples=0;private _bad=0;private _dist=0;private _maxStep=0;private _cp=0;private _start=time;private _last=time;private _before=_writes;private _lastSample=time;private _wDist=[0,0,0,0];
  _c setDriveOnPath _path;
  while{time-_start<100 && {_cp<count _checkpoints} && {count _nodes<15000} && {_valid}}do{
   sleep .01;_samples=_samples+1;private _dt=time-_lastSample;_lastSample=time;
   private _curr=_offsets apply {_c modelToWorldWorld _x};
   private _good=local _c && {isTouchingGround _c};
   for "_k" from 0 to 3 do{
    private _a=_previous#_k;private _b=_curr#_k;private _d=_a distance2D _b;_maxStep=_maxStep max _d;
    private _limit=1.6 min (.25+1.6*(abs(speed _c)/3.6+1)*_dt);if(_good && {_d>=.02} && {_d<=_limit})then{[_a,_b]call _stamp;_traces pushBack [_a,_b];_wDist set [_k,(_wDist#_k)+_d]}else{if(_d>_limit || {!_good})then{_bad=_bad+1}};
   };
   _previous=_curr;call _flush;
   if((getPosWorld _c)distance2D (_checkpoints#_cp)<2.1)then{_cp=_cp+1};
   if(time-_last>4)then{_last=time;diag_log format["Z80_LITE03C_DRIVE mode=%1 cp=%2 pos=%3 speed=%4 nodes=%5 state=%6 bad=%7 queued=%8",_mode,_cp,getPosWorld _c,speed _c,count _nodes,count _state,_bad,count _queue]};
  };
  private _ok=_cp==count _checkpoints && {_samples>50} && {_writes>_before} && {_bad<.15*_samples*4};
  if(!_ok)then{_valid=false};
  private _row=[_mode,_ok,_cp,_samples,_bad,_wDist,_maxStep,_writes-_before,time-_start];
  _routeRecords pushBack _row;diag_log format["Z80_LITE03C_ROUTE %1",_row];
  deleteVehicle _agent;deleteVehicle _c;sleep .25;
 }forEach ["circle","eight"];
 private _drainUntil=time+120;while{count _queue>0 && {time<_drainUntil} && {_valid}}do{sleep .01;call _flush}; if(count _queue>0)then{_valid=false}; private _before=_writes;private _beforeObjects=_creates;
 { _x call _stamp }forEach _traces;call _flush;
 private _idempotent=_writes==_before && {_creates==_beforeObjects};
 private _unique=count ((values _nodes) arrayIntersect (values _nodes));
 private _water=0;private _berm=0;{if(_y==2)then{_water=_water+1}else{_berm=_berm+1}}forEach _state;
 _timings sort true;private _p95=if(count _timings>0)then{_timings#(floor(.95*((count _timings)-1)))}else{0};
 _valid=_valid && {_idempotent} && {_cutOverBerm>0} && {_badHits==0} && {_unique==count _nodes} && {_creates-_deletes==count _nodes} && {count _routeRecords==2} && {_water>0};
 diag_log format["Z80_LITE03C_RESULT valid=%1 nodes=%2 unique=%3 peak=%4 creates=%5 deletes=%6 writes=%7 water=%8 berm=%9 overlap=%10 replay=%11 traces=%12 rays=%13 hits=%14 maxFlushMs=%15 p95FlushMs=%16 routes=%17 fps=%18",_valid,count _nodes,_unique,_peak,_creates,_deletes,_writes,_water,_berm,_cutOverBerm,_idempotent,count _traces,_rays,_badHits,_maxMs,_p95,_routeRecords,diag_fps];
 if(_valid)then{diag_log "Z80_LITE03C_PASS";if(hasInterface)then{hint "Circle / figure-eight complete"}}else{diag_log "Z80_LITE03C_FAIL criteria";if(hasInterface)then{hint "Test incomplete - inspect track"}};
};
