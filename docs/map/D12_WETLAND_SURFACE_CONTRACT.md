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
