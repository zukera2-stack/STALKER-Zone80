# Worker v03R1 — current native-first route (S04_03 only)

**Single supported entry:** `modern_run.py` directly in the existing local WorkerV03R1 directory, Python 3.15 -B. This is read-only readiness, NOT native generation. Actual preflight exit0 and legacy surface_run exit2 measured. [Script audit and current route](../../../../../docs/automation/ZONE80_WORKER_SCRIPT_AUDIT.md).

Use existing Worker v02 lock/process helpers, CC03, source cache, native GM jobs, accepted raster receipts, native v03 assets and reviewed local vector inputs. No separate scheduler, new classification or custom mask. The source PBF remains quarantined. Do not run full gentb blindly; it loads OSM itself and has project-drive and placement side effects. Attach the smallest local-source bridge to existing GRM builders/renderer, resolve known asset dependencies first. All other sectors and real placement/build outside current authorization.

Historical scripts are preserved as evidence, not alternative current entrypoints:
- production_resume.py / source_cache_run.py / stage1_geodata.py: reusable bounded native/cache/verification machinery.
- stage1_run.py historical inbox main superseded; known-original recovery code retained (cache miss untested).
- stage2_run.py reusable native asset verification helpers, old main superseded.
- surface_run.py and surface-native: REVIEW_ONLY, old entry deliberately blocked.
- osm-current/native and osm-native: readback/candidate evidence, no direct raw source handoff.
- tb-stage-candidate: blocked; no blind replay.
- stage2-assets: exact existing editor-only config reconstruction and native parser; do not rebuild without reason.

[Worker initial result](../../../../../docs/automation/S04_03_PRODUCTION_WORKER.md) · [GM preparation](../../../../../docs/automation/S04_03_STAGE1_GEODATA.md) · [Modern OSM](../../../../../docs/automation/S04_03_MODERN_OSM.md) · [Asset gate](../../../../../docs/automation/S04_03_STAGE2_ASSETS.md) · [Historical candidate mask](../../../../../docs/automation/S04_03_NATURAL_SURFACES.md). Historical code and all accepted artifacts retained. Stage001 PARTIAL.