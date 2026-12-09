if(!isServer)exitWith{};
[] spawn {
 waitUntil{sleep .1;time>0};
 diag_log "Z80_LITE03B_PROBE_READY";
 private _c=createVehicle ["C_Offroad_01_F",[4000,3990,0],[],0,"CAN_COLLIDE"];
 _c setDir 0;_c setPosATL [4000,3990,0];sleep 2;
 private _names=_c selectionNames "Memory";private _wh=_names select {((toLower _x) find "wheel")>=0};
 diag_log format["Z80_LITE03B_WHEELS %1",_wh apply {[_x,_c selectionPosition [_x,"Memory"]]}];
 diag_log format["Z80_LITE03B_BOUNDS %1",boundingBoxReal _c];
 deleteVehicle _c;
 if(count _wh>=4)then{diag_log "Z80_LITE03B_PROBE_PASS"}else{diag_log "Z80_LITE03B_PROBE_FAIL"};
};
