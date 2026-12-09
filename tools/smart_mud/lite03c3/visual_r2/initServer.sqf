if(!isServer)exitWith{};
[] spawn {
 waitUntil{sleep .1;time>0};
 diag_log "Z80_LITE03C3_READY";
 setDate [2035,6,24,12,0];0 setRain 0;0 setOvercast 0;0 setFog 0;
 private _z=getTerrainHeightASL [4000,4000];
 private _objects=[];private _valid=true;private _rays=0;private _hits=0;private _tileTimes=[];private _warmTimes=[];
 private _root="\z80_mud_lite03c3\models\";
 private _make={
  params["_path","_p","_half"];
  private _w=[_p#0,_p#1,_z+.005];
  private _t=diag_tickTime;
  private _o=createSimpleObject [_path,_w,false];
  if(isNull _o)exitWith{_valid=false;[objNull,0]};
  _o setDir 0;_o setPosWorld _w;
  private _ms=(diag_tickTime-_t)*1000;
  private _bb=boundingBoxReal _o;
  if(abs(((_bb#1)#0)-((_bb#0)#0)-2*_half)>.01 || {abs(((_bb#1)#1)-((_bb#0)#1)-2*_half)>.01} || {(getPosWorld _o) distance _w>.001})then{_valid=false};
  [_o,_ms]
 };
 private _check={
  params["_o","_p"];
  private _w=[_p#0,_p#1,_z+.005];
  {
   private _pt=_w vectorAdd _x;
   {private _rs=lineIntersectsSurfaces [_pt vectorAdd [0,0,1],_pt vectorAdd [0,0,-1],objNull,objNull,true,20,_x,_x];_hits=_hits+count(_rs select{(_x#2)isEqualTo _o});_rays=_rays+1}forEach ["GEOM","PHYSX","ROADWAY"];
  }forEach [[0,0,0],[.5,0,0],[-.5,0,0]];
 };
 // Native comparison: accepted single-piece reference, separately placed.
 private _ref=["\z80_mud_lite03c2\models\circle_eight_synthetic.p3d",[4030,4005],12]call _make;
 diag_log format["Z80_LITE03C3_REFERENCE ms=%1 model=%2",_ref#1,getModelInfo(_ref#0)];
 _objects pushBack (_ref#0);
 sleep .25;
 for "_i" from 0 to 3 do{for "_j" from 0 to 3 do{
  private _p=[3991+6*_i,3996+6*_j];
  private _name=format["tile_%1_%2",_i,_j];
  private _v=[_root+_name+".p3d",_p,3]call _make;
  _objects pushBack(_v#0);_tileTimes pushBack(_v#1);
  [_v#0,_p]call _check;
  diag_log format["Z80_LITE03C3_TILE %1 ms=%2 model=%3",_name,_v#1,getModelInfo(_v#0)];
  sleep .04;
 }};
 {private _p=_x#1;private _v=[_root+(_x#0)+".p3d",_p,3]call _make;_objects pushBack(_v#0);[_v#0,_p]call _check;diag_log format["Z80_LITE03C3_SMALL %1 %2",_x#0,_v#1]}forEach [["cross90",[3990,3982]],["oblique",[3998,3982]]];
 // Controlled, precompiled local revision swap. This is not arbitrary runtime mesh creation.
 private _p=[3982,3982];
 private _v=[_root+"rev_single.p3d",_p,3]call _make;private _current=_v#0;private _revision=1;private _swaps=0;private _retired=[];
 diag_log format["Z80_LITE03C3_REV_INITIAL %1 %2",_revision,getModelInfo _current];
 sleep 1;
 // Warm the new template separately; record cold cost explicitly.
 private _warm=[_root+"rev_cross.p3d",[3970,3982],3]call _make;private _coldRevMs=_warm#1;deleteVehicle (_warm#0);
 for "_i" from 1 to 5 do{
  private _t=[_root+"rev_cross.p3d",[3970,3982],3]call _make;
  _warmTimes pushBack(_t#1);deleteVehicle (_t#0);sleep .05;
 };
 private _replace={
  params["_requested"];
  if(_requested<=_revision)exitWith{false};
  if(_requested!=2)exitWith{_valid=false;false};
  private _v=[_root+"rev_cross.p3d",_p,3]call _make;
  if(isNull(_v#0))exitWith{_valid=false;false};
  private _old=_current;_current=_v#0;_revision=_requested;deleteVehicle _old;_retired pushBack _old;_swaps=_swaps+1;
  diag_log format["Z80_LITE03C3_REV_APPLY revision=%1 ms=%2 oldDeleted=%3",_revision,_v#1,isNull _old];
  true
 };
 private _applied=[2]call _replace;private _handle=_current;
 private _replay=[2]call _replace;
 private _oldReplay=[1]call _replace;
 _objects pushBack _current;
 [_current,_p]call _check;
 sleep .15;private _retiredGone=({!isNull _x}count _retired)==0;private _live=(allSimpleObjects []) select {((getModelInfo _x)#1) find "z80_mud_lite03c3" >= 0};private _liveCount=count _live;diag_log format["Z80_LITE03C3_CLEANUP retiredGone=%1 liveC3=%2 expected=19",_retiredGone,_liveCount];private _unique=count (_objects arrayIntersect _objects);
 _valid=_valid && {_retiredGone} && {_liveCount==19} && {_applied} && {!_replay} && {!_oldReplay} && {_current isEqualTo _handle} && {_revision==2} && {_swaps==1} && {_unique==20} && {_hits==0};
 _tileTimes sort true;_warmTimes sort true;
 private _sum=0;{_sum=_sum+_x}forEach _tileTimes;private _maxTile=selectMax _tileTimes;private _p95=_tileTimes#(ceil(.95*count _tileTimes)-1);
 diag_log format["Z80_LITE03C3_RESULT valid=%1 objects=%2 rays=%3 hits=%4 refMs=%5 tileMaxMs=%6 tileP95Ms=%7 tileSumMs=%8 coldRevMs=%9 warmMs=%10 swaps=%11 replay=%12 fps=%13",_valid,_unique,_rays,_hits,_ref#1,_maxTile,_p95,_sum,_coldRevMs,_warmTimes,_swaps,(!_replay && {!_oldReplay}),diag_fps];
 if(_valid)then{diag_log "Z80_LITE03C3_PASS"}else{diag_log "Z80_LITE03C3_FAIL criteria"};
 if(hasInterface)then{hint "C3: left updated crossing; middle/right optimized crossings. Large tiled surface north, original reference east. Inspect joins."};
 sleep 3;
 diag_log format["Z80_LITE03C3_STEADY_SAMPLE fps=%1 fpsMin=%2 objects=%3",diag_fps,diag_fpsMin,_unique];
};
