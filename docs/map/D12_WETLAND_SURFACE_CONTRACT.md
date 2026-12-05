# D12 — Wetland surface and vegetation contract (review)

Owner request 02.12.2026: complete water geography with bottom, mud, shoreline and wetland vegetation; retain accepted Q3 2021 imagery. This contract does not approve real placement or a new PBO.

## Existing inputs and gaps

- v04: 11 materials / 16 usages. RiverGround and LakeGround share a3/map_data/gdt_mud_{co,nopx}.paa, Surface null. No wetland or inland-bank usage. Five Ponds slots null. WatercourseAdditional contains five rock models, not marsh vegetation.
- Native IdMapRenderBase draws WatercoursesData.Polygons and ElevationWithLakesData.Lakes; no explicit wetland surface or freshwater shoreline band. Coastline usage is ocean coastline.
- Stock GdtMud binds gdt_mud_* to MudClutter. GdtMarsh binds gdt_marsh_* to Empty. Both texture pairs present. Do not redefine global stock surfaces; test effective bindings and world-local clutter.
- Read-only local presence confirmed: a3/plants_f/plant/p_reeds_f.p3d, a3/vegetation_f_enoch/bush/b_phragmites_australis.p3d, a3/vegetation_f_enoch/tree/t_salix2s.p3d. Candidate only; native model cache, dependency and entitlement closure pending.

## Review semantics

| Layer | Ground candidate | Vegetation |
|---|---|---|
| Submerged freshwater bed | gdt_mud | No automatic dry-land clutter |
| Shallow wetland / exposed wet mud | gdt_marsh, gdt_mud | Wetland clutter, reed clusters |
| Inland bank | gdt_marsh / dirt; beach only where sand source supports it | Reeds, grasses, shrubs, sparse willow on dry bank |
| Dry surrounding ground | Existing regional materials | Existing vegetation rules |

Derive classes from admitted civilian polygons and final game depth. Keep the true water boundary; no silent expansion for 20m terrain grid. Distinguish 10m surface mask from 20m height grid. Keep small/narrow unresolved features in audit. Placement requires depth/model-anchor rules. Synthetic fixtures: shore, shallow wetland, deep lake, narrow channel, overlaps with land cover and exclusions; compare layer priorities, unaffected cells, material IDs, model dependencies and runtime. Preserve Q3 imagery, A3-first, no stock binary redistribution. Depths, densities and widths not accepted yet.

## Native chain diagnostic

Patch08 pinned core. Stage1 completed: 188 lake, 161 wetland, 352 river polygons, 507 paths, 317 contours, one repaired self-touch. Independent readback: 35,487 changed nodes (35,212 lowered / 275 raised), delta -11.163864 to +2.471352m, 1,732 adjacent edges with slope change >10pp, max 36.562805pp. Stage1 SHA256 c6dfd22bfd8cc6c9d1c7b03a36014fca7791780ddd73c42723b443a16a77e113. Stage2 constraint setup 2.287s including snapshot. Native SolveAndApplyOnGrid exceeded 180s bounded diagnostic; own child stopped at 181.24s, peak private 1,133,248,512 bytes. No final grid; wrapper exit 0 is not solver success (child exit unavailable). Native calls split for snapshots; empty road/rail inputs, production BuildContext/Worker and repeat not verified. Stock solver scans unsolved nodes per wave, scans full grid for proximity queries, iterates soft cells in parallel-enqueue order while reading mutable neighboring heights. Instrument Solve/Smooth/Apply separately and test stable ordering before optimization; no cause proven by this run. Original GM grid, approved caps, both last-good PBOs unchanged. No WRP/PBO, P: writes, merge or promotion.

## Owner-selected A: local floating duckweed prototype (04.12.2026)

- Use independent visual-only surface patches; no global water shader/color change, no terrain edits, no stock textures redistributed. Procedural original alpha textures: small 2m (40.5% opaque coverage), medium 4m (62.2%), sparse 8m (25.2%), 1024 squared each. One top-facing quad/two triangles per model, Y-up MLOD, no collision, roadway, fire/view geometry or shadow LOD. Material Basic/Normal with AlphaTest64; avoid antiwater shader. PAA encode/decode and config/RVMAT binary conversion passed, native P3D render and water sorting not tested.
- Pilot only: isolated original visual assets with virtual prefix z/zone80_duckweed. Plan 32 candidate instances, 14 small/16 medium/2 sparse, max64 triangles. Require every intersected 10m source cell wetland+native water and exclude tagged/all-river bits; require all touched native 20m terrain vertices between -1.4 and -0.08m, conservative footprint under either triangulation. Circumscribed-radius nonoverlap, zASL +0.035m and random rotation are review parameters, not owner-approved production density/height. Keep plan local, no real placement or WRP/PBO. Actual alpha sorting, water wave/clipping, buoyancy appearance, no collisions, swim/boat and performance need native QA. Separate add-on/mission prototype, not full-world object placement. Later closed-water coverage is a separate decision.