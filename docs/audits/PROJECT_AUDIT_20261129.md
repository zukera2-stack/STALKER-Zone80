# Zone80 — полный аудит корпуса документации 29.11.2026

## Объём и метод
Точный исходный HEAD 81b74d5d53b7c05dd01c606789cfbbf9238ffc9e, feature branch feat/grm-auto01-native-windows, Draft PR #52, Issue #42. Изолированное получение дерева Git; грязная пользовательская checkout не менялась. Прочитаны все 207 tracked файлов md/yaml/yml/json/txt/rst/adoc/example, 9274 строки. Автоматический поиск старых профилей/эпохи/pilot grids/entrypoints + context markers: 43 кандидата в active/config/ADR, не 43 ошибки. Буквальные относительные Markdown links проверены на наличие целевых paths: 0 missing на исходном HEAD (не anchors, внешние URL и сложный синтаксис). Полные тексты ключевых управляющих документов, конфигов, evidence и связанных skills сопоставлены вручную; остальные файлы классифицированы и просканированы автоматически, не построчная экспертная приёмка всех отчётов. Локальный JSON path/line/SHA/flags сохранён в отдельном audit repo; SHA 5a5ddfa134a1efa0bbb7bf9d52e2e86172047df9c7b3cd11e04c72b61bff2a2f. No raw data/assets. Этот статический инвентарь не новая очередь.

## Конфликты и исправления
| Группа | Обнаружено | Исправление |
|---|---|---|
| Профиль | v04 CAWorld/A3_Map_Data уже создан 26.11; старые инструкции возвращали v03/CentralEurope, 22 unverified refs и поиск base world | D01/D02; v03 historical baseline; existing v04 builder/SHA; no external ice install. Не путать профиль направления с release. |
| Геоконтракт | README, GIS, master plan, roadmap, sector skill и Worker требовали старый UTM36N/64²/30м либо повторный выбор CRS | D09; EPSG:32635/EGM2008 approved, S04_03 only. |
| Приёмка | 629 NoData / GM/G2/TB NOT RUN оставались current | Actual bounded height/satellite/TB import-save/native render PASS в current_package, уточнения matrix/gates. No stage promotion. |
| Источники и алгоритмы | Исторический OSM inbox, несколько entrypoints, custom mask, readiness-only после реального native render | Modern OSM, stock native renderer, old receipts historical not prerequisites. |
| Канал | Desktop Commander skill прежнего запрета противоречил разрешению 29.11; старые планы требовали Drive | AGENTS/AI_WORKSPACE govern; Zukera scoped, Drive optional transfer; P read-only, WGC, own process rules. |
| Задачи | Issue #42 body old PR #46; CC05Q/RESUME/old active checkpoint в skills | current_package + upper Issue; six-block execution, P01–P07 functional breakdown; legacy task docs marked. |
| Лес | Правило зарастания спрятано в старом отчёте | D08: естественность/подлесок/валежник/сухостой, дорога по состоянию. Real placement NOT RUN. |
| Примеры/CI | Old .grma3m example builtin CentralEurope, old grid, null target; reference arrays external paths; disabled foundation profile; old manually dispatchable MAP001 cloud geodata workflow | [config reference index](../../configs/grm/README.md), no example launch/old cloud height workflow. Executable configs/CI intentionally unchanged. |
| ZPB | Shared contract historical pilot CRS; exact counterpart default-branch fetch 404 | Do not fork shared schema or edit one side. Map-side approved grid from terrain_extent; verify same contract on actual ZPB working branch before integration and reconcile both if needed. |
| Checkout/Library | Dirty local checkout behind; Library copies old main/entrypoint | Keep checkout unchanged; exact active branch HEAD or separate clean read-only checkout. Library mirror not verified synchronized. |

## Следующее действие
Recover exact existing A3-first v04 candidate (documented SHA in PROJECT_DECISIONS) with existing builder if not found; close only remaining ice/vanilla stock runtime and approved local data handoff; stock native layers, no third-party mods/new scheduler/duplicate mask. Stage001 PARTIAL, S04_03 only; real placement, other 63, WRP/PBO/promotion separately gated. No runtime code/config/game data modified by documentation audit.

