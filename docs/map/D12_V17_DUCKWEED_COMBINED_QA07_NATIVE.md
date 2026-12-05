# D12 — QA07: accepted v17 water-follow + QA06b alpha + Wide24 coverage

Date: 2026-12-05. **Native AddonBuilder PASS, Arma loading PASS; owner visual acceptance PENDING.** No production WRP/PBO edited.

## Source and reason
At owner's request, inspected exact `v17_shore_diagnostic/Z80DuckweedWalk17.zone80/init.sqf` (51 lines), including the **actual** event:
```sqf
addMissionEventHandler ["EachFrame",{
  if(Z80_WALK_WAVES) then {
    private _active=if(Z80_WALK_VARIANT==1)then{Z80_WALK_B}else{Z80_WALK_A};
    {_x params ["_o","_px","_py"];_o setPosASLW [_px,_py,0.035]} forEach _active;
  };
}];
```
Also checked QA06c native source. QA06c had `0.018*sin(diag_tickTime*135)` on its water anchor and 20% artificially moved shore. QA07 **removes both**. Calm-water startup and wave toggle match v17; when enabled, water objects reanchor via `setPosASLW [_px,_py,0.035]`. Shore stays grounded. Not a real native water pixel shader, no claim of GPU wave deformation.

## Combined deliverable
- Native Windows candidate: `D:\Zone80\Duckweed_V17_WaterShore_LocalQA07`, build script `D:\Zone80\Duckweed_V17_WaterShore_Source_20261205\build_qa07.py`.
- Texture **water PAA byte-identical** to accepted QA06b; same alpha masks. Transparent holes remain intact.
- Water: full Wide24-derived coverage, no QA06c 2m pilot-edge trimming; actual area 600.488 m² on pilot, 33 P3D models/49128 faces.
- Shore: separate 0.40m fringe, alpha 0.70, `AlphaTest64`, 9 P3D/2860 faces, 25.4862 m². No old land carpet.
- Test geometry area partition PASS; cropped inland carpet 3.7484m², outer perimeter 0 (64m pilot edge is thus sharp and requires **adjacent tiles** for production).
- Native ImageToPAA 2×PASS; AddonBuilder `Build Successful`.
- PBO: `@Zone80DuckweedLayers07\addons\z80_dw_layers07.pbo`, SHA256 `5CF0E5A94D7A3339C995A714FAE6A2586E724822FAE64AE07677B4E197AD2EBF`.
- First Arma launch PID 29768, RPT `profiles_qa06_view\arma3_x64_2026-12-05_20-11-27.rpt`. 20:12:01 `Z80_LAYERS07_READY world=zone80 water=33 shore=9 total=42`. `Z80_LAYERS07_WAVES_INIT enabled=false method=setPosASLW_from_v17`.
- Game left running for visual comparison (QA07 menu: toggle waves, water, shore; teleport and camera). Wave motion **after activating the toggle not yet measured**; do not claim passed actual v17 wave probe before marker `Z80_LAYERS07_V17_WAVE_PROBE`.
- Relaunch after closing game: `D:\Zone80\Duckweed_V17_WaterShore_LocalQA07\START_VIEW_QA07.cmd`. Does not overwrite PBO or shut down someone else's game.

## Further checks
Visually inspect wave/shore alignment, far alpha fade, 8m seams and the exposed pilot 64m square boundary. Next terrain integration must generate neighboring tiles from shared continuous shoreline data, with no arbitrary per-square fade. **Do not promote** without visual approval.