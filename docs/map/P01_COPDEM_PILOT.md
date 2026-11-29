# P01 — owner-approved Copernicus GLO-30 pilot, 29.11.2026
Stage001 PARTIAL, Issue #42 / PR #52. Owner explicitly approved new small Copernicus pilot and one isolated terrain-only TB import after source/QC checks. Not full-world acquisition, source approval for all future inputs, real placement, WRP/PBO or stage promotion.
## Source and rights
AWS Registry of Open Data https://registry.opendata.aws/copernicus-dem/ and provider https://copernicus-dem-30m.s3.amazonaws.com/readme.html identify GLO-30 Public, 2021 release, COG from DGED. Official CDSE https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM specifies DSM (includes above-ground features), WGS84 geographic, EGM2008/EPSG3855 vertical metres, PixelIsPoint, free license and attribution obligations for both original and modified distribution. Use exact modified-data credit from that page for eventual derived terrain, retain upstream credits and terms; no raw data published in this run. DOI https://doi.org/10.5270/ESA-c5d3d65 . Bounded pilot access and documented product provenance reviewed; independent local vertical datum tag absent, source datum based on provider metadata, no vertical conversion performed/claimed; numeric control comparison confirms no large vertical offset at checked locations. Final game release attribution/approval and full map source coverage not established.
Exact object: https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N51_00_E030_00_DEM/Copernicus_DSM_COG_10_N51_00_E030_00_DEM.tif . HEAD 200, 30,150,198 B, ETag 688753f8358943b502936e69cf3a7bee, Last-Modified 2022-05-09T14:29:56Z; access date 2026-11-29. GM downloaded same size, actual COG 2400×3600, float32/DEFLATE/predictor3, PixelIsPoint, EPSG4326, first sample 30E/52N, dx1.5 arcsec, dy1 arcsec. Single original tile only, pilot crop 1920m. Not exact 30m square original ground sample. No new or current imagery.
## Actual Global Mapper operation
Existing registered GM26.2 b110625 x64, own distinct batch, original GM PID/start unchanged. First attempt exit1 (2.752s): careless placeholder substitution changed SOURCE_URL parameter name. No file downloaded. Fixed exact keyword, new directory, one run exit0 wall8.717s, GM log elapsed6.157s; downloaded and imported original source.tif, horizontal UTM36N export to ASC and uncompressed F32 TIFF, no Python elevation generation, no gap fill. Actual measured independent controls match bilinear interpolation; no vertical transform shown. Reproducible script pattern (placeholders must be replaced as whole tokens, not inside command names; run only on approved new folder and exact URL):
```gms
GLOBAL_MAPPER_SCRIPT VERSION=1.00 LOG_ERRLOG_MESSAGES=YES
SET_LOG_FILE FILENAME="<NEW_DIR>\gm.log" APPEND_TO_FILE=NO
LOG_MESSAGE P01_COPDEM_BEGIN
IMPORT FILENAME="<NEW_DIR>\source.tif" SOURCE_URL="<APPROVED_URL>" TYPE=GEOTIFF
LOAD_PROJECTION PROJ="EPSG:32636"
EXPORT_ELEVATION FILENAME="<NEW_DIR>\terrain.asc" TYPE=ARCASCIIGRID GLOBAL_BOUNDS="294388.084,5698137.108,296278.084,5700027.108" SPATIAL_RES="30,30" ELEV_UNITS=METERS GEN_PRJ_FILE=YES OVERWRITE_EXISTING=NO
EXPORT_ELEVATION FILENAME="<NEW_DIR>\terrain.tif" TYPE=GEOTIFF GLOBAL_BOUNDS="294388.084,5698137.108,296278.084,5700027.108" SPATIAL_RES="30,30" ELEV_UNITS=METERS SAMPLE_TYPE="F32" COMPRESSION=NONE GEN_PRJ_FILE=YES OVERWRITE_EXISTING=NO
LOG_MESSAGE P01_COPDEM_END
```
Local evidence basename P01_COPDEM_be0c722e9cd84473b9faa6e99cb66e8b; no absolute local path publication beyond owner's private workspace. Actual hashes:
| file | bytes | SHA256 |
|---|---:|---|
| source.tif |30150198|8c36a00f0dee9b5092ace65aefff6888d32f978a8b6f582e949b31c070970380|
| terrain.asc |36381|907f9e5172e988cf8b6397c6c9eaceff205c7234a5aafd1dbdfb911e48460a87|
| terrain.prj |382|81f38559a85a513efce9238b782ac86bd2a05694754ccb6efdd627a016f822d8|
| terrain.tif |17422|8d5a87b94ea6204a30f38bf50230e2e076fcd1f12acf03bb29cb2b4008caa942|
| export.gms |1021|9575a3385a1e8bc5ce22b9e15a46ed760b2e6b72dee99611467418f86705df00|
| gm.log |932|344923544af9218915f9f02dae99d2187ac4a8c7de65257f7751e54e39883c0b|
## Measured QC
Independent read-only Python standard library ASC/TIFF parser: 64², 30m, 4096 finite/0 NoData, outer SW 294373.084/5698122.108, NE 296293.084/5700042.108, EPSG32636, TIFF 32-bit IEEE float, PixelIsPoint and half-cell normalization verified, min105 max136.2559m, full ASC/TIFF max delta 0.000049975585938m. Read-only second checker using installed numpy and zlib decoded original full-res COG float predictor tile; independent PROJ inverse controls and bilinear interpolation, five deltas all <1m, max0.0000833672510083m. No absolute survey accuracy claim; source masks/DSM corrections not evaluated.
| row,col | ASC m | source bilinear m |
|---|---:|---:|
| 0,0 |112.0869|112.086821860|
| 0,63 |113.1706|113.170589580|
| 63,0 |118.9210|118.920990321|
| 63,63 |114.0995|114.099583367|
| 29,37 |114.3692|114.369222666|
Local qc.py/qc.json and qc_source.py/qc-source.json retained. Prior SRTM diagnostic not replaced in history, previous Copernicus clipped source NoData issue resolved for this new exact pilot. No production CRS inference: UTM36N pilot only.
## Isolated TB terrain-only import checkpoint
Prior own synthetic editor PID21416 gracefully closed (exit observed); original GRMAUTO04.tv4p hash unchanged b09c3b525611154076356618cf36912974b0e7cb003b39de91318fe6921d0d8c. Installed stable TB exe SHA256 69470c7fb029c5d63f849fddb197dce715ed219f7ae08bec132472ff333a7ac7. Copied known resource set to new local TB/Editor, verified copy hashes, separate empty TB/Project and profiles, lastLoadedProject cleared in own opt, startupAction0, original installation not edited. Own editor PID22752, creation UTC ticks639315453677703399, title Terrain Builder - unamedProject, HWND329220; launch-stable exit0. Last successful read-only UIA inventory a0346b996a4344b78f9296d25c43bdf5: main visible/enabled/responding, no modal, total objects0, exact Import terrain... button runtime ID42.395026.4.0, InvokePattern available. MCP init conflict prevented action; read-only listing showed no ACTION.txt or new action artifacts before bounded retry, retry also init conflict. Import NOT RUN/not verified, no output project saved. Stop replay, re-establish authorized connector and fresh PID/start/exe/window/modal/empty path/readback before single import; use unchanged pinned ASC. Save only own new terrain project in empty TB/Project; native readback and WGC, compare grid/orientation/height controls, no objects, no P writes. Do not start another editor until own current state known. No new permissions for other windows. Last observed session state only, not guaranteed current. P01 source/GM QC PASS bounded; TB import BLOCKED, Stage001 PARTIAL.
