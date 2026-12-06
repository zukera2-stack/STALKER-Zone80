# D12 — QA18 native-waterline duckweed P3D pilot (2026-12-06)

## Status
**12 REAL P3D MODELS GENERATED from local native Arma 3 water + terrain measurements, native PBO built, Arma 3 test mission loaded successfully and left open. Visual owner acceptance and full-sector placement remain pending.** No production WRP or accepted QA16 altered.

## Key design decision
Duckweed is buoyant plant material: keep model surface at **ASL +0.035m**, never -0.35m. The game sea-water plane at these tested features is ASL 0m. Terrain depth is an eligibility and clipping input; initial QA17 uses 0.05m minimum native depth. Chosen QA18 test sites passed QA17 5-point checks; fine sampling masks dry points using engine `surfaceIsWater` and `getTerrainHeightASL`, and polygon clipping prevents dry terrain polygons.

## Input and native probes
Root: `D:\Zone80\Duckweed_QA18_NativePatchPilot`. Source site shortlist `QA17_SectorS04_03\qa17_engine_verified_placements.json`, with 1,127 native-verified candidate 8m patches on 6 polygon groups. A subset of 12 selected positions spans three groups: WATER_W02 (4), WATER_W05 (4), WETLAND_W08 (4).
`QA18_Sample.zone80` loaded on actual Zone80, original WRP only. Logged `Z80_QA18_SAMPLE_BEGIN count=12 resolution=0.25 nodesPerPatch=1089`, then 12 tile-completion messages, 396 rows of 33 samples each, concluding `Z80_QA18_SAMPLE_DONE`. Thus **13,068 native terrain/water samples**, 0.25m sampling per 8m patch. Group centers/positions retained in `patches.json`. Game's own ASL, not source raster with incorrect assumed constant 102m shift. Own sampler process PID 23428 safely stopped after full completion; unrelated games never stopped.

## Geometry
`D:\Zone80\MAKE_DUCKWEED_QA18_MESH.py` interpolates 0.25m samples to 0.125m raster. Builds P3D flat plant surface with spatially continuous world-coordinate deterministic noise at 3.8m / 0.93m / 0.24m; real holes and ragged boundaries from polygon clipping, **not texture alpha**. Masks invalid/dry/shallow terrain before face construction; no dummy geometry beneath land.
- **12 uniquely positioned 8m P3D models**, 41,490 faces, measured mesh area **430.51 m²**.
- P3D format editable MLOD, single visual LOD; reuses accepted QA16 opaque texture and rvmat `zone80_duckweed_v08\materials\duckweed.rvmat`, alpha 255, shader Normal/Basic, unchanged UV scale 0.16m/tile. No production WRP placement.
- Detailed per-object face counts, area and sample min/max in `mesh_report.json`.
- Caution: 41,490 faces / 12 objects ≈3458 faces/object is **too heavy for blindly extrapolating to all 1,127 QA17 candidate patches** (would be ~3.90 million faces at same average complexity). Before mass placement build decimated mesh and LODs, verify FPS.
- Caveat: exact edge/adjacent-tile seam audit and visual QA not yet performed; user should check.

## Packaging and runtime
Source: `source\z80_dw_patch18\models\*.p3d` (12), `data\duckweed_ca.paa` (identical QA16). Native AddonBuilder `Build Successful`.
PBO `@Zone80DuckweedPatch18\addons\z80_dw_patch18.pbo`: **9,123,862 bytes**, SHA256 `53291D98938C14FA808E7484DDD5C1A41A8C97C2D712A8671C99849A46082BC5`.
Preserved original QA16 PBO SHA256 `95C3AE5160F4CEF646215F5EF3D8DD4B81164291228E3E9DD95086F13A33C369`.
Build launcher `BUILD_QA18.ps1`. Guarded game launcher `START_QA18.ps1` / `START_QA18.cmd`.
Native Arma game PID **23376**, responding true, RPT `profiles_game\arma3_x64_2026-12-06_20-58-18.rpt`:
`20:58:52 "Z80_QA18_READY world=zone80 tiles=12 waterPlane=0.035 visible=true"`.
No matching missing model / texture / material / SQF expression errors when checked.
In-game actions: `QA18: NEXT WATER PATCH`, `QA18: PREVIOUS WATER PATCH`, `QA18: DUCKWEED ON/OFF`, `QA18: SCREENSHOT`, `QA18: FREE CAMERA`. Game **left open** for human inspection.
Mission: `QA18_Patches.zone80`, source generator `MAKE_DUCKWEED_QA18_MISSION.py`.

## Next stage
Do not scale 41.5k faces / 12 units directly. Build controlled 0.25m and/or multiresolution simplification preserving outline/holes, estimate face limits and test fps. Validate boundary alignment across neighboring 8m P3Ds (native water 0m), no objects on dry ground, shoreline and navigation exclusion. Then integrate into isolated WRP object layer candidate for S04_03, render in game, benchmark, and only after owner's acceptance consider sector-by-sector regeneration. QA17 verification supports 1,127 candidate positions **not** fully authored P3Ds yet.
