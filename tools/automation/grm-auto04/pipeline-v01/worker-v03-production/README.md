# Worker v03 production profile — S04_03 only

This is the bounded production extension of the existing Windows Worker v02, not a new scheduler. See [actual result and local launch](../../../../../docs/automation/S04_03_PRODUCTION_WORKER.md).

Install beside the six exact pinned helpers from the deployed v02 root: cc01_base.py, sector_manager.py, pipeline_gate.py, job_owner.py, job_probe.py, preflight.py. The script validates the helpers, host executables, approved GM inputs, native staging files, both previously built native GRM runtimes and snapshots. No new download, package installation, arbitrary command or generated executable. The measured local folder is WorkerV03R1 under the existing S04_03 production directory. Do not initialize a different sector with this fixed profile; do not overwrite any existing attempt or checkpoint. Reuse existing runner.lock. One foreground invocation; no scheduler registration.

Normal execution runs native height/contour and satellite children under the existing Windows Job Object ownership implementation, records receipts, creates a 14-file GIS/GRM handoff, links existing saved TB staging by hash and publishes status.json. Repeat invocation revalidates and skips accepted stages. Stop request is a marker in this profile root. A failed stage or uncertain journal can stop the finite invocation; no promise of automatic retry for arbitrary failures. Revalidate exact input identity before resume. Never clear a failed journal blindly.

Current status is PARTIAL. The real map still needs 2021 OSM access, native surface/road/object generation, TB mapframe/visual acceptance and separately authorized assembly/build. All 63 other sectors are outside current authorization. No automatic GM source acquisition or native TB editing in this profile; existing verified results are reused.
## Current operational extension
Run source_cache_run.py beside unchanged production_resume.py in existing WorkerV03R1. See [actual source cache/queue result](../../../../../docs/automation/S04_03_WORKER_SOURCE_QUEUE.md). Four original sources verified, 64 queue entries planned, only S04_03 authorized. The tb-stage-candidate folder is explicitly incomplete, not the current entrypoint.

## Current Stage 1 entry
Run stage1_geodata.py beside source_cache_run.py and production_resume.py. [Actual Stage 1 result](../../../../../docs/automation/S04_03_STAGE1_GEODATA.md). Three real native GM jobs from cached sources accepted, repeat SKIP. Overall PARTIAL_OSM_BLOCKED; no arbitrary commands, new missing-source acquisition or other sectors. Do not retry denied OSM queries.

## Current Stage 1 unified entry
Use stage1_run.py in existing WorkerV03R1; [actual report](../../../../../docs/automation/S04_03_STAGE1_INTAKE.md). Known-source restoration logic and OSM XML intake wired; native reader existing fixture PASS, empty real inbox BLOCKED_ARCHIVE_MISSING. New acquisition on cache miss not yet executed. Do not recreate raster jobs or substitute current/fixture vectors.

## Stage 2 entry
Use stage2_run.py in existing WorkerV03R1. See [native asset gate](../../../../../docs/automation/S04_03_STAGE2_ASSETS.md). It calls stage1_run and checks the accepted native catalog and exact resource/transfer candidates. No actual geometry generator calls or production asset approval. Existing editor-only config still has two missing ice textures and runtime dependency gates.

## Current approved modern OSM entry
Run modern_run.py beside existing Worker modules. [Actual modern-source result](../../../../../docs/automation/S04_03_MODERN_OSM.md). This uses the acquired pinned modern PBF and natural-only native candidate; old historical inbox no longer a requirement. Verify existing raster and asset receipts; no new fetch on repeat. NativeCover source/metadata only; raw data and geometry local. Full generator/priority/render/placement and generic acquisition remain pending.

## Current natural surface entry
Run surface_run.py in the existing WorkerV03R1. [Actual report](../../../../../docs/automation/S04_03_NATURAL_SURFACES.md). Native polygon draw plus explicit candidate class priority and independent QC; no full stock renderer, no guessed default coverage, no placement. Build NativeSurface.csproj with pinned local GRM binaries and offline NuGet.Config. Source data, local raster results and binaries not published.
