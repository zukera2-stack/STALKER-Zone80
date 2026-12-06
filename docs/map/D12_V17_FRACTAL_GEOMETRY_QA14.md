# D12 — QA14 Fractal Geometry Duckweed / native Arma 3 visual A/B (2026-12-06)

## Status
**Native PBO built and Arma 3 mission launched. Ready for owner visual inspection; NOT yet visually accepted.** No production WRP or accepted v17 / QA13 modified.

## What changed
- Carried forward unchanged QA13 1024² opaque PAA, SHA256 `A0F086E0CEFCF04098353EDA1CDE3D59FD6F5B117DBF6F1C6ED6AA4EE63FB469`. No transparent materials and no changes to RVMAT. `Normal/Basic` with `AlphaTest128,NoZWrite` remains.
- Rebuilt 22 of 23 MLOD P3D islands from pinned v17 native water heights (`native_heights.npy`), with `0.125 m` sampling and all the same 8m chunk origins. `shore_04_06` became empty under the new field; preserved exact baseline QA13 model of that one micro-fragment (31 original faces) under the new isolated texture namespace, yielding **23/23 P3Ds**. No new chunks placed beyond accepted footprint.
- Edge irregularity: smooth deterministic world-coordinate fractal noise at 2.4m / 0.72m / 0.23m, amplitudes respectively .26/.12/.045 in density-field units. Base wet/dry, bank setback and shore gate retained from v17. New coverage bounded by a 3-cell (0.375m) dilation of original v17 mask to prevent rogue isolated distant patches.
- Water holes: separate deterministic multiscale noise at 1.7/.57/.23 m, threshold quantile .78, interior-distance >=0.31m and shoreline distance >0.75m; morphologically opened and connected-component area bounded between 12 and 288 raster cells. Water windows cut out of P3D geometry with signed-distance smooth polygon clipping; no alpha texture mask or water painted over.
- Correct tile UV repeat physical size **0.16m**, matching QA13. No need to bake 1k texture to 2k.

## Measured geometry
- New generated mesh: 22 chunks, 29,584 faces, 338.39 m².
- Plus restored one minor original v17/QA13 fringe P3D `shore_04_06` (tiny), final 23 models.
- 30 geometry water windows, aggregate mask area 28.97 m² (pre-triangulation raster measure).
- Coverage sampled by shore distance: 0–2m 92.27%, 2–6m 72.18%, 6–12m 32.75%, 12–16m 4.03%. Compare v17 baseline 100%, 76.1%, 36.04%, 3.67%.
- Pinned native grid SHA256 `381f13f9bb6c419ea34f2a48ba1ec80fce5a0af97bb18244a582311f767a091b`.
- Note: the report's 338.39 m² excludes tiny restored `shore_04_06`. Do not claim exact final area without adding its polygon area.

## Reproducible local artifacts
- Root: `D:\Zone80\Duckweed_V17_FractalGeometry_LocalQA14`.
- Geometry generator `build_geometry.py`, post-bounded to v17 region, source-level derived from v17's accepted `build.py`.
- Orchestrator `D:\Zone80\MAKE_V17_FRACTAL_QA14.py` (first draft generated broad extraneous components and is not clean rerunnable; final generator fixes kept in `build_geometry.py`). Finalizer `D:\Zone80\FINISH_V17_FRACTAL_QA14.py`.
- `GEOMETRY_REPORT.json`; `mesh\report.json`, `mesh\layout.json`.
- Addon source `source\z80_dw_fractal14`; 23 P3Ds and same QA13 PAA in independent namespace.
- Built via native Arma 3 Tools AddonBuilder `BUILD_QA14.ps1`, reported `Build Successful`.
- `@Zone80V17QA14\addons\z80_dw_fractal14.pbo`, 6,825,273 bytes, SHA256 **`5C09D35CDA6C04C5A35F8CE125C5AAA6F15A690E6709BE58963140C63DDA6633`**.
- Pinned accepted QA13 PBO `B9B2B23722E1514A8C01E6DB01E6F7A622D5E3842EBD6D115FD51846EF375B08`; pinned v17 `822B7638D3FD2A2DC85FB993A88AF4B787576380A5C55801CA96BEBD63FF0070`. Both copied without modification into isolated QA14 mod. Local working Git branch has unrelated changes, not touched.

## Native runtime
- Launcher `START_QA14.ps1` / `START_QA14.cmd` refuses to start while **any** other Arma game is running. An unrelated Librarian QA session was initially running, so was not killed or interrupted; by guarded launch time it had closed itself.
- QA14 game launched PID **16600**. RPT `profiles_qa14\arma3_x64_2026-12-06_19-04-51.rpt`:
`19:05:26 "Z80_QA14_READY world=zone80 counts=[23,23,23] modelHeights=0.035 stock=QA13_BASE_SAME_TILE control=QA14_FRACTAL_GEOMETRY alpha=STOCK_V17 waterSample=true"`.
- 3 selectable modes using action menu: **0 QA13_BASE_SAME_TILE** (same texture, old geometries); **1 QA14_FRACTAL_GEOMETRY** (default); **2 STOCK_V17** (original texture and geom). NEXT/PREVIOUS TEXTURE actions toggle; HEIGHT +/- and WAVES on/off available; SCREENSHOT and FREE CAMERA.
- Initial load no `Cannot open object`, `Cannot load texture/material`, `Error in expression`, or missing addons found. **Visual appearance is not yet verified by owner**. Game left OPEN for owner's inspection; do not close automatically.

## Next visual checks
Check from player eye level, side view and elevated camera: naturally ragged perimeter; 30 visible water holes; no hard 8m seams; exact same leaf scale; reasonable mid-distance shimmer and no geometry leak onto dry ground. Benchmark QA13 mode A with QA14 mode B from identical pose to avoid color/height confusion.
