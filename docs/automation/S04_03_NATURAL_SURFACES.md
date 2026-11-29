# S04_03 — natural surface and vegetation eligibility candidate

**HISTORICAL EVIDENCE — не текущее задание.** Custom mask REVIEW_ONLY, старый запуск блокируется. Действующие решения: [PROJECT_DECISIONS.md](../PROJECT_DECISIONS.md); задача: [AGENT_START.md](../../AGENT_START.md) и current_package в [PROJECT_STATE.yaml](../PROJECT_STATE.yaml). Не повторять старые команды; измерения сохраняются.
**HISTORICAL REVIEW_ONLY:** [owner-directed audit](ZONE80_WORKER_SCRIPT_AUDIT.md) supersedes this custom mask as production prerequisite. Do not extend or run surface_run.py; native GRM/config owns surface generation. Measured evidence below remains unchanged.
29.11.2026 | Stage001 PARTIAL | Plan block 2. Existing first-sector natural-only candidate and exact editor-only v03 assets consumed; no new geography/download, no object placement, other sectors, P: writes, WRP/PBO or promotion.

## Implementation and policy
Existing CC05M native PolygonDrawHelper, with antialias disabled and the north-first 10m cell-edge mapping equivalent to TerrainToIdMapPixel for this local grid; original full stock IdMapRender is not run. Reuses exact strict CC05O native asset resolver, not a new material library. Actual 197 input polygons preserved, including holes; each class rendered independently to a binary image before composition. No new map-coordinate acquisition, source IDs/geometry and raster results stay local.
The limited candidate policy is explicit and deterministic. Low to high priority: farmland (FarmLand), grass (Grass), heath (provisional Grass), scrub (provisional Grass), forest (ForestGround), sand (Sand), wetland (held, transparent). Forest precedence over grass/farmland reflects reviewed native source priorities; the entire proposed candidate order is not stock native precedence or owner-approved release semantics. Unknown outside candidates remains transparent and distinct from known wetland hold. No default fill, no ice substitution, no artificial classification. Grass for heath/scrub is a reversible gameplay decision, not a measured soil property. Native class-mask bitset retains overlaps, semantic mask retains category even with shared material colors, material PNG/RGBA uses exact native palette. Vegetation eligibility code 1 forest, 2 scrub, 3 grass/heath, 0 no candidate; not density, species, position, clearance, or actual placement acceptance. No edge crown, halo or seam acceptance. 
## Actual result
NativeSurface build exit0, zero warnings/errors, 5.17s. Actual native child PID31948 exit0, 1.567s. 1024², 10m pixels, north-first. All 1048576 pixels checked by independent Python material/semantic/priority and vegetation LUT, binary source bits, exact counts, PNG CRC/filter decode and raw RGBA parity. Independent ray-parity geometry controls: 4096 samples, 189 excluded within 8m of a ring boundary, 3907 compared exactly, 855 nonzero, zero mismatches. This is interior sampling, not exhaustive independent raster geometry equivalence.
| Class | Input polygons | Raw class pixels | Final pixels |
|---|---:|---:|---:|
| Farmland |2|141|21|
| Grass |1|140|137|
| Heath |1|622|0|
| Scrub |10|12226|12220|
| Forest |110|179126|178287|
| Sand |1|14|14|
| Wetland |72|53518|53518|
Overlap 1590 pixels, material assigned 190679 (~18.18%, 19.0679 km²), wetland held 53518 (~5.10%), unclassified 804379 (~76.71%); vegetation candidate 190644 pixels. The single heath polygon remains in raw bits but is occluded in final candidate. Most of the tile has no accepted material mapping; not a full mask or final terrain layer. Do not infer missing classes absent. Full material/runtime approval, two missing ice textures, source completeness, civil geometry, vegetation placement and TB render still open.
Local output in surface-stage/attempt-e429bdb664ac4817820d445b42580bda/output:
- category-bits.u8 8de0e31e002d9b3ab2b9255245badcdb64373f4bd590a2d7e8d631752efe4a80
- semantic.u8 85f2f860ec5b96393a124bb1747eeda5e30573edcdd456a62932d2f85061138a
- material.rgba c56d940b4d02fd7adbd12a36f3eae4ea515af007626cd5a2a272c3dceb877a93
- material-candidate.png e4e1877de144209f6bb0b071752517ef37da523cdcfd5a8dde745df78211a4cd
- vegetation-eligibility.u8 0ee7cf9f5bf587f13784c7ae8a2614867170e333a828e99f3555a7bfa111868e
- native-result.json 3cc3812c0f1065362160aafbe537db0551b33c9241815d26d2201e92577030c6
Native source SHA 797397d0e339a6b0d56c62245e0e6c4e40ebb6595a19755ca969acd534472d47, native DLL c8b59fb0d007640462340dcfb1c08325dbb79492cc9a169791b27b75b4a4d541, runtime pins a81f463a4cedeb182e8c17493df14c2afdf1a9fb4727bde76d49a38b7f730d33, qc.json 13c3938f4fe87d1b36b5ae3529859513bf54a60cbebeb59956f6e38a525ae252. No raw geography/raster/asset binaries published. 
## Worker integration
Current entry surface_run.py beside unchanged modern_run.py in existing WorkerV03R1. Calls previous source/raster/asset checks, uses existing worker lock, exact input/runtime/code identity, fresh attempt, bounded native child and independent QC before current pointer. Uncertain attempt blocks replay; no tested crash recovery for this new stage. First run exit0 20.49s, repeat exit0 12.288s with all prior native jobs and surface render SKIP, QC rerun, nine hashes and one attempt unchanged. Code SHA c4381e5c4e7385035245ff94990e7a26c1daadad26b67b6e44323842885c7bca. surface-current.json b5b0fddac791186510548ab0fd0de568515495c4277768582f53c9c618d5f218, surface-stage/current.json c27fcd8611120dc5116444e0d248d95b819cc9abfdc8c6151588e30a4f66c1d6. Identity 1c488e02ddec9b955cb6ff242bcf550bd5e691979085fcd6e377dfff3ccf2f17. First and repeat log SHA f0edc37a4f412bd07f06083e1582947eb43cd04e8b1d425d723d4732c4794ee0 and d0b3201da609fdc68cbb7011e5a3696902e3a754c835ca5cf160d181d662ac3c. 
Next: coverage of remaining natural surfaces using lawful appropriate land-cover evidence, review wetland material and provisional rules, asset/runtime dependency closure, then full mask and fictional civil layer integration. No claim of complete terrain, no real sensitive infrastructure reconstruction, no placement without owner authorization. Stage 1 acquisition automation and stage 2 remain PARTIAL.