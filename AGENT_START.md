# AGENT_START — STALKER-Zone80
Актуализация 29.11.2026. Единственная точка входа; не журнал истории.

## Сначала прочитать
1. [AGENTS.md](AGENTS.md) — обязательные правила и границы.
2. [PROJECT_CONTROL](docs/PROJECT_CONTROL.md) — порядок работы и маршрутизация документов.
3. [PROJECT_STATE.yaml](docs/PROJECT_STATE.yaml) — актуальный снимок, прежде всего current_package; исторические поля не являются заданием.
4. [Issue #42](https://github.com/zukera2-stack/STALKER-Zone80/issues/42) — действующее задание и последнее явное решение владельца; рабочая ветка feat/grm-auto01-native-windows, Draft PR #52. Проверить фактический HEAD/локальный status, не обновлять грязный checkout автоматически.
5. [Автономный скилл](.cursor/skills/zone80-luna-autonomous/SKILL.md) и только профильные документы, нужные конкретной операции.

6. [База знаний по инструментам](docs/TOOL_KNOWLEDGE.md) — проверенные маршруты GM/GRM/TB/Buldozer/Arma, вместо повторных исследований; Library: `/Арма/STALKER-Zone80/06_База_знаний_инструменты/ZONE80_TOOL_KNOWLEDGE.md`. При недоступности Library использовать GitHub-зеркало.

## Работа сейчас
**Приоритет владельца: конвейер, не повторная отработка инструментов.** [Production Worker v03R1](docs/automation/S04_03_PRODUCTION_WORKER.md) реально выполнил одной командой два нативных GRM задания S04_03 и собрал 14-файловый handoff; повторный запуск SKIP, стоп до запуска проверен. Использовать эту версию существующего Worker, подключать следующие реальные слои и TB mapframe как стадии. GM/TB результаты переиспользованы; полный цикл и очередь 64 тайлов ещё не готовы. OSM 2021 остаётся блокером. Не запускать повторные уже принятые GIS операции и не создавать новый планировщик.

Stage001 PARTIAL. Владелец утвердил географическую основу и первый производственный тайл S04_03. [Высотный пакет S04_03](docs/map/S04_03_PRODUCTION_HEIGHT.md) уже получен и проверен; реальный слой уже импортирован и сохранён в отдельном staging TB S04_03; GRM native height readback 262144/262144 и слой горизонталей готовы; [блок спутника и векторов](docs/map/S04_03_GRM_SOURCE_BLOCK.md). Владелец утвердил архив 2021 и Sentinel-2 10 м. [Спутниковая основа S04_03](docs/map/S04_03_SATELLITE.md) фактически получена, core/halo QC PASS, небольшая дымка в СВ части — финальная чистота PARTIAL. [Нативная интеграция спутника](docs/map/S04_03_SATELLITE_NATIVE.md): GRM full 1024² PASS; TB RGB24 импортирован и сохранён вместе с рельефом (префикс был случайным вводом владельца); рабочая копия TBProject_RGB24, редактор закрыт. Визуализация спутника и Mapframe ещё не приняты. OSM ohsome требует ключ. Без повторного получения высот или снимка. Не возвращаться к общим диагностическим полигонам. Независимые T01 остатки только если необходимы для производства. [План P01–P07](docs/automation/ZONE80_MAP_PRODUCTION_ROADMAP.md). Приоритет — карта, а не диагностика ради диагностики. Использовать уже существующий Worker/CC03–05R, GM26.2, GRM и stable Terrain Builder. Не требовать «продолжай» между штатными шагами. Источник разрешённого объёма — Issue и явные решения владельца, не этот краткий план.

## Не повторять
G1 новый owner-approved Copernicus GLO-30 Public 2021 pilot: GM native source download/export + 4096 valid/0 NoData, F32, пять source controls PASS; [отчёт](docs/map/P01_COPDEM_PILOT.md). Terrain-only TB COPDEM_PILOT: импорт, сохранение, повторное открытие и WGC PASS; свой редактор закрыт. Исторический пилот сохранён; теперь рабочий вход — S04_03, не повторять пилот. Старый SRTM diagnostic остаётся историей, его provenance pending; не повторять. G2: первый реальный EOX 2016 diagnostic GM export и geometry/alpha QC PASS (см. G2 report); production source/rights/detail/coverage и GRM alignment ещё pending. Не повторять тот же экспорт без причины. TBGEN0004 свежий экспорт 4563 объектов PASS; Buldozer center visual PASS; native Shapes export PASS (2 линии/20 вершин, Δ max 6.551 мкм, strict CRS/DBF acceptance PARTIAL); точная высота шаблонов и fresh recovery ещё open. Ссылки и границы доказательства — PROJECT_STATE и ledger.

## Работать до результата
Один крупный функциональный пакет, самостоятельные исправления в рамках допуска и бюджета, независимый QC, продолжение незаблокированных ветвей. При завершении — один отчёт Issue #42, обновить current_package и ledger. Никаких обещаний фонового выполнения. Без разрешения bulk acquisition, real placement, WRP/PBO, merge или Stage promotion не запускать. 

[Историческая длинная версия точки входа](https://github.com/zukera2-stack/STALKER-Zone80/blob/d5bd547c2bc6fe8802dc0bac3302d9a2c52c074b/AGENT_START.md) — полный индекс прежних checkpoint, НЕ очередное задание.
