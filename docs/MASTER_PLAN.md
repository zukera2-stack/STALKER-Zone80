# Master plan — Stage-gated STALKER Zone80

**Действующие правила 29.11.2026:** [PROJECT_DECISIONS.md](PROJECT_DECISIONS.md) + [AGENT_START.md](../AGENT_START.md) + current_package. Design baseline, not a task. Target A3-first v04, no third-party mods; geography approved 29.11, only S04_03 authorized. Исторические checkpoints ниже — справка, не задания.
Source baseline: the owner's deep-research-report.md, 2026-11-22, SHA-256 e28339b70032173e8b50c14592ecc0209c6bba696fa44e47a80f600fc6d3abdf. This document is a **project design**, not a verified implementation result.

## Mission
Build a geographically defensible Chernobyl exclusion-zone map for Arma 3 with realistic footprints, roads and terrain, selected proxies from approved stock A3/Enoch and own Zone80/ZPB assets and a separate STALKER creative layer. Track source dates, uncertainty, manual overrides and licenses.

## Architectural commitments
- Target 81,920 m, 4096² cells at 20 m; texture layer candidate 80 m. Validate engine practicality by staged tests.
- Split preprocessing into 64 logical sectors of 10,240 m with buffer; final deliverable is **one WRP**. Streaming assembly is a research hypothesis, not achieved.
- Preserve WGS84 source coordinates; use approved EPSG:32635 production CRS; preserve world residual/seam acceptance separately. Avoid silently mixing UTM zones 35N and 36N.
- Treat footprints as measured locations, matched P3D as visual proxies and procedural assets as fiction unless documented otherwise.
- Work within a suggested 18–20 GiB process budget, warn at 20 GiB, abort/checkpoint at 24 GiB; these are test policies, not Windows limits.
- Every object has immutable source_id, source_date, source/license, confidence, historical state and reviewer status.
- Input remains immutable, cache is disposable, overrides are versioned.

## Map-first execution decision (owner 2026-11-24)

The Terrain Builder runtime/automation foundation is sufficient **to begin working on a real map**, despite Stage 001 remaining PARTIAL and the hour-long SOAK not finishing (50/120; cause UNKNOWN). Cancel further SOAK-only iterations. Start [MAP-001](https://github.com/zukera2-stack/STALKER-Zone80/issues/35): acquire a small legally usable real DEM and roads, plus a separate read-only catalog of building footprint geodata for a **1–2 km Pripyat pilot**, preserve WGS84 source and provenance, build a terrain-and-roads preview without buildings, analyze the footprint catalog for future 3D model families, and attempt one **isolated** Terrain Builder sandbox import only if the current owner's project is not endangered. Do not swap a synthetic fixture for purported real Pripyat.

Use the owner's existing **Global Mapper 26.2 Pro (64-bit)** as the first-choice GIS processor; verify local capabilities and export results rather than assuming Global Mapper 27. The DEM/OSM source dataset and its license must still be identified separately. Do **not** place buildings or structures on the pilot map at this stage. For Google 360 retain verified reference URLs only; don't copy frames to Git or derive geometry from them.

This is a **bounded hands-on pilot within Stage 001**, not an automatic Stage 002 acceptance. Geographic boundaries, epoch, production CRS and final 81.92 km footprint remain candidate decisions. Progress is measured primarily by actual terrain/preview and verified data, not UI stress hours; only run short tests needed to resolve a concrete import obstacle. The eventual product remains a **single world**, not independent sector WRPs.

## Текущий исполняемый план — MAP-003 / GM26-only высоты

Последнее решение владельца от 24.11.2026 уточняет предыдущий map-first подход: **высоты получает и экспортирует сама установленная локальная Global Mapper 26.2 Pro**. ChatGPT выдаёт правильные координаты/тайлы, не создаёт новые ASC/GeoTIFF в Python/GDAL/GitHub Actions. **Текущая Issue #42**, [точные углы и тайл N51E030](map/MAP_003_GM26_TILES.md), [статус и доказательства](PROJECT_CONTROL.md). Старый GitHub GRID-FIRST PR #43 — **SUPERSEDED**, не новый source.

**Приёмка ближайшего результата:** GM26 online/источник → собственный ASC 64×64×30м EPSG:32636, 0 NoData, пять реальных точек, hash/лог. Только после него при гарантированной изоляции — один terrain-only TB sandbox import. **Дороги/контуры зданий пока не размещать как игровые объекты**. Производственная 81.92км карта/эпоха и Stage 002 отдельными решениями, а не следствием пилота.

## Stage sequence
| Stage | Deliverable | Promotion gate |
|---|---|---|
| 001 Foundation | Hardware/GRM/project/asset inventory and GIS projection experiment | Clear facts, reproducible scripts, licenses and measured bottleneck |
| 002 Pripyat micro-pilot (**BLOCKED / FUTURE**) | Proposed urban reconstruction with model proxies and objects **only after new owner authorization**; current MAP-003 is terrain-only | Prior Stage 001 acceptance, historic authenticity/asset rights and new owner's GO |
| 003 10.24 km | 512² × 20 m pilot terrain with roads, buildings, surfaces, objects | WRP/Binarize/PBO and **in-game** loading |
| 004 Two adjacent sectors | Stable ownership, overlap checks, buffer and deterministic reruns | No missing seams or duplicate objects |
| 005 Density stress | Q0-Q3 object load and measured runtime | Measured practical FPS/RAM/loading targets approved by owner |
| 006 Full-world dry run | Manifest for all 64 sectors | No full RAM-sized object aggregation |
| 007 Final world | One 81.92 km WRP, mod dependencies, publishable credits | Verified build, runtime, licensing and owner approval |

Owner authorization of 2026-11-24 additionally permits the bounded real-geodata **MAP-001** pilot while Stage 001 remains PARTIAL. Formal Stage 002 promotion, 10.24 km production sector and full world still require separate acceptance.

## Known unknowns
1. True local Windows/CPU/RAM/pagefile/drive configuration, tool versions and paths.
2. Whether Zona.grma3m and selected addon folders are present.
3. Exact and license-compliant sources for historical footprints and suitable models.
4. Correct projected CRS, actual land extent and transformation residuals.
5. Root cause of the past GRM memory exhaustion.
6. Whether final one-WRP assembly can be implemented within measured budgets.

See ARCHITECTURE, GIS_PIPELINE, ASSET_PROVENANCE, PERFORMANCE, GO_NOGO and TASK_CURSOR_001.
