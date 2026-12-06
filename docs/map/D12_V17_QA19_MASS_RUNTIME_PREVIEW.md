# D12 — QA19 massive duckweed placement preview, 1,127 native objects (2026-12-06)

## Status
**Mass placement runtime test SUCCESS — native Arma 3 mission created all 1,127 objects and game left open.** No production WRP or original approved QA16/QA18 PBO altered. This is intentionally a **visual/performance proxy**, not full native site-specific meshing.

## What was placed
- From QA17 native-verified `qa17_engine_verified_placements.json`, 1,127 positions already passed Arma engine `surfaceIsWater` and 0.05m minimum depth at center and all four 8m patch corners.
- Six water polygon groups: WATER_W01=215, WATER_W02=291, WATER_W03=111, WATER_W04=259, WATER_W05=220, WETLAND_W08=31.
- Local native SQF runtime rechecks each center, then creates simple object `z80_dw_patch18\models\<model>.p3d` at ASL +0.035m.
- For efficiency/repeatable stress-testing, 12 existing terrain-sampled QA18 MLOD P3D motifs are **repeated deterministically** using SHA-256 per location across the 1,127 sites. Models preserve previously approved opaque mid-green QA16 PAA, fractal edges and real water holes.
- IMPORTANT: QA18 mesh outlines were measured at their **12 original pilot locations**, not at the new 1,127 QA19 origins. The QA19 model geometry is not guaranteed to match local banks/dry-land boundaries and **must NOT** be imported into WRP. Generate unique native waterline-correct 8m geometry before production.

## Local artifacts
Root `D:\Zone80\Duckweed_QA19_MassPlacement`.
- Generator `D:\Zone80\MAKE_DUCKWEED_QA19.py`.
- Test mission `QA19_MassPlacement.zone80\init.sqf`, static `sites.sqf` and `group_sites.sqf`.
- Standalone source mod `@Zone80DuckweedMass19` contains byte-identical copies of QA18 and QA16 addons; nothing was rebuilt/overwritten.
- Pinned QA18 PBO `z80_dw_patch18.pbo` SHA256 `53291D98938C14FA808E7484DDD5C1A41A8C97C2D712A8671C99849A46082BC5`.
- Guarded native launcher `START_QA19.ps1` and `START_QA19.cmd`, prevents launching if any Arma process exists.
- Manifest `mass_report.json`.
- Game currently left running, PID **28868**, profile `profiles_game`.

## Native run and performance
Initial QA19 run PID 32444 launched and placed all 1,127, but game was started with -limitFPS=30 and before/after cameras differed, so results were **not** comparable. This own game was stopped, launcher was modified to remove -limitFPS and mission corrected to warm up and fix camera to a single group site before/after, then re-launched in distinct RPT.

Authoritative native RPT `profiles_game\arma3_x64_2026-12-06_21-17-14.rpt`:
- 21:17:51 `Z80_QA19_BASELINE_START count=1127 fps=55.9441`
- 21:18:04 `Z80_QA19_BASELINE_DONE samples=12 avgFPS=56.7028`
- 21:18:05 `Z80_QA19_SPAWN_DONE candidates=1127 created=1127 elapsed=1.304 fps=57.554`
- 21:18:05 `Z80_QA19_TRAVEL group=WATER_W01 x=46768 y=36040 count=215 fps=51.2821`
- 21:18:05 `Z80_QA19_READY world=zone80 groups=6 models=1127 fps=51.2821`
- 21:18:17 `Z80_QA19_FULL_FPS samples=12 mean=57.2848`.
No missing model/texture/material, missing addons or SQF expression errors detected. Mean after objects ~0.6 FPS above baseline, i.e. **no measurable loss for this camera and short native test**, not evidence of full-world performance. Rendering engine could be limiting visible instances through frustum/occlusion/distance and view settings. Full QA19 process Working Set previously ~3,361MB.

Proximity to player's initial position (XY [46780,36048]), from source instances (not actual frustum visibility):
- 50m: 18 instances
- 100m: 56
- 200m: 156
- 500m: 346
- 800m: 398
- **1200m: 506 candidate instances**
- 1800m: 562.
Assuming the repeated 12 original QA18 faces as instance-equivalent counts: ~3,906,276 placed faces and ~1,755,862 faces within the 1200m distance circle. This is potential geometry, **not engine-confirmed actually rendered triangles/draw calls**.

## In-game controls
- `QA19: NEXT WATER BODY`, `QA19: PREV WATER BODY`: jump among six groups.
- `QA19: MODE (OFF / 25% / 100%)`: hide all / quarter / full models, without changing mission viewpoint. The test starts at 100%.
- `QA19: SAMPLE FPS 12s`: sample per-mode current camera position and log FPS.
- `QA19: FREE CAMERA`, `QA19: SCREENSHOT`.
The engine was launched using world Zone80, stand-alone mod, developer performance configuration. Do not treat 100% as production-approved placement.

## Next gate
Owner visual review of actual waterline alignment, holes, color and density; site-specific 0.25m native terrain/water sampling for 1,127 origins, regenerate unique P3D contours, optimize LOD and exact draw calls where necessary, compare FPS at several crowded views, then isolated WRP candidate import. **Never conflate this stress test with finished map placement.**
