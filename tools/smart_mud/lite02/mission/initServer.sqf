if (!isServer) exitWith {};
[] spawn {
 waitUntil {sleep .1;time>0};
 diag_log "Z80_LITE02_READY"; diag_log format["Z80_LITE02_PATCHES %1",["Z80_MudLite02","A3_Characters_F_Civil","A3_Map_VR","A3_Soft_F_Offroad_01"] apply {[_x,isClass(configFile>>"CfgPatches">>_x)]}];
 setDate [2035,6,24,12,0];0 setRain 0;0 setOvercast 0;0 setFog 0;
 private _o=[4000,4000,0];private _z=getTerrainHeightASL _o;
 private _flat=true;
 {private _p=_o vectorAdd _x;if(abs(getTerrainHeightASL _p-_z)>.01)then{_flat=false}}forEach [[-2,-4,0],[2,-4,0],[-2,4,0],[2,4,0]];
 if(!_flat)exitWith{diag_log "Z80_LITE02_FAIL terrain_not_flat"};
 private _valid=true;private _clear=0;private _objects=[];private _rows=[];
 {
  private _name=_x;private _obj=objNull;
  if(_name!="baseline")then{
    if(!isClass(configFile>>"CfgVehicles">>_name))exitWith{_valid=false;diag_log "Z80_LITE02_FAIL missing_class"};
    _obj=createVehicle [_name,_o,[],0,"CAN_COLLIDE"];
    _obj setVectorDirAndUp [[0,1,0],[0,0,1]];
    _obj setPosWorld [4000,4000,_z+.005];sleep .3;
    private _bb=boundingBoxReal _obj;private _lod=allLODs _obj;private _hits=0;
    {private _kind=_x;{private _xy=_x;private _r=lineIntersectsSurfaces [[4000+_xy,4000,_z+2],[4000+_xy,4000,_z-1],objNull,objNull,true,20,_kind,_kind];_hits=_hits+count(_r select {(_x#2) isEqualTo _obj})}forEach [-.8,0,.8,1.0,1.2]}forEach ["GEOM","PHYSX","ROADWAY"];
    diag_log format["Z80_LITE02_MODEL class=%1 model=%2 bb=%3 lods=%4 collisionHits=%5",_name,getModelInfo _obj,_bb,_lod,_hits];
    if(_hits!=0||{count _lod<1}||{((_bb#1)#2)-((_bb#0)#2)<.10})then{_valid=false};
  };
  private _c=createVehicle ["C_Offroad_01_F",_o,[],0,"CAN_COLLIDE"];
  _c setDir 0;_c allowDamage false;_c enableDynamicSimulation false;_c setPosATL [4000,4000,1];_c setVelocity [0,0,0];sleep 4;
  private _h=(getPosWorld _c)#2-_z;
  if(_name=="baseline")then{_clear=_h};
  private _err=_h-_clear;
  private _ok=local _c && {isTouchingGround _c} && {abs(speed _c)<.5} && {abs _err<.025};
  _rows pushBack [_name,_h,_err,_ok];diag_log format["Z80_LITE02_CAR class=%1 height=%2 baselineDelta=%3 touching=%4 pass=%5",_name,_h,_err,isTouchingGround _c,_ok];
  if(!_ok)then{_valid=false};
  deleteVehicle _c;if(!isNull _obj)then{deleteVehicle _obj};sleep .25;
 }forEach ["baseline","Z80_MudLite02_Intact","Z80_MudLite02_Rut"];
 // Side-by-side static visual fixture for future owned Singleplayer QA.
 {
  private _obj=createVehicle [_x#0,[(_x#1),4000,0],[],0,"CAN_COLLIDE"];
  _obj setVectorDirAndUp [[0,1,0],[0,0,1]];_obj setPosWorld [_x#1,4000,(getTerrainHeightASL [_x#1,4000])+.005];
 }forEach [["Z80_MudLite02_Intact",3997],["Z80_MudLite02_Rut",4003]];
 diag_log format["Z80_LITE02_RESULT valid=%1 data=%2 fps=%3",_valid,_rows,diag_fps];
 if(_valid && {count _rows==3})then{diag_log "Z80_LITE02_PASS"}else{diag_log "Z80_LITE02_FAIL criteria"};
};