## Статический инвентарь исходного HEAD
Первичная автоматическая классификация, не новый нормативный статус. ACTIVE = governing/reference instructions examined for contradictions; CONFIG_OR_CI = machine/example/reference config; ADR = historical decision record; HISTORY_OR_LEGACY = evidence, template or earlier assignment; REFERENCE = supplementary methods/reports/readmes. Любой старый Current/Next вне current_package не задача. Метрики до данного аудита.

### ACTIVE (40)
- `.cursor/skills/arma3-tools-zone80/SKILL.md` — 76 lines
- `.cursor/skills/arma3-tools-zone80/references/PROVENANCE.md` — 17 lines
- `.cursor/skills/arma3-tools-zone80/references/TERRAIN_BUILDER.md` — 27 lines
- `.cursor/skills/arma3-tools-zone80/references/TERRAIN_BUILDER_COMMANDS.md` — 46 lines
- `.cursor/skills/arma3-tools-zone80/references/TOOLCHAIN.md` — 26 lines
- `.cursor/skills/windows-shell/SKILL.md` — 126 lines
- `.cursor/skills/windows-shell/references/REPORT_TEMPLATE.md` — 20 lines
- `.cursor/skills/zone80-desktop-commander/SKILL.md` — 36 lines
- `.cursor/skills/zone80-grm/SKILL.md` — 58 lines
- `.cursor/skills/zone80-luna-autonomous/SKILL.md` — 60 lines
- `.cursor/skills/zone80-map003-gm-tb/SKILL.md` — 72 lines
- `.cursor/skills/zone80-sector-pipeline/SKILL.md` — 15 lines
- `.cursor/skills/zone80-tb-mouseless/SKILL.md` — 129 lines
- `.cursor/skills/zone80-worker/SKILL.md` — 9 lines
- `AGENTS.md` — 22 lines
- `AGENT_START.md` — 27 lines
- `README.md` — 50 lines
- `docs/AI_WORKSPACE.md` — 24 lines
- `docs/ARCHITECTURE.md` — 20 lines
- `docs/ASSET_PROVENANCE.md` — 11 lines
- `docs/GIS_PIPELINE.md` — 41 lines
- `docs/GIT_WORKFLOW.md` — 13 lines
- `docs/GO_NOGO.md` — 49 lines
- `docs/HANDOFF.md` — 32 lines
- `docs/LIBRARY_INDEX.md` — 74 lines
- `docs/MASTER_PLAN.md` — 52 lines
- `docs/PERFORMANCE.md` — 9 lines
- `docs/PROJECT_CONTROL.md` — 32 lines
- `docs/PROJECT_DECISIONS.md` — 26 lines
- `docs/PROJECT_STATE.yaml` — 833 lines
- `docs/REQUIREMENTS_MATRIX.md` — 84 lines
- `docs/TOOL_KNOWLEDGE.md` — 69 lines
- `docs/automation/CONTROL_CENTER_ROADMAP.md` — 128 lines
- `docs/automation/WORKER_CONTRACT.md` — 19 lines
- `docs/automation/ZONE80_CONVEYOR_PLAN.md` — 26 lines
- `docs/automation/ZONE80_MAP_PRODUCTION_ROADMAP.md` — 34 lines
- `docs/automation/ZONE80_PRODUCTION_PIPELINE.md` — 53 lines
- `docs/integration/MINIMAL_DEPENDENCIES.md` — 9 lines
- `docs/integration/ZONE80_ZPB_CONTRACT.md` — 35 lines
- `tools/automation/grm-auto04/pipeline-v01/worker-v03-production/README.md` — 5 lines

