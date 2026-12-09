if(!isServer)exitWith{};
[] spawn {
 waitUntil {sleep .1;time>0};
 setDate [2035,6,24,12,0];0 setRain 0;0 setOvercast 0;0 setFog 0;
 private _ok=true;
 {
  private _obj=createVehicle [_x#0,[_x#1,4000,0],[],0,"CAN_COLLIDE"];
  _obj setVectorDirAndUp [[0,1,0],[0,0,1]];
  _obj setPosWorld [_x#1,4000,(getTerrainHeightASL [_x#1,4000])+.005];
  private _hits=0;private _xx=_x#1;private _zz=getTerrainHeightASL [_xx,4000];
  {private _kind=_x;{private _pos=[_xx+_x,4000,_zz];private _r=lineIntersectsSurfaces [_pos vectorAdd [0,0,2],_pos vectorAdd [0,0,-1],objNull,objNull,true,20,_kind,_kind];_hits=_hits+count(_r select {(_x#2) isEqualTo _obj})}forEach [-.8,0,.8,1,1.2]}forEach ["GEOM","PHYSX","ROADWAY"];
  if(isNull _obj || {_hits!=0})then{_ok=false};
  diag_log format["Z80_LITE03A_MODEL %1 %2 %3 LODS=%4 HITS=%5",_x#0,getModelInfo _obj,boundingBoxReal _obj,allLODs _obj,_hits];

 }forEach [["Z80_MudLite02W_Rut",3991],["Z80_MudLite03A_Near",3997],["Z80_MudLite03A_Medium",4003],["Z80_MudLite03A_Far",4009]];
 if(_ok)then{diag_log "Z80_LITE03A_READY"}else{diag_log "Z80_LITE03A_FAIL"};
};
