# D12 — QA17: S04_03 engine-verified duckweed placement preflight (2026-12-06)

## Status
**Native engine site and patch validation PASS as a preflight candidate layer.** World-scale placement and WRP native import are NOT done. QA16 PBO / accepted texture unchanged, world WRP unchanged.

## Why this checkpoint matters
Previous proposal to blanket all water polygons with QA16 P3D was unsafe: OSM water/wetland classification is not sufficient. Current map exposes the engine water plane at 0m only at some classified sites. User-approved QA16 model was generated from a specific 72x72m pilot shoreline at 0m and cannot be stamped at arbitrary global water positions without regeneration.

## Inputs
- Root: `D:\Zone80\Duckweed_QA17_SectorS04_03`.
- Sector S04_03 world XY x=40,960..51,200 and y=30,720..40,960, one of the map's 64 x 10,240m sectors.
- Existing `WetlandReview01/review.json` contains 9 wetland candidate polygons + 5 water candidate polygons from OSM, with a specific review limitation: closed ways only, not verified natural water geometry or all relations.
- Existing `GRMWorldWaterSolver02/render/game-height.f32` stores a 4096² raster, 20m terrain step.
- Accepted QA16 PBO unchanged SHA256 `95C3AE5160F4CEF646215F5EF3D8DD4B81164291228E3E9DD95086F13A33C369`.
- Critically, a **constant 102m subtraction of map raster height is NOT correct for every site**; an automated check found mismatches and refused to make placements from this incorrect assumption. Native engine terrain and water checks are authoritative.

## Stage A: native game site audit
`QA17_WaterAudit.zone80`, RPT `profiles_qa17\arma3_x64_2026-12-06_20-31-33.rpt`, native Arma 3 PID 4224 (closed after the audit to start the next audit).
16 sites total: 14 OSM features + 2 controls. One known pilot wet control `[36220,4500]` passes surfaceIsWater and dry control `[36180,4500]` fails.
**Six of 14 OSM feature center sites** passed `surfaceIsWater`: 5 water polygons, 1 swamp polygon; 8 other wetland centers were non-water. Native coordinates and terrainHeightASL logged for all.

## Stage B: candidate patch native engine audit
`QA17_GridAudit.zone80`, RPT `profiles_grid_qa17\arma3_x64_2026-12-06_20-34-13.rpt`. Grid-audit game PID **14388**, left running at end of test unless user exits.
- Deterministic 8m patch origins sampled strictly inside each of six center-confirmed OSM water/wetland candidate polygons.
- Generated 1,721 proposed origins with conservative 4m patch-corner inside-polygon test, sparse coherent deterministic masks; six groups capped at 320 proposals each; OSM wetlands with dry center skipped.
- SQF tested **five independent positions per 8m patch**: center and four corners (±4m,±4m). Every position had to return `surfaceIsWater true` **and** `getTerrainHeightASL < -0.05`.
- Native result: **1,127 PASS, 594 FAIL**; `Z80_QA17_PATCH_DONE candidates=1721 pass=1127 fail=594`.
- Approved breakdown:
  - WATER_W01: 215
  - WATER_W02: 291
  - WATER_W03: 111
  - WATER_W04: 259
  - WATER_W05: 220
  - WETLAND_W08: 31
- 1,127 × 8 × 8 = **72,128 m² upper-bound candidate footprint**, not true duckweed coverage; actual QA16 fractal coverage ratio and shoreline geometry will reduce it.

## Durable outputs
- `candidate_sites.csv`, `candidate_sites.json`: OSM source candidate feature diagnostics.
- `qa17_unverified_candidates.json`: 1,721 deterministic proposed patch positions.
- **`qa17_engine_verified_placements.csv`**, **`qa17_engine_verified_placements.json`**: 1,127 native engine-validated candidate patch origins, with group, XY, 8m extent, 0.035m assumed sea-water-relative P3D placement, measured minimum ground elevation and explicit `needs_fine_boundary_mesh=true`.
- **`qa17_sector_S04_03_preview.png`**: 1024² sector overview schematic, approved positions in green and preliminary/rejected sites in ochre; it is a grid diagram, **not an aerial image**.
- **`qa17_report.json`**: checked evidence, counts, restrictions and next work.
- Scripts: `D:\Zone80\PREP_DUCKWEED_QA17.py`, `MAKE_DUCKWEED_QA17_GRID.py`, `FINALIZE_DUCKWEED_QA17.py`. A separate earlier `MAKE_DUCKWEED_QA17_CANDIDATES.py` deliberately FAILED its 102m global elevation offset assertion; do not reuse it for placements.

## Gates before WRP integration
1. For approved patch origins, reconstruct native underwater terrain locally with 0.125–0.25m sampling, proper shoreline clipping, and actual water plane; don't stamp pilot QA16 P3Ds at arbitrary locations.
2. Build small isolated proof PBO and candidate WRP / native import only after generating correct local geometry and checking 8m seam continuity and full water-only containment.
3. Preview shorelines and density in Arma, measure FPS / initial load, consider simplified far-distance visual LOD.
4. Implement deterministic feature IDs, stable seeds, per-sector change invalidation and object budgets before extending to all 64 sectors.
5. OSM features do not cover all hydrology; process game water regions beyond mapped polygons later, with flow/navigation exclusions.

**Never interpret site/patch water checks as completed placement or acceptance.** None of the 1,127 candidate P3Ds are currently present in a production WRP or new gameplay PBO.
