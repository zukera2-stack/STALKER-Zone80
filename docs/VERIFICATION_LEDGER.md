# VERIFICATION LEDGER — что именно проверено, а что нет

Последний аудит: **2026-11-24**. Доказательство привязано к **конкретной операции, среде и версии**, не ко всему проекту. Новые результаты добавлять с датой и ссылкой, не переписывать исторические сведения.

**Словарь:** `PASS` подтверждено для названного критерия; `PARTIAL` часть; `BLOCKED` безопасно остановлено до проверки; `FAIL` реально не выполнен критерий; `NOT RUN` отсутствует запуск; `HISTORICAL` прошлый достоверный тест, но **не инструкция к повтору**; `SUPERSEDED` прежний подход отменён владельцем. Отчёт из Windows = **reported local evidence**, а не облачное непосредственное исполнение.

## Хронология фактических результатов

| ID | Что и где | Факт и ограничения | Статус / доказательство |
|---|---|---|---|
| E-001 | Foundation репозиторий | Приняты базовые файлы проекта и первичные ограничения | **PASS для документации**, merged PR [#1](https://github.com/zukera2-stack/STALKER-Zone80/pull/1), [#7](https://github.com/zukera2-stack/STALKER-Zone80/pull/7), [#8](https://github.com/zukera2-stack/STALKER-Zone80/pull/8); это не карта |
| E-002 | Исторический GRM incident | Лог `A task may only be disposed if it is in a completion state` во время RawSatelliteImage; ~8.3–8.7GB по отчёту | **CAUSE_UNKNOWN / NOT PROVEN OOM**; `AGENT_START.md`, `BASELINE_FROM_PRIOR_REPORTS.md` |
| E-003 | GIS/GRM синтетические сектора | Предлагались/проверялись форматы ASC/CSV/TML и контрольные сегменты; настоящий игровой импорт синтетики не подтверждён | **Синтетика/архив** [PR #12](https://github.com/zukera2-stack/STALKER-Zone80/pull/12), [#14](https://github.com/zukera2-stack/STALKER-Zone80/pull/14), [Issue #15](https://github.com/zukera2-stack/STALKER-Zone80/issues/15) ещё OPEN (исторический scope) |
| E-004 | TB-DEFAULT / Windows, прежний локальный отчёт | Автономное обнаружение и запуск редактора; журналы/хеши привязаны к конкретному прошлому окну/процессу, не к текущему PID | **PASS в рамках того запуска**, PR #22 и прежние TB-DEFAULT отчёты, не повторять как общий SOAK |
| E-005 | TB-UIA / Windows | Прочитано **203** элемента; `Import terrain...` был обнаружен как доступный `InvokePattern`; нажатие **не** совершалось | **PASS READ-ONLY / INVOKE NOT RUN**, [PR #22](https://github.com/zukera2-stack/STALKER-Zone80/pull/22) |
| E-006 | SOAK-60 / Windows | Реально завершено **50/120** циклов и **5/12** снимков; 55 дочерних diagnostic exit 0; основной runner exit code не сохранился | **PARTIAL, CAUSE_UNKNOWN**, [PR #31](https://github.com/zukera2-stack/STALKER-Zone80/pull/31), [Issue #32](https://github.com/zukera2-stack/STALKER-Zone80/issues/32) |
| E-007 | Recovery + synthetic lifetime / Windows | Восстановлены 50/5; 113 исходных хешей сохранились; синтетический процесс **27m 0.112s, exit 0**, Ctrl+C через реальный терминал не проверялся | **PASS recovery/probe, НЕ SOAK**, [PR #33](https://github.com/zukera2-stack/STALKER-Zone80/pull/33), CI [#45274819788](https://github.com/zukera2-stack/STALKER-Zone80/actions/runs/45274819788) 75/75; серия SOAK отменена |
| E-008 | MAP-001 / Windows preflight | Определён WGS84 bbox `30.045,51.398,30.070,51.414`; EXE GM26.2 x64 найден, PowerShell синтаксис PASS; Windows curl exit 7 к AWS/Overpass | **AREA/EXE PASS, источники блокированы в том запуске**, [PR #38](https://github.com/zukera2-stack/STALKER-Zone80/pull/38) |
| E-009 | Github-hosted public geodata | В прошлом GitHub Actions получены Copernicus DSM 60×58 и OSM XML 2.51MB, roads 446 way-lines, building footprints 439 way-polygons; 27 unresolved relations | **PASS для старого удалённого acquisition, HISTORICAL**, [run #45360016809](https://github.com/zukera2-stack/STALKER-Zone80/actions/runs/45360016809), [PR #40](https://github.com/zukera2-stack/STALKER-Zone80/pull/40). **Не новый способ доставки высот по текущему решению** |
| E-010 | MAP-002 / Windows Global Mapper Pro 26.2 | В локальном отчёте **два batch процесса exit 0**; исходный WGS84 ASC 60×58, затем UTM36N `60×62×30м`, 105–136.2558м, **253 NoData**, 3 ASC height samples и GeoTIFF half-pixel tiepoint | **PASS локального GIS экспорта, FAIL как TB-ready 64²**, [PR #41](https://github.com/zukera2-stack/STALKER-Zone80/pull/41), SHA `1eb251f5c48aeb2291f0f6cf7751a75b531ed538`, `map/MAP_001_PROGRESS.md`. Облачный аудитор не повторял Windows |
| E-011 | MAP-002 / локальное 2D preview | `MAP002-Pripyat-preview.svg` с рельефом и 453 SVG-road полилиниями из 446 OSM way, **без зданий** | **PASS как локальное preview по отчёту**, raw SVG не лежит в Git, [PR #41](https://github.com/zukera2-stack/STALKER-Zone80/pull/41) |
| E-012 | Building catalog / локальный | Отдельный GeoJSON: **439 way IDs**, один `building=no`, **27 relations unresolved**; этажность тегом 404/439, подлинность/высота/история не подтверждены | **PARTIAL**, [BUILDING_INVENTORY_REPORT](map/BUILDING_INVENTORY_REPORT.md) |
| E-013 | Облачный GRID-FIRST эксперимент / GitHub Actions | Был получен `64×64×30м` Copernicus-derived ASC+GeoTIFF и 0 NoData; 5 регрессионных тестов PASS | **HISTORICAL PASS СИНТЕТИКИ/УДАЛЁННОЙ ОБРАБОТКИ**, [run #45386386065](https://github.com/zukera2-stack/STALKER-Zone80/actions/runs/45386386065), [PR #43](https://github.com/zukera2-stack/STALKER-Zone80/pull/43) **CLOSED/SUPERSEDED без merge**. **НЕ использовать как готовый raster для текущего MAP-003** |
| E-014 | MAP-003 / Global Mapper Online Data | Нужен N51 E030 и точный квадрат 64²×30м EPSG:32636. Доступность онлайн-слоя, настоящая GM загрузка и новый экспорт **пока не показаны** | **NOT RUN**, [Issue #42](https://github.com/zukera2-stack/STALKER-Zone80/issues/42), [Draft PR #44](https://github.com/zukera2-stack/STALKER-Zone80/pull/44) — только координаты |
| E-015 | Terrain Builder import из пилота | Нет реального отдельно открытого и сохранённого TB-проекта с импортированными высотами; до сих пор только read-only UIA и отчёты | **NOT RUN**; Issue #42 |
| E-016 | Arma 3 / готовый мир 81.92 км | Нет WRP/PBO/RPT с проверенным запуском в игре | **NOT RUN**, Stage 001/PARTIAL |

### Отдельные уровни тестирования (не заменяют друг друга)

| Уровень | Реальное доказательство PASS | Чего этот PASS НЕ доказывает |
|---|---|---|
| T0 docs/CI | валидатор и unit/negative тесты по конкретному SHA, реальные логи GitHub job | запуск GUI, корректную географию, работоспособность Arma |
| T1 источники | идентификатор тайла, license/date, coverage и исходные heights/OSM фактически доступны | точность ground truth, исторические высоты |
| T2 GIS local | GM26.2 процесс/лог/exit + проверенные выходные размеры/NoData/CRS/контрольные точки | соответствие heightmap Terrain Builder, полноценный мир |
| T3 heightmap готов к TB | целевая **квадратная** сетка 64²×30м, origin, 5+ samples, NoData=0, одинаковые ASC/GeoTIFF/CRS | фактический импорт Terrain Builder |
| T4 TB sandbox | один реально открытый/сохранённый безопасно изолированный heightmap, скриншот и метрики | валидный WRP/PBO и игровой FPS |
| T5 Arma runtime | фактический WRP/PBO, in-game RPT/скриншот, measured load/perf | готовность всего региона без отдельной приёмки |

**Правило обновления:** у каждой новой строки указать `ID; local/cloud; exact task/commit; command; version; actual result; source log/sha/screenshot; caveats`. Не переносить статус между платформами, версиями, datasets и новыми сетками по аналогии. Истекший artifact — не живой источник, но его прошлая проверка остаётся архивным фактом.

## Назначено, но пока не проверено: крупная сквозная MAP-003 Issue #42

**Смена масштаба задания 24.11.2026:** вместо очередной точечной проверки принят **один интеграционный локальный pilot**: высоты из GM26 → синхронные дороги/preview → отдельный OSM геокаталог/будущие model families → один sandbox TB height import при безопасности. [Issue #42](https://github.com/zukera2-stack/STALKER-Zone80/issues/42) дополнена, **это план, не свидетельство исполнения**. Новых E-строк `PASS` за эту работу до Windows отчёта нет. Предыдущие E-010/E-011/E-012 остаются исторически действительными лишь в их собственной области. Сдача одной полной `MAP_003_INTEGRATED_RESULT.md` после реального выполнения; статусы потоков A/B/C/D отдельно.

## Локальное измерение MAP-003

[Единый отчёт](map/MAP_003_INTEGRATED_RESULT.md), 24.11.2026. Global Mapper Pro 26.2 экспортировал диагностический ASC 64×64 / 30 м с 629 NoData, а также UTM дороги с 446 уникальными IDs. Каталог зданий 449 записей остаётся PARTIAL. Terrain Builder не запускался.

## E-017 — офлайн-аудит геокаталога Припяти (24.11.2026)

[PRIPYAT_DIGITAL_GEOCATALOG](map/PRIPYAT_DIGITAL_GEOCATALOG.md). Реально обработан предоставленный владельцем MAP-003 verification ZIP из PR #46. 449 валидных полигонов/мультиполигонов, 0 точных геометрических дублей, 12 пар положительных наложений, 11 выше порога ревью. 135 жилых записей допущены к проверке сходства, 28 групп / 96 записей; 39 одиночных. 446 дорожных ID, 69,863 км суммы длин, 25 компонент геометрического графа. Два прогона дали побайтно одинаковые выходы. **PASS только для офлайн-анализа данного снимка**, не окончательный каталог физических зданий, не маршрутизируемая сеть, не доказательство советских серий. Исходные OSM роли отношений отсутствуют в ZIP. Исторические референсы и типы остаются PARTIAL; GM высоты с полным покрытием BLOCKED, TB NOT RUN. Никаких новых высот или игровых файлов.

## Дополнение 25.11.2026 — актуальные свидетельства (E-018…E-023)
| ID | Среда / операция | Измерение | Статус и источник |
|---|---|---|---|
| E-018 | Offline Python GIS, existing snapshot | 444/449 building records, 427/446 road IDs fully covered; two identical runs | PASS analysis only [coverage](map/MAP_003_COVERAGE_AUDIT.md) |
| E-019 | Offline road/surface audit | 784 contact candidates, 45 malformed tag fields, 45 area polygons; deterministic repeat | PASS static analysis only [roads](map/MAP_003_ROAD_AUDIT.md), [surfaces](map/MAP_003_SURFACE_AUDIT.md) |
| E-020 | Pinned GRM source / in-memory JS | 204 combined references, 23 external; 5+8+10 negative cases reported | PASS reference analysis only [vegetation](map/GRM_VEGETATION_PREFLIGHT.md), [roads/materials](map/GRM_ROADS_MATERIALS_PREFLIGHT.md), [infrastructure](map/GRM_INFRASTRUCTURE_PREFLIGHT.md) |
| E-021 | Owner Windows, read-only inventory | 321/321 a3 loose refs present, 23 external absent loose; 55 color candidates, 54 pairs | PASS existence scan only [inventory](map/GRM_LOCAL_INVENTORY_RESULT.md) |
| E-022 | Owner Studio open/save v02 | 6/7 changed materials restored Surface metadata; all 11 IDs/16 usages preserved | PASS editor roundtrip only [roundtrip](map/GRM_STUDIO_ROUNDTRIP.md) |
| E-023 | Cloud Python v03 transformer | 2 unittest methods PASS, 12 negative subcases; 203 refs, ZIP CRC PASS | PASS bounded transform only [v03 hashes/tests](map/GRM_CONFIG_PREFLIGHT_V03.md); native v03 NOT RUN |
E-014 original online acquisition remains NOT RUN; later local diagnostic export in integrated report has 629 NoData. No final full heightmap, no native generation, no TB import, no game PASS. [Current checkpoint](map/MAP_003_CURRENT_CHECKPOINT.md).

## E-024 — CC-01 Linux synthetic Worker (25.11.2026)
Actual Python 3.13.5 Linux tests: `python -m unittest -v test_worker.py` 9 methods PASS, 14 negative manifest subcases, repeat suite PASS 2.104s. Actual CLI two dependent jobs PASS then two verified skips. Code blobs checked against tested Git blob SHA, artifact hashes and scope in [CC01_RESULT](automation/CC01_RESULT.md). No native tools, Windows, detached survival, full process tree or scheduler tested. CC-02 next; Stage 001 PARTIAL.

## E-025 — CC-02 Linux synthetic failure/recovery (25.11.2026)
Actual Python 3.13.5 Linux, `python -m py_compile worker.py test_worker.py cc01_base.py`; `python -m unittest -v test_worker.py` twice, 13/13 methods in 14.418s / 14.198s, 9 invalid manifest subcases rejected. Actual runner SIGKILL during B, recovery blocked while child holds flock, then explicit recovery preserves A and creates new B attempt. Active child + descendant cancellation, unrelated sentinel alive, concurrent runner, nonzero/missing/wrong output, timeout, low disk and sampled RSS breach, two subprocess checkpoint exits around replace. CLI first a/b PASS, second both verified skip; measured sample peaks 11141120 and 10878976 bytes. [Report](automation/CC02_RESULT.md) / logs and source hashes. PASS only within fixed Linux synthetic scope; no hard tree/cgroup guarantee, Windows or native operation. Stage 001 PARTIAL.

## E-026 — CC-03 logical sector manager (25.11.2026)
Python 3.13.5 Linux stdlib. `python -m py_compile sector_manager.py demo.py test_sector_manager.py`; `python -m unittest -v test_sector_manager.py` twice: 11/11 methods, 0.042s / 0.041s. Demo used five exact base repository blobs (existing foundation generator and validator plus three config files) verified by Git blob IDs: 64 coordinate-only manifests, 112 shared edges, zero seam issues for fixture, boundary anchor S01_00, interior edit dirty S00_00 only, reordered input hash identical. [Report and hashes](automation/CC03_RESULT.md). PASS synthetic planning only; not native seams, real CRS, placement, worker scheduling or Stage promotion.

## E-027 — CC-04 Config Builder review / Asset Manager (25.11.2026)
Linux Python 3.13.5, standard library. `python -m py_compile config_builder.py test_config_builder.py demo.py` PASS; `python -m unittest -v test_config_builder.py` twice 13/13 in 1.380s and 1.430s. Real owner v02/inventory/v03 ZIP SHA matched previous reports, two demo reports byte-identical; counts 203/179/22/2, 0 runtime approval. Separate connector source audit 204 unique reference paths (181 stock candidates, 23 external). [CC04_RESULT](automation/CC04_RESULT.md), source/tests/logs in tools/automation/cc04. PASS review-only, production/native BLOCKED. No native output, GIS generation, placement, Windows validation or stage promotion.

## E-028 — CC-05 read-only GM input validation (25.11.2026)
Python 3.13.5 Linux stdlib: py_compile PASS, 12 unittest methods PASS twice (0.088s / 0.093s). Actual pinned owner MAP-003 ZIP CRC/hash checked; read-only ASC/PRJ review returned expected exit 2 twice, identical report, 3467 valid +629 NoData; 5/5 historical control samples matched exactly. Source review at GRM 2aef2040836daa11a8a368bb0c7f9ecd8f405d65: BuildContext.SetData seam, lazy elevation builders, native nodes vs ASC centers, mutation/out-of-bounds and OSM dependencies. [CC05_RESULT](automation/CC05_RESULT.md). PASS validation only, native provider not implemented or tested. No real heights created, Stage 001 PARTIAL.

## E-029 — CC-05B GM-only bridge candidate (25.11.2026)
Python stdlib `python -m unittest -v test_gm_node_input.py` 8/8 methods PASS twice (0.001s each); asymmetric 3x3 in-memory test, exact node-center alignment, hash, NoData, metadata and numeric rejection, Float32 conversion measurement. Actual historical pinned ASC rejected by node-alignment gate; earlier CC-05 count 629 NoData unchanged. Native C# source and smoke harness written against inspected upstream API, NOT compiled locally: dotnet absent, DNS to NuGet/GitHub failed. No native GIS/GRM layer, new raster or approved runtime dependency. [CC05B_RESULT](automation/CC05B_RESULT.md).

## E-029 — CC-05C actual native core bridge
[CC05C_RESULT](automation/CC05C_RESULT.md): owner 34/34 package hashes, 32/32 resolved lock entries, upstream core 344 files unchanged. Actual restore exit 0, Release build exit 0 (31 upstream warnings/0 errors), synthetic native smoke twice exit 0 identical fingerprint, Python 8 PASS. First restore timeouts and mistaken DLL path documented. No Arma3 module or real GM generation tested. Stage 001 PARTIAL.

## E-030 — CC-05D native synthetic Arma3 tree layer
[CC05D_RESULT](automation/CC05D_RESULT.md): actual Arma3 restore/build PASS (12 upstream warnings, 0 errors), 39 package hashes and 35+3 resolved lock entries match; 530+173 archive files unchanged. Actual native probe twice exit 0 identical output, synthetic OSM three nodes and supplied grid yielded 0/1/3 selected; relative Z, unchanged grid and denied fallback PASS. First equator fixture failed point count, documented. No real GM input or output; Stage 001 PARTIAL.

## E-031 — CC-05E native config and pilot coordinate review
[CC05E_RESULT](automation/CC05E_RESULT.md): actual Release companion build 0 warnings/errors incremental, two identical native diagnostic runs, strict missing model refusal and 163 unresolved paths; 11 materials/16 usages/10 surfaces/9 roads. Four corners max local 0.000122 m/absolute UTM 0.000933 m; two modified input copies rejected by SHA. Ten private Library file copies confirmed by listing. No actual real grid or generation; Stage 001 PARTIAL.

## CC-05F — actual native strict model resolution
[CC05F_RESULT](automation/CC05F_RESULT.md): 491 valid cache records, 163/163 actual v03 lookups with strict parser and no placeholders, missing entry/unknown/modified input rejected. Restore/build exit 0, repeated identical output. No real model files tested, no placement. Stage 001 PARTIAL.

## CC-05G — native v03 layer and clearance
[CC05G_RESULT](automation/CC05G_RESULT.md): Release 0 errors/0 warnings, 2 identical process runs, 26 records, 7 native builder types, unchanged grid and +100m Z shift, missing dependency rejected. Interior road probe clearance 0m FAIL; outside edge 2m PASS. Real generation blocked.

## CC-05H — synthetic state-aware native tree placement
[CC05H_RESULT](automation/CC05H_RESULT.md): actual offline restore/build, two identical successful native runs, 6/5/5 records by state, road occupancy 1/0/0, stock anchor shift 2m. Initial failed exact model-anchor assertion retained; final test distinguishes native composition offset. 703 upstream files unchanged. No real placements. Stage 001 PARTIAL.

## CC-05I — bounded native forest
[CC05I_RESULT](automation/CC05I_RESULT.md): actual offline build and two identical final runs, 46 distinct models; same synthetic forest changes road occupancy from 50 to 0, relative Z response +100m, no grid mutation. Stock ForestBuilder dependency denied. Final review counts nonzero, no physical collision or production approval. Stage 001 PARTIAL.

## CC-05J — native vegetation transitions
[CC05J_RESULT](automation/CC05J_RESULT.md): actual offline incremental build, two identical runs, 5 native layers, 41/0 road points, no persistent grid mutation, +100m Z response. Per-layer final review and ownership reconciled. Clip-first equivalence FAIL; cross-layer/real seam/halo NOT TESTED. Stage 001 PARTIAL.

## CC-05K — bounded native roads, rail and bridges
[CC05K_RESULT](automation/CC05K_RESULT.md): offline build 0 errors/warnings incremental, two identical runs, 9 road profiles/2 non-bridge shape records read back; 13 native object records. Unchanged grid and +100m response. Short isolated bridge omission and disused rail state loss observed. Physical fit/runtime NOT RUN. Stage 001 PARTIAL.

## CC-05L — bounded native hydrography and diagnostic mask
[CC05L_RESULT](automation/CC05L_RESULT.md): two identical runs, 13 native placements, +100m Z, unchanged grid, six pixel controls; 16 usages/11 colors checked. Full IdMap and actual water rendering NOT RUN. StreamTunnel flag, width and canal defects preserved as observations, not approvals. Stage 001 PARTIAL.

## CC-05M — bounded surface plan
[CC05M_RESULT](automation/CC05M_RESULT.md): actual offline build and two identical executions; 17 point controls and all pixels in both masks matched semantic palette, 4 invalid inputs refused per run. Grass/Forest forbidden height dependency observed. Candidate asphalt preservation tested only in fixture. Full stock IdMap, actual coast/ice, runtime and real map NOT RUN. Stage 001 PARTIAL.

## CC-05N — bounded native infrastructure
[CC05N_RESULT](automation/CC05N_RESULT.md): offline build and two identical executions; 55 fence, 5 oriented, 8 tree-row, 0 sidewalks; +100m Z response; grid unchanged. Actual omitted retaining wall/gate/power pole, unconfigured postbox and one road-overlap fence point are review findings, not physical proof. Full catalog, real map and runtime NOT RUN. Stage 001 PARTIAL.

## CC-05O — integrated synthetic GRM
[CC05O_RESULT](automation/CC05O_RESULT.md): 13 generators in same context, two byte-identical runs, +100m world Z, unchanged grid, 994/1048 point-pass records. Unknown state explicitly recorded. Full native catalog, native IdMap, physical collision, worker integration and real map NOT RUN. Stage 001 PARTIAL.

## CC-05P — guarded job/result contract
[CC05P_RESULT](automation/CC05P_RESULT.md): two identical suites, each 5 actual native jobs, 20 input refusals, 6 modified result refusals. Exact 27 catalog names and logical/content/review digests checked, +100m response. No worker, durable publication, real map, full physical or source lineage proof. Stage 001 PARTIAL.

## Documentation handoff after CC-05P — 25.11.2026
No new native execution or new PASS. Re-read current PR #47 HEAD `ff84106de719dbb17fd1caa749cf5aa5269b9698`, confirmed repository tree contains prior CC reports and current Worker/sector/child sources; private Library names checked by listing, not byte rehash. [RESUME_CC05Q](automation/RESUME_CC05Q.md) supersedes old next-step instructions, distinguishes evidence from planned work and documents CC05Q criteria. Stage 001 PARTIAL; local MAP-003 blockers unchanged.

## CC-05Q — native synthetic Worker integration, 25.11.2026
[CC05Q_NATIVE_RESULT](automation/CC05Q_NATIVE_RESULT.md), Draft PR #48, measured code 2c5b696571407b38d2fcf781a0b31a1c6a017a6b. Owner files and offline SDK/GRM/BIS verified; clean build 0 errors/43 warnings. CC05P suite matches prior digest. Two native integration suites, 12 checks each, 4 successful and 4 deliberately cancelled/failed/interrupted child starts per suite. Verified durable review, skip, changed input/binary, tamper, expiry, stop/RSS/timeout, lock and same-boot recovery after Worker SIGKILL. Only bounded Linux synthetic; hard memory/Windows/reboot/unknown PID/production gates remain open. Stage 001 PARTIAL; local 629 NoData unchanged.

## CC05R — native-to-sector review integration, 25.11.2026
[CC05R_RESULT](automation/CC05R_RESULT.md), code 7954bd57b9d7ca72404b1841204989f906686459. 2 suites x 12 checks, 2 actual native launches per suite. Deterministic 64 review nodes/112 edges, fixture covers two nodes, 62 NOT_COVERED. Verified selective review cache, actual changed native input, failed dependency, expiry, stop/resume, corruption, lock, collinear seam gate. No independent sector generation, Windows, real geometry or stage promotion.

## Дополнение 29.11.2026 — сверка актуальных checkpoint
| Проверка | Измеренный факт | Граница доказательства |
|---|---|---|
| G1 | 4096 finite/0 NoData, 64², 30 м, EPSG32636, Float32 TIFF, max ASC/TIFF delta 0.000049988 м | [Issue](https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7198350102), reported Windows; diagnostic SRTM, rights/datum pending, старый Copernicus 629 NoData не текущий input |
| G2 | Offline synthetic native PASS per AGENT_START; EOX 2016 metadata identity separately confirmed | [G2](map/MAP_003_G2_IMAGERY.md); real satellite export NOT RUN, no release rights claim |
| Worker | Windows bounded GRM actual child recovery PASS, repeat SKIP | [Issue](https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7238082100); not full native TB/reboot |
| TB recovery | Historical saved import reconciliation NO_REIMPORT, 4563 objects | [Issue](https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7238766930); fresh native recovery remains open |
| Buldozer | Changed-copy x64 native Connect, center (960,109,960), trees visible | [Issue](https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7244794655); template effect/exact probe NOT RUN |
| TB | Fresh 4563 exact parsed unique poses, 0 lost/extra, tv4p unchanged | [Issue](https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7252617549); native shape geometry/template acceptance and fresh recovery open |
| Geography | Local original Zona.grma3m owner center recovered, GRM source UTM reviewed; PROJ computed candidate EPSG32635 rectangle, not elevation generation | current_package; native CoordinateSharp parity NOT RUN, full-world approval pending |

Document revision only; no new native run, no stage promotion.

### P01 measured native geometry — 29.11.2026
[Geographic contract](map/P01_GEOGRAPHIC_CONTRACT.md): local GRM TerrainAreaUTM actual invocation exit 0, four corners+center, UTM35N, 81920m. Independent PROJ center delta ~0.459mm, native roundtrip max ~0.445mm, 64 core sectors/112 edges exact in coordinate-only test. No native raster/real source generation; production approval still pending. G2/GM access and T01 native remaining tests not executed.

### P01_G2_REAL_01 — 29.11.2026, bounded actual online GM imagery
[G2 report](map/MAP_003_G2_IMAGERY.md): exact historical EOX 2016 WMTS layer metadata success, separate native GM26.2 batch exit0 in 58.204 s, owner GM session preserved. TIFF 925922 B SHA256 7992049dcc8ee919f1e01bcb15595679ab0c9ac31df10068183b7d43938ae7a4. Existing pinned QC exit0, 480², 4m, EPSG32636, PixelIsArea, 230400 opaque/0 nonopaque, valid TFW and PRJ. Visual diagnostic preview nonuniform landscape. Nominal source GSD 10m, actual matrix/coverage/rights and GRM alignment pending, no final production source approval. GM warnings invalid extended-extent layer definitions; persistent settings side effects not audited. No real full-world imagery, WRP/PBO or T01 progress. Supersedes G2 real NOT RUN only for this bounded pilot.

### P01_G2_CATALOG_01 — 29.11.2026
Actual installed GM26.2 catalog inspected through supported UIA, 4 expanded categories; World Imagery, Sentinel, Landsat8, NAIP and regional offerings observed. Main owner session preserved; catalog restored and closed, 132/0 nodes/errors final. Bounded catalog inventory PASS; source detail/rights/coverage NOT ESTABLISHED, no new imagery downloaded. [G2 result](map/MAP_003_G2_IMAGERY.md). No stage promotion.

### P01 SAT NATIVE — 29.11.2026
Synthetic native imagery injection and seam probe PASS, 1024/1024 samples, 64 seam transitions, 5 denied builder lookups; final build 0 warnings/errors, exit0. Real TIFF decode, georeferenced seams, render and production source gates not run. [Probe and report](../tools/gm26/imagery/native-seam-probe/README.md).

## WGC — общий инструмент Windows (решение владельца 29.11.2026)
Использовать существующий общий инструмент, не создавать отдельный захватчик Zone80:
`D:\Zagruzka\ZPB_SHARED_TOOLS\windows-wgc-v1\capture_window.exe`.
Рядом README.md и MANIFEST_SHA256.json. Перед использованием проверить актуальный manifest, путь и хеш; 29.11.2026 все шесть записей совпали по размеру и SHA256. Проверенный exe: SHA256 fb002b7d8ec4384176cf42302096162e78c1425e5bccd6e486315c9fc8620f67, 334336 B. Не изменять общий инструмент без отдельного согласования.
CLI: capture_window.exe HWND PID PNG EXE CREATION_FILETIME TITLE_TOKEN. HWND/PID/FILETIME в десятичном виде, EXE точный полный путь, TITLE_TOKEN уникальная часть текущего заголовка (не менее 4 символов), PNG новый файл в собственном QA-каталоге. FILETIME = $p.StartTime.ToUniversalTime().ToFileTimeUtc(), не .Ticks. Перед вызовом сверить принадлежность процесса, parent, session, конкретный проект и HWND, не выбирать чужой процесс. Exit0/WGC_OK означает записанный PNG; exit2 WinRT error; exit3 validation/runtime error. Проверять актуальность, размер, содержание, hash и scene markers; не повторять вслепую. Исторический fixture_report.json: два разных PNG 642×392, неверное время создания и title отвергнуты без output, fixture закрыт. Отчёт прочитан, хеши проверены, тест не повторялся. Собственный предыдущий WGC fixture Zone80 также реально прошёл (386×273, два контрольных цвета, exit0), но новый локальный захватчик больше не нужен.
WGC — получение изображения окна, UIA — семантика и управление, CLI/API — выполнение. Не захватывать рабочий стол/чужие окна, не отключать системные индикаторы и не обходить ограничения. PrintWindow/BitBlt не основной путь. Ограничения v1 по исходнику: окно видимо и не свёрнуто, same session, размер 320×200–8192×8192, alpha принудительно 255; мелкие popup/menu могут не поддерживаться. Реальный захват GM/TB/Buldozer этим EXE в Zone80 ещё NOT RUN; при отсутствии кадра — диагностика и независимая работа, не обход. Сохранить путь как shared dependency; не копировать бинарник в GitHub или библиотеку.

### WGC small-window QA — 29.11.2026
Owner asked to test the v1 minimum-size restriction. Original shared source/exe unchanged (exe SHA256 fb002b7d8ec4384176cf42302096162e78c1425e5bccd6e486315c9fc8620f67). Separate scratch candidate only: local `D:\Zone80\WGC_SMALL_7876418de5884e7dba3a613077cb2452\capture_window.exe`, SHA256 7c08116f2b37efa2c66bc69a68c84c47385e7ad8a59a959a7df6bcb66b009f4d. Changed three minimum-size guards from 320x200 to 1x1; upper bounds and identity checks unchanged. Build exit0. Same owned synthetic Windows Forms fixture: original exit3 WGC_ERROR size/no PNG; candidate exit0, item226x129, content220x126, 3 frames, PNG SHA256 53ac45ff158c85f42f4055d11759eef2a64fbc4654c528ac1c935d7403b7c6c1; independent pixel QC 11000 red/11000 blue. Wrong-title candidate exit3/no PNG. Fixture closed. PASS for 220x126 dialog fixture only; actual TB popup/menu, 1x1, minimized window and production replacement NOT RUN. Shared v1 remains canonical until coordinated promotion; do not overwrite or duplicate shared tool. Local report.json retained.

### P01 SAT TIFF + T01 WGC — 29.11.2026
[Code and bounded result](../tools/gm26/imagery/native-tiff-probe/README.md): existing diagnostic TIFF readback into actual native GRM, 64² nodes/20m, four 32² tiles, independent 16384 bytes equal, 2176 colors, source hash unchanged. No production source/GSD/render acceptance. Shared WGC v1 actual own TB GRMAUTO04 1010×761 capture PASS, 4563 objects visible; no UI change. Native shapes/Height/recovery remain open. No new imagery acquired.

### T01 native shape export 29.11.2026
[Actual result](map/T01_NATIVE_SHAPES_RESULT.md). Native export PASS, 2 lines/20 ordered vertices, original ID/ORDER preserved, max delta 6.55098µm, exact geometry/schema equality false; native adds __LAYER/__ID, source PRJ absent. Full strict acceptance PARTIAL, no tolerance silently changed. Own editor success modal closed; tv4p hash unchanged. G1 archived inputs not located in bounded local/Library search, provenance still pending.

### P01 COPDEM pilot 29.11.2026
[Actual GM/source QC and TB checkpoint](map/P01_COPDEM_PILOT.md): one approved original GLO-30 Public 2021 tile, GM SOURCE_URL native download/export exit0, 64²/30m, 4096 finite/0 NoData, 105–136.2559m, ASC/TIFF max Δ0.000049976m, five independent source bilinear controls max Δ0.000083367m; EGM2008 documented by provider. Empty owned isolated TB launched, last readback zero objects/no modal, MCP init conflicts block import; no WRP/PBO, no production approval.

### P01 COPDEM native TB 29.11.2026
[Follow-up](map/P01_COPDEM_PILOT.md): actual terrain-only ASC import/save/fresh reopen PASS, zero objects, WGC 1920x1040 twice, core file hashes unchanged across reopen, both owned editors closed. No mapframe/native numeric height verification yet; GIS control values not TB readback. Stage001 PARTIAL.

### S04_03 production height, 29.11.2026
[Actual first-sector result](map/S04_03_PRODUCTION_HEIGHT.md). Owner-approved EPSG32635 geometry; GM native two-source mosaic (one new N51E029, reused N51E030), TB and GRM 512²/20m, halo 514², 0 NoData, ASC/TIFF max Δ0.00005m, halo interior exact, 9 independent source controls max Δ0.000142005m. Height GIS PASS, all other layers/native consumption NOT RUN. Direct GM batch, not connected Worker. 0 complete sectors, 1 in progress. Stage001 PARTIAL.

### S04_03 native TB staging, 29.11.2026
[Actual result](map/S04_03_PRODUCTION_HEIGHT.md): real 512² height ASC imported into isolated TB, WGC 1920×1040 confirmed terrain, zero objects, TV4P saved and own editor closed. Both source ASC hashes unchanged. No mapframe, fresh reopen, numeric TB readback or GRM integration yet. Stage001 PARTIAL, 0 fully completed tiles.

### S04_03 native GRM/source block 29.11.2026
[Actual result](map/S04_03_GRM_SOURCE_BLOCK.md). Reused CC05 bridge bounded to exact approved 512² GM node ASC, native readback 262144/262144 exact Float32, 3328 contour lines/65467 vertices, no raw fallback; original sources unchanged. STAC candidate Sentinel2 2021-08-15 10m footprint covers review bbox; SCL HEAD200, visual HEAD timeout, no imagery download, OAM query found0. Historical OSM request HTTP406, no vector data. No roads/landcover/placement/Worker queue/WRP/PBO; Stage001 PARTIAL.

### S04_03 satellite working base 29.11.2026
[Actual result](map/S04_03_SATELLITE.md): owner approved 2021/Sentinel2 10m, native GM downloaded original TCI/SCL exactly matching catalog hashes, core1024²/halo1028², EPSG32635, 1048576 opaque, zero black, exact halo interior. SCL 2067 dark/unclassified of265225, no classified clouds; actual visual NE haze/cloud-like patch, final cleanliness PARTIAL. GRM/TB imagery integration NOT RUN, OSM archive remains blocked. No bulk or stage promotion.

### S04_03 satellite native 29.11.2026
[Actual result](map/S04_03_SATELLITE_NATIVE.md). GRM raw imagery 1024²/10m, independent 4194304/4194304 bytes, no fallback. TB RGBA layer registered but native console rejects mixed bands; copied project rejected. GM RGB24 derivative exact 3145728 RGB bytes and georef. Clean copy opened; exact filename readback showed unexpected prefixes twice, import not confirmed; own dialog left open. OSM ohsome v1 HTTP403, v2 key required. No imagery render PASS or vectors.

### S04_03 RGB24 native resume 29.11.2026
[Actual result](map/S04_03_SATELLITE_NATIVE.md): owner confirmed accidental input, fresh exact filename readback, native RGB24 import/save PASS, both rasters persisted, no mixed-band console error, source height V4D unchanged. WGC scene still elevation-only with satellite warning icon, full render not accepted; View expand denied via UIA, no input fallback. Own editor closed. OSM remains blocked.

### S04_03 production Worker v03R1 29.11.2026
[Actual result](automation/S04_03_PRODUCTION_WORKER.md): two real native GRM children under existing Windows Worker v02 job ownership; exact height bytes, exact unordered contour features, exact satellite pixels, 14-file handoff PASS. One foreground invocation exit0, resume 1.245s all SKIP with five hashes and three attempts unchanged, pre-start stop exit2 no changes. Prior v03 order-only difference independently reconciled; old attempt preserved. GM/TB reused, OSM and TB visual/mapframe blocked/pending, full conveyor and multi-sector queue PARTIAL. No raw data, placement, bulk or game build.

### S04_03 production Worker source cache and queue 29.11.2026
[Actual result](automation/S04_03_WORKER_SOURCE_QUEUE.md). 4 exact original TIFF hashes/headers, 359552430 bytes indexed in place, CC03 64 logical entries/224 directed neighbors/one authorized/zero complete; actual run and repeat exit0, base SKIP and checkpoint hashes unchanged. TB stage candidate launched own blank editor, Open Invoke no dialog, foreground not own after supported restore, stopped and closed own editor; no native reopen/render. Saved core unchanged. No repeated GM acquisition, OSM, other sector, placement or build. Stage001 PARTIAL.

### S04_03 conveyor stage 1, 29.11.2026
[Actual result](automation/S04_03_STAGE1_GEODATA.md): three actual native GM batch jobs, 16 output/sidecar byte matches, owner GM unchanged, first exit0 22.8s, repeat exit0 6.06s all SKIP and ten hashes/three attempts unchanged. Existing Worker and source cache reused. PARTIAL_OSM_BLOCKED; no missing-source acquisition, actual vector intake, other sector or placement/build. Stage001 PARTIAL.

### Stage 1 intake wiring 29.11.2026
[Actual result](automation/S04_03_STAGE1_INTAKE.md): known-source recovery and strict OSM XML intake wired into existing stage1_run.py; four real source HIT, prior GM/GRM SKIP, native reader compile and existing fixture 18/5/0 count readback PASS, actual archive inbox empty BLOCKED_ARCHIVE_MISSING. Repeat exit0, current receipt unchanged. Real archive validation, missing-file restoration and new-source discovery NOT RUN. No other sectors or placement/build.

### Stage 2 native asset gate 29.11.2026
[Actual result](automation/S04_03_STAGE2_ASSETS.md): owner approved transition despite stage1 archive blocker. Exact reconstructed v03 editor-only hash, native parser 163/11/16/9 and 27 registered generators, no Generate. P: 201/203 loose nonempty, 2 missing ice textures, two ZPB model hash matches. Integrated stage2_run first/repeat exit0, previous GM/GRM SKIP, unchanged receipt, identical logs. Runtime asset release, real geometry, full masks, placement remain NOT RUN. Stage001 PARTIAL.

### Modern civilian OSM and natural-cover candidate 29.11.2026
[Actual result](automation/S04_03_MODERN_OSM.md): owner superseded mandatory 2021 vector date; actual SliceOSM PBF download 837988 bytes, provider snapshot and native count 101495 match; conservative natural-only candidate 197 polygons/3810 vertices, native validity and independent ring/bounds/area QC PASS. First/second attempt distinction documented, actual current modern_run repeat exit0 7.856s unchanged hashes, historical intake bypassed by approved policy (not access bypass). Full masks, other civil geometry, source completeness and cache-miss automation remain PARTIAL. Raw geodata local; no sensitive layer, placement, bulk or game build.

### S04_03 natural material and vegetation eligibility mask 29.11.2026
[Actual result](automation/S04_03_NATURAL_SURFACES.md): native GRM PolygonDrawHelper on 197 accepted natural polygons, 1024² 10m, 190679 material pixels, 53518 wetland hold, 804379 unknown, 1590 overlap; 190644 vegetation eligibility, not placements. Exact all-pixel palette/precedence/PNG raw parity and 3907 independent interior samples PASS, 189 boundary exclusions. First and repeat exit0, repeat 12.288s SKIP render and unchanged checkpoints. Provisional candidate only, no full IdMap, halo, runtime asset or complete coverage. Stage001 PARTIAL.

### Worker script audit 29.11.2026
[Actual result](automation/ZONE80_WORKER_SCRIPT_AUDIT.md): 19 root Python + PS1 role audit; source review confirmed stock gentb/BuildersCatalog/renderer/layers; modern_run.py changed to read-only readiness with existing helpers, no custom mask requirement, actual exit0. Legacy surface_run actual guarded exit2, ten protected hashes and one surface attempt unchanged. Native generation NOT RUN; existing config/runtime and vector handoff gates open. Stage001 PARTIAL.

### S04_03 stock native renderer 29.11.2026
[Actual result](automation/S04_03_STOCK_NATIVE_RENDER.md): existing native IdMapRender/SatMapRender on filtered natural OSM + exact GM/GRM inputs and v03. 1024² all opaque, five native colors, 24 builders once, actual native lake intermediate, GM grid unchanged and raw satellite exact. Native manual and Job Object Worker output 3 files byte-exact; independent palette/count/PNG CRC parity PASS; repeat exit0 8.337s SKIP, 14 hashes/one attempt unchanged. No full geography, ice/base-world closure, object placement, full TB export or runtime. Stage001 PARTIAL.

### Documentation audit 29.11.2026
[Whole-corpus audit](audits/PROJECT_AUDIT_20261129.md): isolated exact head 81b74d5d53b7c05dd01c606789cfbbf9238ffc9e; 207 text/config files, 9274 lines, 43 automated old-state/current match candidates, zero missing relative targets under literal-link scan. Reconciled authority/profile/CRS/channel instructions, marked high-risk handoffs historical. No new native tests/build/data acquisition/promotion.

## 29.11.2026 — repository integration (T0 only)

Owner approved merge of PR #52; GitHub confirmed merge commit 306c3b3166daf0f82711645fc155c2752f6243ce. Foundation CI [46298758737](https://github.com/zukera2-stack/STALKER-Zone80/actions/runs/46298758737) SUCCESS on exact pre-merge head 8d00a31fce8ef737c5a0887b51b133fd319cc424; 17/17 local checks. History retained. Stage001 PARTIAL; no native or runtime acceptance from merge. See [repository archive index](audits/GITHUB_ARCHIVE_20261129.md).

## 29.11.2026 — management sync (T0/library only)

D11 supersedes prior transfer channel. Library root redirect replaced, previous entry retained; stored bytes read back: redirect SHA256 0d4569a649622625bd8e2a7e69cf1e1105d508cefbd9cc43807a566765d1505d; TOOL_KNOWLEDGE 26529 bytes SHA256 1a160fbabc095c1b19fcbeeaed0e46d58708e75251579498cdc58c38c8e22cba. 70 Library files / 9 folders indexed by metadata, not all bytes checked. Clean main-based isolated worktree created; original checkout untouched. Local source-cache/queue existing verified readback retained, no regeneration. [Audit](https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7261423811). Stage001 PARTIAL; no native/game or independent agent behavior run.

## 29.11.2026 — exact v04 recovery and native catalog

[Measured review](map/GRM_CONFIG_PREFLIGHT_V04.md): exact recovered output, 10 builder negative cases, native parser 163/11/16/9/27 and historical semantic parity, 3 native negative cases. Review only; stock config emission, ice/runtime dependency closure, full layers and game NOT RUN/BLOCKED. No new map, no production approval.

## 30.11.2026 — own ice material

[Measured native binding and export](map/GRM_CONFIG_PREFLIGHT_V04.md): exact PAA unpack, only unique Zone80Ice surface, unchanged stock clutter, synthetic RVMAT resolved own paths, historical parser modes preserved and three native rejects. Review-only; engine/physics, remaining stock runtime and full generation NOT RUN.

## 30.11.2026 — native world config and installed archive metadata

[Measured native review](map/GRM_CONFIG_PREFLIGHT_V04.md): synthetic full-size config fixture seven files, 35 local clutter bindings, native base-only requiredAddons. Actual 201 stock references in 24 archives, 76 selected configs, 34 direct and 28 formerly unresolved classes confirmed. [Successor manifest](../configs/grm/zone80-v04-owned-ice.dependencies.review.json) is review-only; global stock inheritance, recursive resource closure and runtime NOT RUN. No real generation.

## 30.11.2026 — native model/material reference closure

[Measured native review](map/GRM_CONFIG_PREFLIGHT_V04.md): 163/163 seed models, 164 total, 1468 LOD, 300 RVMAT, 585 PAA, 25 BISURF entries, 1074 stock references and 42 candidate classes. [Model metadata manifest](../configs/grm/zone80-v04-owned-ice.model-dependencies.review.json) is bounded review only; recursive config closure, stock inheritance, entitlement/runtime still open.

## 30.11.2026 — recursive CfgPatches closure

[Measured review](map/GRM_CONFIG_PREFLIGHT_V04.md): 998 native/prior classes + 3 existing extracted text declarations, 1001 reachable, 2089 edges, no mixed graph cycles/unresolved, official CfgConvert synthetic 42-addons roundtrip PASS. [Aggregate manifest](../configs/grm/zone80-v04-owned-ice.patch-closure.review.json) review only; three installed binary parity, global stock inheritance and clean runtime remain open.

## 30.11.2026 — base-game config runtime probe

[Prepared scope](map/GRM_CONFIG_PREFLIGHT_V04.md): exact profile/manifest, 46 checks, six synthetic log-validation tests and 35/35 foundation PASS. Arma launch, engine checks, stock inheritance and entitlement NOT RUN. Separate explicit launch approval pending; no PBO/WRP/placement or production authorization.

## 30.11.2026 — parallel Arma runtime policy

Owner approved extending D10 from Buldozer to client/dedicated/HC. [Unified protocol](automation/ARMA_PARALLEL_RUNTIME_PROTOCOL.md) applies isolated profiles/logs, full port reservation for network tests, resource budgets, process identity and own-only cleanup. Prior diagnostic launch was blocked before creation by concurrent dedicated server ([Issue #42](https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7278605710)); current policy replaces empty-host requirement with actual conflict checks. Runtime coexistence and 46-check probe NOT RUN in this documentation package.

## 30.11.2026 — actual base-game config probe

[Runtime evidence](map/GRM_CONFIG_PREFLIGHT_V04.md): actual Arma 2.22.154089, 46/46 fresh RPT records, normal exit 0; official platform only. [Runtime manifest](../configs/grm/zone80-v04-owned-ice.runtime-config.review.json). Effective 3DEN/Editor/UI edges PASS, installed binary byte parity NOT RUN. Own-world inheritance and no-paid-DLC entitlement NOT RUN; parallel coexistence not exercised. No generation authorization.

## 30.11.2026 — own synthetic WRP/PBO build

[Own fixture evidence](map/GRM_CONFIG_PREFLIGHT_V04.md): native 2048m/11 material source, 52 PAA, CfgConvert 25 RVMAT roundtrip, OPRW exact height/material cell readback, 85 own PBO entries exact. Binarize 35 named model/933 No entry diagnostics OPEN. [Fixture manifest](../configs/grm/zone80-v04-owned-ice.world-fixture.review.json) review only; world runtime/entitlement/visual/physics NOT RUN.

## 30.11.2026 — Binarize environment diagnosis

[Measured four-pass result](map/GRM_CONFIG_PREFLIGHT_V04.md): named stock model errors 35->0, No entry 933->73, asserts 60->0, own RVMAT 25 OPEN. [Investigation manifest](../configs/grm/zone80-v04-owned-ice.binarize-investigation.review.json). Original PBO unchanged; corrected successor blocked pending explicit own P: staging permission, no shared config changes.

## 30.11.2026 — authorized own-prefix staging

[Successor evidence](map/GRM_CONFIG_PREFLIGHT_V04.md): 144 own files staged, no missing models/materials/textures or asserts, 73 residual config messages. 85 PBO entries exact, only WRP changed; native 16384 cells exact. [Manifest](../configs/grm/zone80-v04-owned-ice.staged-world-fixture.review.json). Actual world runtime NOT RUN.

## 30.11.2026 — staged own-world runtime preflight

[Own-world probe](map/GRM_CONFIG_PREFLIGHT_V04.md): 39 config checks/33 terrain samples prepared, seven synthetic parser tests, 46/46 foundation. VRAM headroom below previous 3072 MiB preflight threshold; launch NOT RUN, no RPT. [Preflight manifest](../configs/grm/zone80-v04-owned-ice.world-runtime-preflight.review.json). No production authorization.

## 30.11.2026 — actual own-world menu probe

38/39 config, 35/35 own clutter, 0/33 terrain samples; active landscape not confirmed. Normal own cleanup and parallel client coexistence PASS. [Attempt manifest](../configs/grm/zone80-v04-owned-ice.world-runtime-attempt.review.json). Guarded next probe prepared; no new run or production authorization.

## 30.11.2026 — actual own-world mission runtime

[Actual native mission evidence](map/GRM_CONFIG_PREFLIGHT_V04.md): 39/39 config, 33/33 terrain points (11 materials, 3 ice), exact 50m and 2048m size, normal native autotest exit0. [Manifest](../configs/grm/zone80-v04-owned-ice.world-mission-runtime.review.json). Guarded menu retry timeout preserved. Visual clutter, slope sliding and entitlement not proven; production generation forbidden. User authorized integration of PR57 review foundation and focus S04_03.

## 01.12.2026 — D12 Native Water (reported local evidence)

- **PASS copy:** separate `Zone80NativeWater03`; 989 source files, accepted PBO and height grid independently copied and verified by SHA256; original unchanged.
- **PASS numerical candidate:** 16,777,216 nodes; global shift -102 m, local pilot shift -9.30236 m with 1 km falloff. 14,560 negative nodes (5.824 km² node-area estimate), none outside conservatively eroded admitted polygons; 13 negative pilot nodes; pilot depth 0.4499964 m. Candidate SHA256 `58bbdc203aa9d19fb388b390ef8737b478d486465b4b625f1bd2c7d85faf1bae`. Triangle clearance check assumes zero water plane, not runtime proof.
- **PARTIAL / blockers:** four negative world-edge nodes, 66 adjacent edges with slope delta >10 percentage points, maximum 23.965 percentage points; dry guard 25,670 nodes, maximum raise 5.645 m. Tide/wave reserve not verified; full watershed adaptation not implemented. No candidate WRP/PBO or runtime test. Existing map remains last-good. Local `result.json` and `baseline-manifest.json`.

## 01.12.2026 — D12 native GRM port (reported local evidence)

- **PASS core:** pinned GRM patch `tools/grm/patches/zone80-native-sea-profile02.patch`, SHA256 `67a400c11833554ff89804190d006de4bbcc890a68ac35e3190205c66823e4ed`. Opt-in C# `ElevationBuilder` invokes `NativeSeaElevationProcessor`; `NativeSeaProfile` config, original geographic grids preserved, native polygon clearance, positive world edge, dry-raise smoothing. 9/9 regression tests PASS; compiled net11 locally; original csproj restored. Existing default mode unchanged. Patch verified exact on GitHub.
- **PASS bounded numerical review:** already-solved baseline copy, native 189 lake + 24 river area polygons, one pilot swamp; 16,777,216 nodes, 13,586 negative, zero outside certified polygons, zero at world edge, minimum edge +0.25m, pilot -0.44999695m, total elapsed 29.8s. Candidate SHA256 `1c886d7610a5492b200cd5ceeb13764624a4e1f8f72d48d39b7a0077aa8c22e2`. Local `Zone80NativeWater03/NativeCoreReview02/result.json` SHA256 `1e9ac282078b1b91e8a666631bbb8890625ca1e8b8662db5a41fa5f122fe6895`. Main PBO and P WRP pins unchanged.
- **PARTIAL / blockers:** full native watercourse build failed in preexisting `TerrainPath.KeepOrientation` (Unsupported edge case); 541 linear waterway way tags excluded only in separate area-only rerun, not accepted as production. 33 adjacent/diagonal edges exceed 10 percentage points, max 12.64pp; 66,788 dry nodes raised, max 5.645m. Positive guard configured for zero maximum sea level, actual tide/wave reserve not verified. Native core patch includes Arma3 pond suppression but Arma3 layer not compiled; actual Worker migration/cache and end-to-end rendering not tested. No WRP/PBO/runtime. No production release or new geography acquisition.

## 02.12.2026 — D12 native sea runtime (reported local evidence; started 01.12)

- **PASS isolated build:** `Zone80NativeWater03/Build01` uses pinned C# area-only candidate height grid (no additional external elevation calculation); exact baseline row orientation 0; editable WRP SHA256 `dfa4c8491adb9c2754fea5f310b8c39b2ab60c3d9c77bedc25ff12b47ef92281`, no pond objects. Binarize exit0 after 256.24s, 73 inherited No entry warnings. Native WRP readback 16,777,216 heights exact, 1,048,576 material cells exact, zero objects. PBO 982 entries readback exact, 134,512,917 bytes, SHA256 `ed54411c14576fbb5792db48286d203012bec5a779e72112670f01fa02340dc3`. Only height WRP and config (MaxTide=0, MaxWave=0) changed from baseline package. P source and shared config unchanged.
- **PASS native engine water/oxygen:** Runtime01 PID3764 exit0, elapsed74.21s, no selected diagnostic errors; engine `getTerrainInfo` sea level0, MaxTide0 MaxWave0, worldSize81920. Dry terrain +1.77431m surfaceIsWater false; shallow -0.449997m and deep -2.34303m surfaceIsWater true. Shallow stand oxygen1, prone head bone -0.161837/-0.156886m, isAbleToBreathe false, oxygen0.954125 after4s,0.891487 after9s (underwater flag false despite native oxygen depletion). Deep water swim states, oxygen0.815025 at3s, later recovery1 while able to breathe; final dry oxygen1. No custom oxygen/damage scripts; PBO unchanged. Visual rendering, walking speed, mud audio and prolonged swimming not verified. Native water recognition and oxygen gate proven for candidate, not full-map acceptance.
- **PARTIAL:** area-only candidate excluded 541 linear waterway way tags due upstream KeepOrientation error; 33 slope edges remain. No full revised GRM renderer/Worker pipeline, no placement, no merge or release promotion. Candidate PBO isolated with same world identity, never load together with original PBO.

## 02.12.2026 — D12 native swamp movement/visual review (reported local evidence)

- **PASS bounded offline mission:** `Zone80NativeWater03/RuntimeVisual04/result.json`, PID14316 exit0, elapsed76.27s, zero matched errors, isolated original candidate PBO unchanged. Same local AI walking route 8s with coefficient disabled/enabled: 11.0064m vs 5.80382m (47.27% reduction), wet sample duration7.6s in both, mean active coefficient0.517893. Eight positive sound IDs and eight splash requests, dry restoration `[1,0]`. No custom breath/damage/sinking; controller allows native shallow-water standing/crouching and excludes swimming. Mission-specific polygon normalized to 3D for `inPolygon`; no map changes or production integration.
- **PASS visual capture:** verified shared WGC manifest 6/6; four distinct 1026x800 PNGs STAND/PRONE/BASE/MUD. Standing, prone, movement images actually inspected: shallow native reflective water between grassy patches, standing/prone character visibly immersed; water too blue/clear for intended muddy swamp appearance. Not a complete shoreline survey or particle visibility assertion. Sound calls succeeded; actual listening quality not assessed.
- **Historical failed attempts:** Visual02 incorrect regex captured non-scene markers; own client normally closed, output rejected. Visual03 `inPolygon` 2D-coordinate error and WGC title argument invalid, exit0 but no valid movement/capture. Corrected Visual04 passed, no ongoing process. No new WRP/PBO build, no P edits, no release. Full native watercourse/Worker and multiplayer player controller gates remain.

## 02.12.2026 — D12 native river topology and bank correction (reported local evidence)

- **PASS orientation:** `TerrainPath.KeepOrientation` now recovers direction when both endpoints were created by clipping, using original directed segments and 0.025m tolerance; ambiguous unmatched fragments fail. Added forward/reverse intersection and subtraction tests. 23/23 tests passed. All previously admitted 541 linear waterway roots processed, 507 native paths. The old combined merge produced invalid self-intersection (~31.05 km²) and reduced wet nodes to 256; this candidate was rejected.
- **PASS split geometry:** native sea mode builds tagged water areas independently from narrow line corridors, subtracts existing lake/tagged area/road priorities, validates both lists; invalid geometry fails. NativeCoreReview04 on copied solved grid: 189 lake contours, 376 river polygons, 507 paths, invalid0, 13567 submerged nodes, outside0, world edge0, pilot -0.44999695m. Earlier area-only review is superseded for native river geometry, not runtime. Cumulative patch03 SHA256 `f87136f92d176df1460724ddfcd93a92fa7de8037dab1aa7942785622943bc36`.
- **PASS bank correction:** patch04 `tools/grm/patches/zone80-native-sea-profile04.patch` SHA256 `eab85f7f6c61f22c3010c389657490fd147c1443618170ebb1f25464dcb9f3f3`, core SHA256 `7f170050140697d78511e7758afea22c8aedf49d249286c53a488fe49ec71214`; 24/24 tests. Raise-only 8-neighbor correction with local shift gradient budget, reports affected wet vertices and dried nodes. NativeCoreReview05 (previously solved grid) 16,777,216 nodes, 189 lake contours, 371 valid river polygons, 507 paths, 13581 submerged, outside0, world-edge0, slope changes >10pp 0, maximum7.000001pp, 69 certified wet vertices raised max1.1283356m, zero dried by bank smoothing, pilot depth0.44999695m. Candidate SHA256 `de414679283713e684bef74c2dfa4436d1e2d1e1c0f74453b1835388dbfad96f`. Baseline unchanged. Patch verified exact on GitHub.
- **PARTIAL:** only previously admitted source geometry, not complete OSM water/wetland coverage; 20m mesh excludes narrow corridors under strict certificate; local datum correction only one pilot wetland. Native merge geometry counts varied between runs (366–378 river polygons); deterministic replay pending. Full pipeline from original GM grid, Worker activation/cache, Arma3 compilation and new runtime not yet certified for patch04. Preserve tested Build01/RuntimeVisual04, no promotion.

- **PASS full scoped elevation pipeline, patch03:** `NativePipelineReview02/result.json`, actual pinned original GM grid and native LakesBuilder, WatercoursesBuilder, ElevationWithLakesBuilder, ElevationBuilder; all 541 previously admitted linear roots, 507 paths, 189 lake polygons, 366 valid river polygons, 107 stage1 water contours, 16,777,216 heights. Elapsed270.44s exit0, original unchanged. 13567 submerged, outside0, edge0, invalid0, pilot depth0.44999695m. SHA256 `7f83d9b415f2cb4b8c0301d1daa0dcab518fa67bf0349fad7cd3e9d3d9d5e78c`. First attempt lacked MathNet.Numerics 4.15.0, explicit reference and load preflight corrected it. Final processor patch03 still 33 slope edges >10pp; separate patch04 solved-grid review eliminated those. Entire raw-to-final chain has 38387 adjacent edges >10pp relative to original (includes native excavation; further review). Patch04 full chain, multi-waterbody local shifts, determinism, Worker, rendering and game test not yet proven. No new PBO/WRP or production change.

## 02.12.2026 — D12 automatic multi-waterbody datum (reported local evidence)

- **PASS core tests:** cumulative patch05 adds opt-in AutomaticDatum, bounded non-additive lower/upper cone field (3% datum gradient, 30m max shift, 0.8m fictional river target depth), stable polygon sort after parallel subtraction, per-contour/river target and final-wet audit. 26/26 targeted tests. Geometry two repeats exact SHA256 `5ef1761aaa52a3e1109604b702b60bcc0e110b330d16ae0b85481ea09548cc3b`. Existing civil OSM strict water roots plus explicit swamp/marsh with conservative closure admission, no new acquisition. 188 lake polygons, 161 wetlands, 507 paths, 352 river polygons, 22 explicitly tagged river areas, 317 stage1 basin contours. Exact patch05 SHA256 `e2754a89d31ad5c4a7321dbed381455787d4401a8a7c9a597f04cc4919a9b82b`.
- **PARTIAL full native elevation pipeline:** `NativeMultiReview01/result.json` SHA256 `b975d5cc37ff954eaa9c5a627cb14045aab781856a7ba65790cdb36680143f61`, 702.6155s exit0, original pinned GM grid unchanged. 16,777,216 nodes, 59150 negative (~23.66 km² node-area estimate), outside0/edge0, 0 final-offset slope edges >10pp (max9.990002pp), 221/317 generated basin contours and 9/22 mapped river areas with wet target nodes; 502 rejected shift nodes, 9056 conflicting datum seeds, 3 bank-dried nodes, max depth3.25087m. InvalidPolygons=1, skipped by conservative admission; no acceptance. Whole raw-to-final comparison 40011 adjacent edges >10pp including native excavation. Candidate SHA256 `c48aab53377ecbc87156dc42976af3afac05011f6d5c61d89fc81a7058e920d4`.
- **PASS bounded optimization test:** cumulative patch06 `tools/grm/patches/zone80-native-sea-profile06.patch` SHA256 `ade951a55397a12001707303888a0eaa76b709a2c1c2dc96b4955e5dc37b6a88`, core DLL SHA256 `2bcb302f6ca0e0ab10db8735b3b5e5700e7ada940f4e75902af34a7899d59157`. Scanline interior and exact segment-distance clearance, no reduction of safety margin. 27/27 regression tests; full grid direct native final processor on native stage1 heights (without stage2 river solving) 9.837s field, 28.791s total, 60098 negative, outside0, edge0, final-offset slope >10pp zero, invalid1. `NativeMultiRasterReview01/result.json` SHA256 `701dc20cb25bfdd9d4ebaf1fe8848bf1c35849f6a5ffdbEA1839347be5b7adee`, candidate SHA256 `418ccfdf0882b3e3a9ba498b5af8a100f8bd0351233bc170c4385eba40763bb0`. Old direct diagnostic PID5432 cancelled after exact identity check; full patch05 run finished normally before cancellation check. Timing is not a full pipeline speedup comparison; full patch06 rerun pending.
- **PARTIAL Worker/acceptance:** semantic profile and cache contract stored in tools/grm/profiles. Old Worker can preseed ElevationData and native Elevation.ddc lacks audit persistence; actual integration not implemented. Narrow 4/10m channels below 20m mesh resolution remain excluded by strict certificate. Conflicts/coverage and invalid geometry require repair before new WRP. Original installed WRP and original/tested native-water PBO hashes unchanged. No new build, runtime, merge or promotion.

## 02.12.2026 — D12 native wetland topology repair (local measured evidence)

- **PASS bounded repair:** actual native admission produced one invalid wetland, RingSelfIntersection, area 6,038,876.77 m2, shell 146 vertices, one hole. Buffer(0) single valid polygon with exact area; independent parity and clearance comparison at 20m grid added/lost 0/0 nodes. Patch07 repairs only reviewed self-touch geometry in AutomaticDatum mode, requires identical area/bounds/grid footprint and fails closed on other invalidity. Native builder records repair count. Cumulative patch SHA256 `52b85183de09d861baf08a7cb071d11f286d2ae79153835740b72a2abf4ec91a`, core `466f9df2594f53dbfa0a57e7951c9747041b30aab5cb4c5b4caf5b9d14d089c5`; separate source copy, local .NET11 target override. 28 selected regression tests PASS; dedicated topology tests 3/3 PASS. First test invocation failed due copied net10 project references; retargeted isolated test projects to installed net11, no production framework change.
- **PASS direct stage1 + native final processor:** `NativeWetlandNative07Review01/result.json`, SHA256 `7d16c7631d817d54c43e7736bdcd1f788e1c8eea82802cb716d5f5a2f8ff0727`, 29.88s exit0. 16,777,216 nodes, 60,492 submerged vs 60,098 patch06 direct baseline, invalid0/outside0/edge0/final-offset slope >10pp zero, 224/317 basins and 11/22 mapped river areas wet. Candidate SHA256 `218af60213bfca15d0fc5cf7dee4b6048436eff2b2a83d17996600404a668267` identical to separate explicit repair harness. Original GM grid unchanged and Build01 native-water PBO SHA256 `ed54411c14576fbb5792db48286d203012bec5a779e72112670f01fa02340dc3` unchanged.
- **PARTIAL:** 2036 conflicting datum seeds, 502 rejected shift nodes, 3301 raw-to-final adjacent slope changes >10pp; separate full stage2 river solve, repeat geometry/Worker cache audit/renderer/runtime not tested for patch07. Preserve last-good. No P: edits, new WRP/PBO, merge or promotion.
## 02.12.2026 — D12 native datum and coverage classification

- **PASS audit-only patch08:** cumulative patch SHA256 `12347930b71b9c6dac4ac5fa2f54ed3683d8f2a6aafe79f12ebb67a463b2f128`, tested core `2e3f37cb39a6f659ecd6ccabf6551a7b116396e558be822968fe2812f7d5d713`, 31/31 selected tests PASS. New per-region counters separate interior/certified/rejected high/low/nonfinite targets and actual dry/wet depth errors; unique inconsistent overlap counter; separate per-source-polygon coverage uses own triangle certificate instead of borrowed union admission. Actual audit conservation checks pass. No numerical solver, cap, target-depth or slope changes.
- **PASS full-grid direct stage1 + final processor diagnostic:** `NativeDatumAudit08Review01/result.json` SHA256 `766952b265efabbda20a96dba6d4b24473240f9ed62205f9028cd69a008998f2`, 31.03s exit0, identical patch07 candidate SHA `218af60213bfca15d0fc5cf7dee4b6048436eff2b2a83d17996600404a668267`. 60,492 submerged, invalid0/outside0/edge0, zero final-offset slope edges >10pp. 2036 envelope conflict seeds but zero inconsistent same-node overlaps; 648 river target deviations >5cm split 523 wet and 125 dry before bank guard. 502 rejected shifts all above cap, nine basin contours. Of 317 basin contours: 83 without certified nodes, 9 all targets rejected, 1 dry with targets, 224 wet. Of 22 tagged river areas 11 wet by union admission targets, but only 9 wet by own-polygon clearance. Own polygon coverage: lake 37 wet/2 certified dry/149 no certificate; wetlands 54/33/74; river polygons 9/0/343; tagged river 9/0/13. Counts are polygon-level and may overlap, not disjoint features. Original GM and tested Build01 PBO unchanged.
- **PARTIAL:** no full stage2 solve, no actual conflict correction beyond classification; 3301 raw-to-final adjacent slope changes >10pp remain. No new WRP/PBO/runtime or Worker activation. Existing 30m cap and safety/gradient unchanged. Next full optimized chain with stage-wise deformation and repeat, separate narrow water representation review.
## 02.12.2026 — D12 bounded full-chain diagnostic and wetland rendering contract

- Owner accepted Q3 imagery visually. Q3 satellite PBO SHA256 1d13a36de4da373eaa1c6af7fac4507958cf072198cd55e4ff98b574b9190105 and prior water PBO ed54411c14576fbb5792db48286d203012bec5a779e72112670f01fa02340dc3 independently unchanged.
- **PASS stage1 checkpoint:** patch08 native geometry and 317 contours; 35,487 changed nodes, 1,732 adjacent edges >10pp, max 36.562805pp. Stage1 SHA256 c6dfd22bfd8cc6c9d1c7b03a36014fca7791780ddd73c42723b443a16a77e113; QC JSON d95cc662ad2e952746fc1c5bcb728fe9714fdcb10ac518bbc954d2e14dfd5dad. Original GM grid unchanged.
- **PARTIAL / timed out:** stage2 constraint setup succeeded; SolveAndApplyOnGrid exceeded 180s, own child stopped at 181.24s; no final grid/repeat. Wrapper exit0 not solver PASS. Initial build missing BuildContextMock.cs fixed; two inherited logging reference warnings. No production code change. Next instrument phases, optimize and test repeat/deformation.
- Review-only [wetland rendering contract](map/D12_WETLAND_SURFACE_CONTRACT.md): real stock mud/marsh and reed/willow candidates, explicit gaps in v04. Dependency, mask, placement/runtime pending. Preserve last-good, no promotion.

## 02.12.2026 — D12 patch09 directed wave solver and full-chain repeat

- **PASS phase diagnosis:** patch08 on pinned water-only geometry, 269,257 constraint nodes; Solve did not finish in bounded 75s total diagnostic (stopped own child at 76.60s). Smooth/Apply not reached. Prior 180s bounded full run also stopped. No live diagnostic child remains.
- **PASS patch09:** reverse dependency graph with sorted ready waves, same node Solve/GiveUp operations and insertion-order fallback for cycles; reject fast path before mutation for SameThan groups or unsolved outside graph dependencies. Native AutomaticDatum opt-in only, stable row/column order of soft updates, stock fallback for equality groups; no change to depth/cap/datum/safety bounds. 37/37 selected tests, including 4 stock-equivalent generated graph cases (duplicates, pinned nodes, cycles, self-dependency), equal-height fallback and small-grid exact repeat. Two inherited MSBuild logging warnings; local net11 target override excluded from patch. Cumulative patch SHA256 9ba5af3d07005cb5cc8c12888e15c28d764c4f4aea4ea5035ee74841cf7dec62; core SHA256 e68008c73c8fac1321562e494989160c64466ca083759cb9f00f20112b205567.
- **PASS full native water-only chain:** NativeOptimized09Review01 and NativeOptimized09Repeat01 (standard ElevationBuilder.Build) elapsed 44.92/44.80s, exact final height SHA256 c237c902a2665e843fc62e8d179f80a58cf51d3f2c353e696fba342f3870bc59 and equal audit. Solve 0.649s, Smooth 0.00048s, Apply 12.364s. Diagnostic calls split for snapshots; repeat uses standard native builder in test context with empty roads/railways. No production Worker/cache validation. Wrapper exit0 and result/independent readback validated; child exit unavailable in receipt. No claim exact equality to historical nondeterministic full chain.
- **PASS safety counters:** 16,777,216 nodes, 59,481 submerged, invalid0/outside0/edge0, 0 final-offset slope edges >10pp. 221/317 basin contours and 11/22 tagged river areas wet by union admission. Own polygon coverage unchanged from patch08 direct: lake 37/188, wetland 54/161, river polygon 9/352, tagged river 9/22; counts may overlap. 9,061 envelope conflicting seeds, 4,499 river target deviations, 502 high shift rejected. These are unresolved, not a coverage PASS.
- **PARTIAL terrain quality:** independent stage-qc.json SHA256 734998a3f985d97473f9a82b0d870963107e6601fdb10f40a61c5c7ee125890f. Edges with adjacent slope change >10pp: raw->stage1 1,732; stage1->stage2 36,621; stage2->final 0; raw->final 40,029 (counts not additive). Max stage2 slope change 83.46pp; stage2 delta -17.69/+12.35m. Stage1 SHA256 c6dfd22bfd8cc6c9d1c7b03a36014fca7791780ddd73c42723b443a16a77e113, stage2 ba811af605b6bac62ca87a662276b023b41c90cb349b25dae8dfce96d0d3c153. Next isolate protected lake/river constraint deformation and preserve admitted geography, investigate narrow features separately; do not silently widen mask or change caps. Original GM grid and both prior PBO hashes unchanged. No new WRP/PBO, P: writes, merge or promotion.

## 02.12.2026 — D12 owner-authorized hydrology Q3 integration review

- Owner authorized isolated game integration; no production promotion. Pinned patch09 candidate and repeat SHA256 c237c902a2665e843fc62e8d179f80a58cf51d3f2c353e696fba342f3870bc59. Same depth-grid hash in native wetland mask receipt. Native mask compile PASS 324 tiles, max 6 materials, 142 marsh/227 mud tiles. Compatibility mask SHA256 3e6963d591b458019f1bb8d4e43503bdb5ad6fe934d617ee9e3450d8b04f51f7; 4,488 marsh pixels replaced by mud in two overflowing tiles, raw mask retained. No geometry change. Asset intake PR61 reviewed; not merged/placed.
- **PASS source and native Binarize:** original editable WRP material names/indices retained, unique orientation 0, all 16,777,216 heights read back, 59,481 negative nodes. Editable SHA256 cc17318b37c0c80b197938c99f1b0f179a7304f0d7b23903f1244b6a7d4dd2d0. Isolated D: virtual root with stock dependency junctions, local bin config copy; native Binarize exit0, 212.64s, 72,697,914-byte OPRW, 73 inherited No entry warnings, checked shared and installed source hashes preserved. No P: writes requested.
- **PASS package:** 144 changed mask PAA via ImageToPAA; 142 changed RVMAT via CfgConvert, 182 unchanged binary RVMAT reused. First pack gate caught text-vs-binary comparison; corrected conversion, no second Binarize. Verified all binary texture references and actual file leaves; 287 changed PBO entries (WRP + 144 masks + 142 materials), 695 unchanged, all 326 accepted satellite/overview PAA bytes identical. Native OPRW readback exact heights and all 1,048,576 material-index cells. All 982 PBO entries verified. Zero placed objects.
- Isolated package local D:/Zone80/Production/WorldGIS_20261130/WorldAssembly01/Zone80HydrologyQ3Review01/Build01/@Zone80/addons/zone80.pbo, 135,996,303 bytes, SHA256 964aeae4105bd5700c3694e4927334e7d07e60696a2543e48e4b46cb317baf6e. Both prior PBO hashes unchanged. Four local inspection sites prepared: newly wet deep area, new shallow wetland, exposed marsh, dry mapped water area. Runtime NOT RUN. Existing source height quality and incomplete feature coverage remain PARTIAL; steep natural banks not automatically defects. Worker/cache migration, effective clutter, vegetation placement and narrow-feature treatment remain open. No merge or promotion.
