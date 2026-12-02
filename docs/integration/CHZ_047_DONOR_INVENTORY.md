# CHZ 0.47 — donor library inventory and intake checkpoint

Date: 2026-12-02. Scope: documentation of completed, isolated local donor work; no integration into Zone80. Related tracker: [#42](https://github.com/zukera2-stack/STALKER-Zone80/issues/42).

**Status: PASS — local extraction/conversion and structural inventory. PARTIAL — visual inspection and asset qualification. NO-GO — redistribution or production intake until provenance, rights and per-asset QA are approved.** This report does not promote any map stage or authorize WRP/PBO generation.

## Source and separation

- Donor archive supplied locally by the owner: `ChernobylZone_v0.47.zip`, 1,496,761,262 bytes; SHA-256 `01d2a45c5753ab62de2371674a41834e24b6102b9ba52a76387357ad197a6534`.
- Original terrain: Chernobyl Zone, credited to ArmanIII. Original public listing: https://steamcommunity.com/sharedfiles/filedetails/?id=692082939 ; author site: https://a3chz.blogspot.com/.
- Reference repository: https://github.com/maximilionus/dayz_chz, branch master, commit `98b33d1289559298c8fef64fe5a904d6e4b6293a`. Cloned locally; 7,208 tracked files and all 18 LFS entries present at check time; Git status clean. This is a DayZ port, not the authoritative original Arma source release.
- The archive contains four PBOs: ChernobylZone, ChernobylZoneData, ChernobylZoneObjects, ChernobylZoneTextures. The original archive and PBOs were read without modification; generated copies reside in an isolated donor workspace outside the project repository.
- Licensing status: UNKNOWN at asset level. Author attribution and potential source-release terms are leads, not clearance for every model, texture or sound. Third-party contributions require separate review. No donor assets or raw previews are approved for publication, and none are included in this documentation change.

## Completed operations and evidence

1. Extracted the archive into an isolated donor workspace; launched the original CHZ world in Arma 3 with a separate inspection mission, then requested Splendid Camera. RPT recorded `ZONE80_CHZ_QA_READY world=ChernobylZone` and `ZONE80_CHZ_CAMERA_REQUESTED`; this establishes the original world load and script invocation, not visual acceptance. RPT also contained convex-component warnings for kindergarten models.
2. Indexed the original PBOs and extracted 1,115 ODOL v73 models from ChernobylZoneObjects.pbo into a separate copy. The GitHub DayZ reference contains 1,008 ODOL v53 models and 40 MLOD models; the installed P3DDebinarizer 1.5.0 failed on a DayZ test model. Original Arma ODOL v73 was therefore used for conversion.
3. Converted the original models with P3DDebinarizer 1.5.0, invoking its .NET conversion function to avoid a remote-console initialization failure. No converter executable or input assets were modified. Parallel workers wrote to an isolated output directory, preserved relative paths, and did not overwrite valid completed outputs.
4. Final conversion: 1,115/1,115 successful, 0 failures, 2,007,738,337 bytes output. Independent manifest/header verification: 1,115 expected, 1,115 found, 0 missing, 0 extra, 0 invalid headers, 1–14 LODs per model.
5. Parsed every converted MLOD with a local structural reader: all 1,115 completed with no parse errors. Recorded LOD resolutions, face/point counts, triangle estimates, first visual LOD bounds, selection counts, geometry/roadway/fire/view LOD presence, and material/texture references. Face point indices checked against point counts. These checks are structural, not a substitute for Object Builder/Buldozer/runtime QA.
6. Extracted all 1,075 original editor-preview JPEGs from the donor PBO and matched them by exact normalized model stem; all JPEG signatures and links checked. Forty road models lack original previews. Built a local HTML gallery with search, category/priority/flag filters and triangle-count sorting. Verified 1,115 card entries, 1,115 model links, 1,075 preview links and JavaScript syntax (`node --check`). Browser rendering and human inspection not yet accepted.

## Inventory and priority

| Category | Models | Original previews | Geometry LOD | Priority A |
|---|---:|---:|---:|---:|
| Pripyat buildings | 202 | 202 | 180 | 180 |
| Small urban props | 57 | 57 | 56 | 57 |
| Zone buildings and props | 269 | 269 | 248 | 166 |
| Industrial structures | 244 | 244 | 33 | 0 |
| Utility structures | 147 | 147 | 123 | 0 |
| Vegetation | 67 | 67 | 67 | 0 |
| Road modules | 40 | 0 | 0 | 0 |
| Vehicles/wrecks | 89 | 89 | 89 | 0 |
| **Total** | **1,115** | **1,075** | **796** | **403** |

Priority A: 403 candidates, primarily unique public architecture, urban details and reusable environment modules. Priority B: 690 for comparison or specialist inspection. Priority C: 22 typical residential models to compare against the project's own building standards, not automatically replace them. Classification is a name/category heuristic, not human acceptance or rights approval.

| Structural flag | Count, all | Count, A |
|---|---:|---:|
| Fewer than two visual LODs | 573 | 155 |
| No Geometry LOD | 319 | 24 |
| No Roadway LOD | 659 | 181 |
| Nearest visual LOD at least 20,000 estimated triangles | 19 | 17 |
| Far visual LOD at least half the nearest triangle count (nearest >=2,000, multiple visual LODs) | 16 | 9 |
| CHZ material reference not found in indexed PBO contents | 1 | 0 |

Flags overlap. Missing Geometry/Roadway can be intentional (e.g. road elements or decor). Triangle thresholds are screening heuristics. The missing reference is `chz\\chernobylzoneobjects\\surfaces\\chz_surf_roadconcrete.rvmat` in `zona/skladoleju/chz_skladoleju_07.p3d`. The PBO path index is not a full dependency/config/texture-load test. Highest measured nearest visual LOD: `chz_skladoleju_06_01`, 28,062 estimated triangles. No collision convexity, UV quality, model.cfg correctness, door animation, room passports, pathfinding or performance acceptance implied.

## Local evidence register (not uploaded)

Owner workstation donor root alias: **CHZ_047**. Resolve via the authorized local workspace/owner, not by guessing a filesystem location. Relative files and hashes identify the measured outputs. No automatic transfer or synchronization is implied.

| Relative artifact | SHA-256 |
|---|---|
| inventory/inventory.csv | `2c024acf21dc37d9332a4aaf715e02f1f97ce8b0d5acd2f8a5a72014769aedff` |
| inventory/inventory.json | `a898f53cd77c269e44b808b13759d5b6c412354bef9a8fed4df8aca120ee8d16` |
| inventory/catalog.html | `aaf695ebe8fceb6970d6c398adf7081d202d31a772c34ae7067eb2225b29ce23` |
| inventory/priority_A.csv | `2b63ee103f3c76afe40cbc7a64aa6adfdab34f6a4e31519ce1a8370a819dfbd8` |
| inventory/summary.json | `f6b2033d65c50203f5bba2af2e8fb8d6b1f6ba112e378a1db44b15a5a458d3c8` |
| debinarized/verification.json | `bda531800a06a8d0b74f8beef8a1450534b06785384abac44341e744757eb093` |

Other local evidence: conversion_report.tsv, worker logs, build_inventory.py, build_catalog.py, original QA RPTs, inventory/previews/, debinarized/ChernobylZoneObjects/, source_dayz_chz/. Exact absolute paths and raw donor artifacts remain local.

## Proposed next bounded work (requires owner authorization)

Start with the 57 small urban props. Compare against the existing Zone80 prop library and establish per-model provenance before reuse. Mark each as duplicate / reference only / eligible candidate / reject / needs repair. For eligible assets, validate geometry, materials, UV and visual LODs, correct collisions where applicable, test in Object Builder and Buldozer, and record a reproducible acceptance report. Keep furniture and typical building/room-passport work under their existing separate contracts. Do not copy donor models into production or change the project's current map pipeline at this checkpoint.

See [asset provenance and legal gates](../ASSET_PROVENANCE.md) and [library policy](../LIBRARY_INDEX.md).

## Follow-up review — 2026-12-02

[Small urban props review](CHZ_047_SMALL_PROPS_REVIEW.md): 57/57 original previews screened; 32 candidates, 12 compare-own, 6 building queue, 5 composite review, 2 reference only. Per-asset rights and runtime QA remain pending; no production intake.
