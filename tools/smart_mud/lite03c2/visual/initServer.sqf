if(!isServer)exitWith{};
[] spawn {
 waitUntil{sleep .1;time>0};
 diag_log "Z80_LITE03C2_READY";
 setDate [2035,6,24,12,0];0 setRain 0;0 setOvercast 0;0 setFog 0;
 private _z=getTerrainHeightASL [4000,4000];
 private _objects=[];private _valid=true;private _rays=0;private _hits=0;private _maxMs=0;
 {
  _x params["_name","_p","_half"];
  private _flat=true;
  {if(abs(getTerrainHeightASL _x-_z)>.01)then{_flat=false}}forEach [[(_p#0)-_half,(_p#1)-_half],[(_p#0)+_half,(_p#1)-_half],[(_p#0)-_half,(_p#1)+_half],[(_p#0)+_half,(_p#1)+_half]];
  if(!_flat)then{_valid=false;diag_log format["Z80_LITE03C2_FAIL nonflat %1",_name]};
  private _w=[_p#0,_p#1,_z+.005];
  private _t=diag_tickTime;
  private _o=createSimpleObject ["\z80_mud_lite03c2\models\"+_name+".p3d",_w,false];
  _o setDir 0;_o setPosWorld _w;
  private _ms=(diag_tickTime-_t)*1000;_maxMs=_maxMs max _ms;
  if(isNull _o)then{_valid=false}else{
   _objects pushBack _o;
   private _bb=boundingBoxReal _o;
   if(abs(((_bb#1)#0)-((_bb#0)#0)-2*_half)>.01 || {abs(((_bb#1)#1)-((_bb#0)#1)-2*_half)>.01})then{_valid=false};
   diag_log format["Z80_LITE03C2_MODEL %1 %2 bb=%3 createMs=%4",_name,getModelInfo _o,_bb,_ms];
   {
    private _pt=_w vectorAdd _x;
    {private _rs=lineIntersectsSurfaces [_pt vectorAdd [0,0,1],_pt vectorAdd [0,0,-1],objNull,objNull,true,20,_x,_x];_hits=_hits+count(_rs select{(_x#2)isEqualTo _o});_rays=_rays+1}forEach ["GEOM","PHYSX","ROADWAY"];
   }forEach [[0,0,0],[.5,0,0],[-.5,0,0],[0,.5,0],[0,-.5,0]];
  };
 }forEach [["cross_plain",[3982,3982],3],["cross90",[3990,3982],3],["oblique",[3998,3982],3],["circle_eight_synthetic",[4000,4005],12]];
 _valid=_valid && {count _objects==4} && {_hits==0};
 diag_log format["Z80_LITE03C2_RESULT valid=%1 objects=%2 rays=%3 hits=%4 maxCreateMs=%5 fps=%6",_valid,count _objects,_rays,_hits,_maxMs,diag_fps];
 if(_valid)then{diag_log "Z80_LITE03C2_PASS"}else{diag_log "Z80_LITE03C2_FAIL criteria"};
 if(hasInterface)then{hint "STATIC CONTOUR TEST. Left: plain water. Middle: material. Right: oblique. Large patch behind: synthetic circle/eight. Inspect crossing banks and water."};
};
