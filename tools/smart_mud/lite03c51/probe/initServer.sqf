if(!isServer)exitWith{};
[] spawn {
 waitUntil{sleep .1;time>0};
 private _z=getTerrainHeightASL[4000,4000];
 private _probe={
  params["_label","_path","_p","_width"];
  private _o=createSimpleObject[_path,_p,false];
  private _ok=false;private _bb=[];private _info=[];
  if(!isNull _o)then{_o setPosWorld _p;_bb=boundingBoxReal _o;_info=getModelInfo _o;_ok=abs(((_bb#1)#0)-((_bb#0)#0)-_width)<.01};
  diag_log format["Z80_C51_PROBE %1 ok=%2 null=%3 bb=%4 info=%5",_label,_ok,isNull _o,_bb,_info];
  _ok
 };
 private _base=getMissionPath "";
 diag_log format["Z80_C51_MISSION_PATH %1",_base];
 private _early=["early",getMissionPath "early.p3d",[3994,4000,_z+.02],2]call _probe;
 diag_log "Z80_C51_READY";
 sleep 18;
 private _late=["late_absolute","D:\Zone80\SmartMudLite03C51_20261209\late\late_a.p3d",[4000,4000,_z+.02],4]call _probe;
 private _new=["late_unique","D:\Zone80\SmartMudLite03C51_20261209\late\late_b.p3d",[4006,4000,_z+.02],6]call _probe;
 diag_log format["Z80_C51_RESULT early=%1 late=%2 unique=%3",_early,_late,_new];
 // Probe completion is distinct from positive loader support.
 diag_log "Z80_C51_DONE";
};