### CONFIG_OR_CI (17)
- `.github/pull_request_template.md` — 20 lines
- `.github/workflows/foundation.yml` — 31 lines
- `.github/workflows/map001-public-geodata.yml` — 44 lines
- `config/asset_mapping.yaml` — 5 lines
- `config/generation_profile.json` — 19 lines
- `config/object_rules.yaml` — 10 lines
- `config/source_registry.yaml` — 50 lines
- `config/terrain_extent.json` — 26 lines
- `configs/automation/map003-queue.json.example` — 30 lines
- `configs/grm/dependencies.json.example` — 23 lines
- `configs/grm/infrastructure.references.json` — 878 lines
- `configs/grm/materials.references.json` — 270 lines
- `configs/grm/pripyat-map003.grma3m.example` — 15 lines
- `configs/grm/roads.references.json` — 171 lines
- `configs/grm/vegetation.references.json` — 957 lines
- `configs/grm/zone80-v04.dependencies.review.json` — 98 lines
- `configs/grm/zone80-v04.review.json` — 198 lines

### ADR (2)
- `docs/DECISIONS/ADR-0001-staged-single-world.md` — 15 lines
- `docs/DECISIONS/ADR-0002-owner-pivot-map-and-gm-only.md` — 36 lines

### HISTORY_OR_LEGACY (54)
- `docs/AGENT_REPORT_TEMPLATE.md` — 66 lines
- `docs/BASELINE_FROM_PRIOR_REPORTS.md` — 26 lines
- `docs/GRM_AUDIT_CHECKLIST.md` — 11 lines
- `docs/MAP_001_TASK.md` — 51 lines
- `docs/RESEARCH_SOURCES.md` — 14 lines
- `docs/TASK_CURSOR_001.md` — 41 lines
- `docs/TASK_CURSOR_001_GM_ENV.md` — 64 lines
- `docs/VERIFICATION_LEDGER.md` — 223 lines
- `docs/audits/PROJECT_AUDIT_20261124.md` — 64 lines
- `docs/automation/CC01_RESULT.md` — 14 lines
- `docs/automation/CC02_RESULT.md` — 25 lines
- `docs/automation/CC03_RESULT.md` — 27 lines
- `docs/automation/CC04_RESULT.md` — 33 lines
- `docs/automation/CC05B_RESULT.md` — 12 lines
- `docs/automation/CC05C_RESULT.md` — 19 lines
- `docs/automation/CC05D_RESULT.md` — 15 lines
- `docs/automation/CC05E_RESULT.md` — 19 lines
- `docs/automation/CC05F_RESULT.md` — 13 lines
- `docs/automation/CC05G_RESULT.md` — 17 lines
- `docs/automation/CC05H_RESULT.md` — 16 lines
- `docs/automation/CC05I_RESULT.md` — 14 lines
- `docs/automation/CC05J_RESULT.md` — 27 lines
- `docs/automation/CC05K_RESULT.md` — 19 lines
- `docs/automation/CC05L_RESULT.md` — 20 lines
- `docs/automation/CC05M_RESULT.md` — 20 lines
- `docs/automation/CC05N_RESULT.md` — 17 lines
- `docs/automation/CC05O_RESULT.md` — 39 lines
- `docs/automation/CC05P_RESULT.md` — 23 lines
- `docs/automation/CC05Q_NATIVE_RESULT.md` — 26 lines
- `docs/automation/CC05Q_PREFLIGHT_RESULT.md` — 11 lines
- `docs/automation/CC05R_RESULT.md` — 30 lines
- `docs/automation/CC05_RESULT.md` — 36 lines
- `docs/automation/LUNA_HANDOFF.md` — 46 lines
- `docs/automation/RESUME_AFTER_CC05Q.md` — 13 lines
- `docs/automation/RESUME_AFTER_CC05R.md` — 10 lines
- `docs/automation/RESUME_CC05Q.md` — 51 lines
- `docs/automation/ZONE80_WORKER_SCRIPT_AUDIT.md` — 29 lines
- `docs/map/BUILDING_INVENTORY_REPORT.md` — 20 lines
- `docs/map/GRM_CONFIG_PREFLIGHT_V03.md` — 10 lines
- `docs/map/GRM_CONFIG_PREFLIGHT_V04.md` — 31 lines
- `docs/map/GRM_INFRASTRUCTURE_PREFLIGHT.md` — 101 lines
- `docs/map/GRM_LOCAL_INVENTORY_RESULT.md` — 16 lines
- `docs/map/GRM_OWNER_CONFIG_PREFLIGHT.md` — 7 lines
- `docs/map/GRM_ROADS_MATERIALS_PREFLIGHT.md` — 9 lines
- `docs/map/GRM_VEGETATION_PREFLIGHT.md` — 29 lines
- `docs/map/MAP_001_PROGRESS.md` — 40 lines
- `docs/map/MAP_001_SOURCE_HANDOFF.md` — 53 lines
- `docs/map/MAP_003_COVERAGE_AUDIT.md` — 12 lines
- `docs/map/MAP_003_CURRENT_CHECKPOINT.md` — 50 lines
- `docs/map/MAP_003_INTEGRATED_RESULT.md` — 31 lines
- `docs/map/MAP_003_ROAD_AUDIT.md` — 11 lines
- `docs/map/MAP_003_SURFACE_AUDIT.md` — 13 lines
- `docs/map/T01_NATIVE_SHAPES_RESULT.md` — 8 lines
- `docs/research/deep-research-report-2026-11-22.md` — 382 lines

