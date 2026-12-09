waitUntil {!isNull player};
player setPosATL [3996,3997,0];player setDir 25;player allowDamage false;
player addAction ["Replay mud test",{missionNamespace setVariable ["Z80_LITE03B_busy",true];missionNamespace setVariable ["Z80_LITE03B_start",true]},nil,6,false,true,"","(missionNamespace getVariable ['Z80_LITE03B_visualReady',false]) && !(missionNamespace getVariable ['Z80_LITE03B_busy',true])"];
diag_log "Z80_LITE03B_PLAYER_READY";
