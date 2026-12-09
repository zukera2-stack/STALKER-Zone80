if(!isServer)exitWith{};
[] spawn {
 waitUntil{sleep .1;time>0};
 diag_log "Z80_LITE03C1W_READY";
 setDate [2035,6,24,12,0];0 setRain 0;0 setOvercast 0;0 setFog 0;
 private _z=getTerrainHeightASL [4000,4000];private _flat=true;
 {if(abs(getTerrainHeightASL _x-_z)>.01)then{_flat=false}}forEach [[3979,3985],[4021,3985],[3979,4015],[4021,4015]];
 if(!_flat)exitWith{diag_log "Z80_LITE03C1W_FAIL nonflat"};
 private _root="\z80_mud_lite03c1w\models\";
 private _base=createSimpleObject [_root+"mud_base.p3d",[4000,4000,_z+.005],false];
 _base setPosWorld [4000,4000,_z+.005];
 private _objects=[];private _records=[];private _bins=createHashMap;private _seen=createHashMap;private _proposals=[];
 private _valid=!isNull _base;private _adds=0;private _replaces=0;private _duplicates=0;private _cross=0;private _rays=0;private _hits=0;private _angles=0;private _clamped=0;private _maxTurn=0;private _maxMs=0;private _timings=[];
 private _make={
  params["_name","_p","_dir"];
  private _obj=createSimpleObject [_root+_name+".p3d",_p,false];
  if(isNull _obj)then{_valid=false}else{_obj setDir _dir;_obj setPosWorld _p};
  _obj
 };
 private _angle={params["_a","_b"];((_b-_a+540)mod 360)-180};
 private _dir={params["_a","_b"];((_b#0)-(_a#0)) atan2 ((_b#1)-(_a#1))};
 private _key={params["_a","_b"];private _p=[round((_a#0)*100),round((_a#1)*100)];private _q=[round((_b#0)*100),round((_b#1)*100)]; if((_p#0)>(_q#0)||{(_p#0)==(_q#0)&&{(_p#1)>(_q#1)}})then{private _tmp=_p;_p=_q;_q=_tmp};format["%1:%2:%3:%4",_p#0,_p#1,_q#0,_q#1]};
 private _quant={params["_v"];private _a=round _v;if(abs _a>5)then{_clamped=_clamped+1};(0 max (10 min (_a+5)))};
 // Tests one bank against the other actual swept centerline, not proximity of centers alone.
 private _bankHit={
  params["_a","_b","_c","_d","_side"];
  private _dx=(_b#0)-(_a#0);private _dy=(_b#1)-(_a#1);
  private _l=sqrt(_dx*_dx+_dy*_dy);if(_l<.01)exitWith{false};
  private _vx=(_d#0)-(_c#0);private _vy=(_d#1)-(_c#1);
  private _v2=_vx*_vx+_vy*_vy;if(_v2<.0001)exitWith{false};
  private _hit=false;
  {private _t=_x;
   {private _offset=_x*_side;private _px=(_a#0)+_t*_dx+_offset*_dy/_l-(_c#0);private _py=(_a#1)+_t*_dy-_offset*_dx/_l-(_c#1);
    private _u=0 max (1 min ((_px*_vx+_py*_vy)/_v2));
    if(((_px-_u*_vx)^2+(_py-_u*_vy)^2)<.15^2)then{_hit=true};
   }forEach [.16,.29,.40];
  }forEach [0,.25,.5,.75,1];
  _hit
 };
 private _add={
  params["_a","_b","_start","_end"];
  private _t=diag_tickTime;
  private _k=[_a,_b]call _key;
  if(_seen getOrDefault [_k,false])exitWith{_duplicates=_duplicates+1};
  _seen set [_k,true];_proposals pushBack [_a,_b,_start,_end];
  private _heading=[_a,_b]call _dir;private _p=[((_a#0)+(_b#0))*.5,((_a#1)+(_b#1))*.5,_z+.005];
  private _i=[_start]call _quant;private _j=[_end]call _quant;
  if(_i!=5||{_j!=5})then{_angles=_angles+1};
  _maxTurn=_maxTurn max (abs _start max abs _end);
  private _ix=floor(_p#0);private _iy=floor(_p#1);private _mask=3;private _near=[];private _dup=false;
  for "_x" from (_ix-1)to(_ix+1)do{for "_y" from (_iy-1)to(_iy+1)do{
   {private _rec=_records#_x;private _d=_p distance2D (_rec#0);private _da=abs([_heading,_rec#1]call _angle);_da=_da min (180-_da);
    if(_d<.055 && {_da<3})then{_dup=true};
    if(_d<.62 && {_da>=22})then{_near pushBack _x};
   }forEach (_bins getOrDefault [format["%1:%2",_x,_y],[]]);
  }};
  if(_dup)exitWith{_duplicates=_duplicates+1};
  if(count _near>0)then{
   private _did=false;
   {private _rec=_records#_x;private _oldMask=_rec#4;private _newMask=_oldMask;
    if([_a,_b,_rec#6,_rec#7,-1]call _bankHit)then{_mask=2*floor(_mask/2);_did=true};
    if([_a,_b,_rec#6,_rec#7,1]call _bankHit)then{_mask=_mask mod 2;_did=true};
    if([_rec#6,_rec#7,_a,_b,-1]call _bankHit)then{_newMask=2*floor(_newMask/2);_did=true};
    if([_rec#6,_rec#7,_a,_b,1]call _bankHit)then{_newMask=_newMask mod 2;_did=true};
    if(_newMask!=_oldMask)then{
     private _new=[format["r%1_%2_%3",_rec#2,_rec#3,_newMask],_rec#0,_rec#1]call _make;
     if(!isNull _new)then{deleteVehicle (_rec#5);_rec set[4,_newMask];_rec set[5,_new];_records set[_x,_rec];_replaces=_replaces+1};
    };
   }forEach _near;
   if(_did)then{_cross=_cross+1};
  };
  private _obj=[format["r%1_%2_%3",_i,_j,_mask],_p,_heading]call _make;
  if(isNull _obj)exitWith{};
  private _n=count _records;
  _records pushBack [_p,_heading,_i,_j,_mask,_obj,_a,_b];
  private _bin=format["%1:%2",_ix,_iy];private _ids=_bins getOrDefault [_bin,[]];_ids pushBack _n;_bins set[_bin,_ids];_adds=_adds+1;
  if(_rays<120)then{
   {private _rs=lineIntersectsSurfaces [_p vectorAdd[0,0,1],_p vectorAdd[0,0,-1],objNull,objNull,true,20,_x,_x];_hits=_hits+count(_rs select{(_x#2)isEqualTo _obj});_rays=_rays+1}forEach ["GEOM","PHYSX","ROADWAY"];
  };
  private _ms=(diag_tickTime-_t)*1000;_maxMs=_maxMs max _ms;_timings pushBack _ms;
 };
 // 8m squares: one old, one large-period plain, one local material, one world material.
 // Two more 8m samples split into four rotated 4m tiles, same material and extent.
 private _samples=["pool_old","pool_plain","pool_local","pool_world"];
 private _sampleHandles=[];
 {private _p=[3980+_forEachIndex*10,3977,_z+.005];
  private _o=[_x,_p,0]call _make;_sampleHandles pushBack _o;
  diag_log format["Z80_LITE03C1W_POOL %1 %2 %3",_x,getModelInfo _o,boundingBoxReal _o];
 }forEach _samples;
 {
  private _m=_x;private _cx=3990+20*_forEachIndex;
  {private _p=[_cx+(_x#0),3967+(_x#1),_z+.005];
   private _o=[_m,_p,_x#2]call _make;_sampleHandles pushBack _o;
  }forEach [[-2,-2,0],[2,-2,90],[-2,2,270],[2,2,180]];
  diag_log format["Z80_LITE03C1W_ROTATED_POOL %1 center=%2",_m,_cx];
 }forEach ["tile_local","tile_world"];
 if(({isNull _x}count _sampleHandles)!=0)then{_valid=false};
 diag_log format["Z80_LITE03C1W_SAMPLE_COUNT %1",count _sampleHandles];
 diag_log "Z80_LITE03C1W_PREVIEW_READY";
 if(hasInterface)then{hint "Pools left-right: old / macro plain / local Super / world Super. Behind: rotated local / rotated world. Circle and eight begin.";sleep 4};
 private _routeRecords=[];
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
  while{time-_start<100 && {_cp<count _checkpoints} && {count _records<1600} && {_valid}}do{
   sleep .02;_samples=_samples+1;
   private _dt=time-_lastSample;_lastSample=time;private _curr=_offsets apply {_c modelToWorldWorld _x};
   private _good=local _c && {isTouchingGround _c};
   for "_k" from 0 to 3 do{
    private _a=_prev#_k;private _b=_curr#_k;private _d=_a distance2D _b;
    private _limit=1.6 min (.25+1.6*(abs(speed _c)/3.6+1)*_dt);
    if(!_good||{_d>_limit})then{_bad=_bad+1;_anchors set[_k,_b];_pending set[_k,[]]}else{
     if(_d>=.005)then{
      _wDist set[_k,(_wDist#_k)+_d];
      private _origin=_anchors#_k;
      // Exact .75m chord: solve circle/line intersection on the latest observed motion segment.
      private _guard=0;
      while{_origin distance2D _b>=.75 && {_guard<3}}do{
       _guard=_guard+1;
       private _dx=(_b#0)-(_a#0);private _dy=(_b#1)-(_a#1);private _px=(_a#0)-(_origin#0);private _py=(_a#1)-(_origin#1);
       private _aa=_dx*_dx+_dy*_dy;private _bb=2*(_px*_dx+_py*_dy);private _cc=_px*_px+_py*_py-.75^2;
       private _disc=(_bb*_bb-4*_aa*_cc)max 0;
       private _t=0 max (1 min ((-_bb+sqrt _disc)/(2*_aa)));
       private _next=[(_a#0)+_t*_dx,(_a#1)+_t*_dy,(_b#2)];
       if(abs((_origin distance2D _next)-.75)>.015)exitWith{_bad=_bad+1;_origin=_b;_pending set[_k,[]]};
       private _h=[_origin,_next]call _dir;private _pend=_pending#_k;private _join=0;
       if(count _pend>0)then{
        _join=([_pend#2,_h]call _angle)/2;
        [_pend#0,_pend#1,_pend#3,_join]call _add;
       };
       _pending set[_k,[_origin,_next,_h,-_join]];_origin=_next;_a=_next;
      };
      _anchors set[_k,_origin];
     };
    };
   };
   _prev=_curr;
   if((getPosWorld _c)distance2D (_checkpoints#_cp)<2.1)then{_cp=_cp+1};
   if(time-_last>4)then{_last=time;diag_log format["Z80_LITE03C1W_DRIVE mode=%1 cp=%2 pos=%3 speed=%4 segments=%5 duplicate=%6 crossing=%7 bad=%8 fps=%9",_mode,_cp,getPosWorld _c,speed _c,_adds,_duplicates,_cross,_bad,diag_fps]};
  };
  {if(count _x>0)then{[_x#0,_x#1,_x#3,0]call _add}}forEach _pending;
  private _ok=_cp==count _checkpoints && {_samples>50} && {_adds>_before} && {_bad<.15*_samples*4};
  if(!_ok)then{_valid=false};
  private _row=[_mode,_ok,_cp,_samples,_bad,_wDist,_adds-_before,time-_start];_routeRecords pushBack _row;diag_log format["Z80_LITE03C1W_ROUTE %1",_row];
  deleteVehicle _agent;deleteVehicle _c;sleep .25;
 }forEach ["circle","eight"];
 private _before=_adds;private _rep=_replaces;
 private _replay=+_proposals;{_x call _add}forEach _replay;
 private _idempotent=_adds==_before && {_replaces==_rep};
 private _handles=_records apply {_x#5};private _unique=count (_handles arrayIntersect _handles);
 _timings sort true;private _p95=if(count _timings>0)then{_timings#(floor(.95*((count _timings)-1)))}else{0};
 _valid=_valid && {_idempotent} && {_cross>0} && {_hits==0} && {_unique==count _records} && {count _routeRecords==2} && {_adds<1600} && {_angles>0};
 diag_log format["Z80_LITE03C1W_RESULT valid=%1 segments=%2 unique=%3 replacements=%4 duplicates=%5 crossing=%6 angled=%7 clamped=%8 maxHalfTurn=%9 replay=%10 proposals=%11 rays=%12 hits=%13 maxMs=%14 p95Ms=%15 routes=%16 fps=%17",_valid,_adds,_unique,_replaces,_duplicates,_cross,_angles,_clamped,_maxTurn,_idempotent,count _replay,_rays,_hits,_maxMs,_p95,_routeRecords,diag_fps];
 if(_valid)then{diag_log "Z80_LITE03C1W_PASS";if(hasInterface)then{hint "Circle / eight complete. Compare large pools and rotated tiles."}}else{diag_log "Z80_LITE03C1W_FAIL criteria"};
};