### REFERENCE (94)
- `CREDITS.md` — 5 lines
- `assets/catalog/README.md` — 3 lines
- `data/overrides/README.md` — 3 lines
- `docs/automation/CC05C_ENVIRONMENT.md` — 16 lines
- `docs/automation/S04_03_MODERN_OSM.md` — 16 lines
- `docs/automation/S04_03_NATURAL_SURFACES.md` — 30 lines
- `docs/automation/S04_03_PRODUCTION_WORKER.md` — 20 lines
- `docs/automation/S04_03_STAGE1_GEODATA.md` — 10 lines
- `docs/automation/S04_03_STAGE1_INTAKE.md` — 14 lines
- `docs/automation/S04_03_STAGE2_ASSETS.md` — 12 lines
- `docs/automation/S04_03_STOCK_NATIVE_RENDER.md` — 22 lines
- `docs/automation/S04_03_WORKER_SOURCE_QUEUE.md` — 22 lines
- `docs/integration/assets.manifest.json.example` — 41 lines
- `docs/map/A3_NATIVE_TERRAIN_REUSE.md` — 67 lines
- `docs/map/BUILDING_INVENTORY_SCHEMA.md` — 74 lines
- `docs/map/BUILDING_MODEL_NEEDS.md` — 19 lines
- `docs/map/GRM_STUDIO_ROUNDTRIP.md` — 7 lines
- `docs/map/MAP_001_AREA.md` — 14 lines
- `docs/map/MAP_003_G2_IMAGERY.md` — 86 lines
- `docs/map/MAP_003_GM26_TILES.md` — 46 lines
- `docs/map/MAP_003_GRM_AUTOMATION.md` — 19 lines
- `docs/map/P01_COPDEM_PILOT.md` — 41 lines
- `docs/map/P01_GEOGRAPHIC_CONTRACT.md` — 43 lines
- `docs/map/PRIPYAT_ARCHITECTURAL_TYPOLOGY.md` — 45 lines
- `docs/map/PRIPYAT_DIGITAL_GEOCATALOG.md` — 57 lines
- `docs/map/PRIPYAT_REFERENCE_REGISTER.md` — 16 lines
- `docs/map/S04_03_GRM_SOURCE_BLOCK.md` — 20 lines
- `docs/map/S04_03_PRODUCTION_HEIGHT.md` — 28 lines
- `docs/map/S04_03_SATELLITE.md` — 17 lines
- `docs/map/S04_03_SATELLITE_NATIVE.md` — 13 lines
- `docs/map/VEGETATION_SUCCESSION_POLICY.md` — 47 lines
- `reports/README.md` — 3 lines
- `sectors/manifests/README.md` — 3 lines
- `tools/asset_index/README.md` — 5 lines
- `tools/audit/README.md` — 3 lines
- `tools/automation/README.md` — 53 lines
- `tools/automation/cc01/README.md` — 9 lines
- `tools/automation/cc02/README.md` — 7 lines
- `tools/automation/cc02/demo_result.json` — 38 lines
- `tools/automation/cc03/README.md` — 4 lines
- `tools/automation/cc03/demo_result.json` — 14 lines
- `tools/automation/cc04/README.md` — 8 lines
- `tools/automation/cc04/demo_result.json` — 45 lines
- `tools/automation/cc05/README.md` — 2 lines
- `tools/automation/cc05/demo_result.json` — 25 lines
- `tools/automation/cc05b/README.md` — 10 lines
- `tools/automation/cc05b/demo_result.json` — 17 lines
- `tools/automation/cc05b/historical_gate.json` — 6 lines
- `tools/automation/cc05d/README.md` — 2 lines
- `tools/automation/cc05e/README.md` — 2 lines
- `tools/automation/cc05f/README.md` — 2 lines
- `tools/automation/cc05g/README.md` — 2 lines
- `tools/automation/cc05h/README.md` — 4 lines
- `tools/automation/cc05i/README.md` — 10 lines
- `tools/automation/cc05j/README.md` — 10 lines
- `tools/automation/cc05k/README.md` — 10 lines
- `tools/automation/cc05l/README.md` — 10 lines
- `tools/automation/cc05m/README.md` — 10 lines
- `tools/automation/cc05n/README.md` — 9 lines
- `tools/automation/cc05o/README.md` — 11 lines
- `tools/automation/cc05p/README.md` — 14 lines
- `tools/automation/cc05p/job.abandoned.json` — 11 lines
- `tools/automation/cc05q/README.md` — 13 lines
- `tools/automation/cc05r/README.md` — 2 lines
- `tools/automation/grm-auto01/README.md` — 34 lines
- `tools/automation/grm-auto02/README.md` — 48 lines
- `tools/automation/grm-auto03/README.md` — 41 lines
- `tools/automation/grm-auto04/README.md` — 21 lines
- `tools/automation/grm-auto04/TB_BULDOZER_CLI.md` — 25 lines
- `tools/automation/grm-auto04/TB_BULDOZER_NATIVE.md` — 12 lines
- `tools/automation/grm-auto04/TB_BULDOZER_RENDER.md` — 14 lines
- `tools/automation/grm-auto04/TB_BULDOZER_RESOURCES.md` — 17 lines
- `tools/automation/grm-auto04/TB_LOD_DIAGNOSTIC.md` — 20 lines
- `tools/automation/grm-auto04/TB_NATIVE_RESULT.md` — 19 lines
- `tools/automation/grm-auto04/TB_SPATIAL_QC.md` — 27 lines
- `tools/automation/grm-auto04/TB_VISUAL_RESULT.md` — 27 lines
- `tools/automation/grm-auto04/pipeline-v01/README.md` — 45 lines
- `tools/automation/grm-auto04/pipeline-v01/worker-v02/README.md` — 52 lines
- `tools/automation/grm-auto04/pipeline-v01/worker-v03-production/native-render/runtime-pins.json` — 1 lines
- `tools/automation/grm-auto04/pipeline-v01/worker-v03-production/osm-current/native/runtime-pins.json` — 1 lines
- `tools/automation/grm-auto04/pipeline-v01/worker-v03-production/osm-native/README.md` — 3 lines
- `tools/automation/grm-auto04/pipeline-v01/worker-v03-production/osm-native/runtime-pins.json` — 1 lines
- `tools/automation/grm-auto04/pipeline-v01/worker-v03-production/stage2-assets/README.md` — 2 lines
- `tools/automation/grm-auto04/pipeline-v01/worker-v03-production/stage2-assets/runtime-pins.json` — 1 lines
- `tools/automation/grm-auto04/pipeline-v01/worker-v03-production/surface-native/runtime-pins.json` — 1 lines
- `tools/automation/grm-auto04/pipeline-v01/worker-v03-production/tb-stage-candidate/README.md` — 3 lines
- `tools/gis/README.md` — 5 lines
- `tools/gm26/README.md` — 69 lines
- `tools/gm26/imagery/export-imagery.gms.example` — 6 lines
- `tools/gm26/imagery/imagery.profile.json` — 14 lines
- `tools/gm26/imagery/native-seam-probe/README.md` — 7 lines
- `tools/gm26/imagery/native-tiff-probe/README.md` — 6 lines
- `tools/grm_patch/README.md` — 3 lines
- `tools/tb_runner/README.md` — 88 lines
