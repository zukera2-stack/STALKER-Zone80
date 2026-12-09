if(!isServer)exitWith{};
[] spawn {
 waitUntil{sleep .1;time>0};
 setDate[2035,6,24,12,0];0 setRain 0;0 setOvercast 0;0 setFog 0;
 private _z=getTerrainHeightASL[4000,4000];
 private _root="\z80_mud_lite03c2r1a\models\";
 private _valid=true;private _objs=[];private _retired=[];private _swaps=0;private _rays=0;private _hits=0;
 private _make={
  params["_name","_xy"];private _p=[_xy#0,_xy#1,_z+.005];
  private _o=createSimpleObject[_root+_name+".p3d",_p,false];
  if(isNull _o)exitWith{_valid=false;objNull};
  _o setDir 0;_o setPosWorld _p;private _bb=boundingBoxReal _o;
  if(abs(((_bb#1)#0)-((_bb#0)#0)-4)>.01 || {abs(((_bb#1)#1)-((_bb#0)#1)-4)>.01})then{_valid=false};
  diag_log format["Z80_C2R1A_MODEL %1 %2 %3",_name,getModelInfo _o,_bb];_o
 };
 {private _o=[_x#0,_x#1]call _make;_objs pushBack _o}forEach [["old",[3988,3986]],["cross",[3994,3986]],["recut",[4000,3986]]];
 private _p=[3994,3993];private _current=["rev_old",_p]call _make;private _rev=1;
 diag_log "Z80_C2R1A_READY";
 if(hasInterface)then{hint "Left: original. Center: new crossing, 28x24cm lips, 4cm high. Right: re-cut. Behind center: sequential revision test."};
 sleep 3;
 private _apply={
  params["_wanted","_name"];
  if(_wanted<=_rev)exitWith{false};
  if(_wanted!=_rev+1)exitWith{_valid=false;false};
  private _new=[_name,_p]call _make;if(isNull _new)exitWith{false};
  private _old=_current;_current=_new;_rev=_wanted;deleteVehicle _old;_retired pushBack _old;_swaps=_swaps+1;
  diag_log format["Z80_C2R1A_REV %1 %2",_rev,_name];true
 };
 private _a=[2,"rev_cross"]call _apply;
 sleep 3;
 private _b=[3,"rev_recut"]call _apply;
 private _repeat=[3,"rev_recut"]call _apply;private _stale=[2,"rev_cross"]call _apply;
 _objs pushBack _current;sleep .25;
 private _gone=({!isNull _x}count _retired)==0;
 private _live=(allSimpleObjects [])select{((getModelInfo _x)#1)find "z80_mud_lite03c2r1a">=0};
 {
  private _o=_x;private _p=getPosWorld _o;
  {private _rs=lineIntersectsSurfaces[_p vectorAdd[0,0,1],_p vectorAdd[0,0,-1],objNull,objNull,true,20,_x,_x];_hits=_hits+count(_rs select{(_x#2)isEqualTo _o});_rays=_rays+1}forEach["GEOM","PHYSX","ROADWAY"];
 }forEach _objs;
 _valid=_valid && {_a} && {_b} && {!_repeat} && {!_stale} && {_gone} && {count _live==4} && {_swaps==2} && {_hits==0};
 diag_log format["Z80_C2R1A_RESULT valid=%1 rev=%2 swaps=%3 live=%4 retiredGone=%5 replay=%6 rays=%7 hits=%8 fps=%9",_valid,_rev,_swaps,count _live,_gone,(!_repeat && {!_stale}),_rays,_hits,diag_fps];
 if(_valid)then{diag_log "Z80_C2R1A_PASS"}else{diag_log "Z80_C2R1A_FAIL"};
 if(hasInterface)then{hint "Compare left / center / right: first rut / crossing with displaced mud / repeated pass. Back sample now revision 3."};
};
