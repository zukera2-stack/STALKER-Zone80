// Client-local, mission lifetime only. No global sea frog sound.
if (!hasInterface || {toLower worldName != "zone80"}) exitWith {};
if (missionNamespace getVariable ["Z80_frogWorkerStarted",false]) exitWith {};
missionNamespace setVariable ["Z80_frogWorkerStarted",true];
[] spawn {
    waitUntil {uiSleep 1; !isNull player};
    private _rows = parseSimpleArray (loadFile "z\zone80\data\sound\frog-zones.txt");
    if (count _rows == 0) exitWith {diag_log "Z80_FROG|ERROR|empty zone index";};
    private _index = createHashMapFromArray _rows; diag_log format ["Z80_FROG|READY|tiles=%1",count _rows];
    private _id = -1;
    private _kind = 0;
    private _anchor = [];
    private _nextSolo = 0;
    private _dayKey = [];
    private _sun = [];
    private _endSolo = 0;
    while {true} do {
        private _dateKey = date select [0,3];
        if !(_dateKey isEqualTo _dayKey) then {
            _dayKey = _dateKey;
            _sun = date call BIS_fnc_sunriseSunsetTime;
        };
        private _twilight = false;
        if (count _sun == 2 && {(_sun select 0) > 0} && {(_sun select 1) > 0}) then {
            private _rise = _sun select 0;
            private _set = _sun select 1;
            _twilight = (daytime >= _rise - 0.75 && {daytime <= _rise + 0.5}) ||
                {daytime >= _set - 0.5 && {daytime <= _set + 0.75}};
        };
        private _best = [];
        private _bestKind = 0;
        private _dist = 1e10;
        private _pos = getPosASL player;
        if (_twilight && {alive player} && {!isNull player}) then {
            private _tx = floor ((_pos select 0)/320);
            private _ty = floor ((_pos select 1)/320);
            for "_dy" from -1 to 1 do {
                for "_dx" from -1 to 1 do {
                    private _tileX = _tx + _dx;
                    private _tileY = _ty + _dy;
                    if (_tileX >= 0 && {_tileX < 256} && {_tileY >= 0} && {_tileY < 256}) then {
                        {
                            _x params ["_sx","_sy","_k"];
                            private _radius = [0,80,100] select _k;
                            if (_pos distance2D [_sx,_sy] <= _radius) then {
                            private _z = (getTerrainHeightASL [_sx,_sy]) max 0;
                            private _p = [_sx,_sy,_z+0.5];
                            private _d = _pos distance _p;
                            if (_d <= _radius && {(_k > _bestKind) || {_k == _bestKind && {_d < _dist}}}) then {
                                _best = _p; _bestKind = _k; _dist = _d;
                            };
                            }
                        } forEach (_index getOrDefault [_tileY*256+_tileX,[]]);
                    };
                };
            };
        };
        // One active emitter: closed-water chorus has priority in overlaps.
        // Keep the existing source until leaving its range, preventing restarts on every step.
        private _same = (_bestKind == 0 && {_kind == 0}) || {_bestKind == _kind && {_kind > 0} && {count _anchor == 3} &&
            {_pos distance _anchor <= ([0,80,100] select _kind)}};
        if (_id >= 0 && {_kind == 1} && {diag_tickTime >= _endSolo}) then {_id = -1;};
        if (!_same) then {
            if (_id >= 0) then {stopSound _id;};
            _id = -1; _kind = _bestKind; _anchor = _best; _nextSolo = diag_tickTime + 2 + random 4; diag_log format ["Z80_FROG|ZONE|kind=%1|twilight=%2|daytime=%3",_kind,_twilight,daytime];
        };
        if (_kind == 2 && {_id < 0}) then {
            _id = playSound3D ["z\zone80\data\sound\frog_chorus.ogg",objNull,false,_anchor,0.65,1,100,0,true,true]; diag_log format ["Z80_FROG|PLAY|chorus|id=%1",_id];
        };
        if (_kind == 1 && {_id < 0} && {diag_tickTime >= _nextSolo}) then {
            _id = playSound3D ["z\zone80\data\sound\frog_solo.ogg",objNull,false,_anchor,0.5,1,80,0,true,false];
            diag_log format ["Z80_FROG|PLAY|solo|id=%1",_id]; _endSolo = diag_tickTime + 9.3;
            _nextSolo = diag_tickTime + 24 + random 24;
        };
        uiSleep 2;
    };
};
