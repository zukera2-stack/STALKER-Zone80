# AGENT_START — STALKER-Zone80
Актуализация 29.11.2026. Единственная точка входа; не журнал истории.

## Сначала прочитать
0. **[PROJECT_DECISIONS.md](docs/PROJECT_DECISIONS.md)** — обязательные действующие решения владельца. Не возвращаться к отвергнутым профилям; перед запуском сверить версию/SHA/статус конфигурации.
1. [AGENTS.md](AGENTS.md) — обязательные правила и границы.
2. [PROJECT_CONTROL](docs/PROJECT_CONTROL.md) — порядок работы и маршрутизация документов.
3. [PROJECT_STATE.yaml](docs/PROJECT_STATE.yaml) — актуальный снимок, прежде всего current_package; исторические поля не являются заданием.
4. [Issue #42](https://github.com/zukera2-stack/STALKER-Zone80/issues/42) — действующее задание и последнее явное решение владельца; основная база main (PR #52 merged); новый пакет — короткая ветка от актуального main, один PR. Старые feature-ветки не продолжать. Проверить фактический HEAD/локальный status, не обновлять грязный checkout автоматически.
5. [Автономный скилл](.cursor/skills/zone80-luna-autonomous/SKILL.md) и только профильные документы, нужные конкретной операции.

6. [База знаний по инструментам](docs/TOOL_KNOWLEDGE.md) — проверенные маршруты GM/GRM/TB/Buldozer/Arma, вместо повторных исследований; Library: `/Арма/STALKER-Zone80/06_База_знаний_инструменты/ZONE80_TOOL_KNOWLEDGE.md`. При недоступности Library использовать GitHub-зеркало.

**D11 — хранение и передача:** [AI_WORKSPACE](docs/AI_WORKSPACE.md), [LIBRARY_INDEX](docs/LIBRARY_INDEX.md). GitHub main и верх Issue #42 — актуальные задания; Library только справка/snapshots, локальный ПК — производство. Не зависеть от отменённого канала.

## Работа сейчас
**Текущая задача — только current_package и верхняя актуальная секция Issue #42.** Не исполнять Next/Current из исторических отчётов. [Полный аудит](docs/audits/PROJECT_AUDIT_20261129.md) — статическое доказательство ревизии.

**Native-first фактический результат: [штатный GRM IdMapRender/SatMapRender](docs/automation/S04_03_STOCK_NATIVE_RENDER.md).** modern_run.py в существующем WorkerV03R1 — измеренный baseline на v03, не запуск production v04. Реальная маска S04_03 1024²/10м, 1048576 opaque, 5 native colors, 24 штатных builders по одному вызову, исходные GM высоты и спутник побайтно прежние. Native manual и автоматический Worker outputs exact; Job Object и repeat SKIP PASS. Вход — только проверенный природный набор OSM в памяти; Default штатный, не доказательство географической полноты. Полный игровой тайл, реальная генерация объектов и runtime NOT RUN. Прежняя самодельная маска REVIEW_ONLY, не требовать и не запускать. [Ревизия скриптов](docs/automation/ZONE80_WORKER_SCRIPT_AUDIT.md), готовые конфиги использовать, не дублировать GRM.

**Следующий крупный пакет (D01/D02):** вернуться к уже созданному [A3-first v04](docs/map/GRM_CONFIG_PREFLIGHT_V04.md) (CAWorld/A3_Map_Data), найти или воспроизвести точный кандидат существующим builder, затем закрыть только оставшиеся vanilla-only ice/stock runtime gates. Не устанавливать сторонние моды и не повторять поиск базового мира. Прежний native render на v03 — доказательство технологии, не целевой профиль. Подключать дальнейшие штатные слои только после сверки конфигурации. Не передавать сырой карантинный PBF в генератор; не моделировать чувствительную инфраструктуру. Не запускать stock gentb вслепую. Никаких других тайлов, P: writes, real placement, WRP/PBO, merge или Stage promotion без разрешения. Полный native TB export/Mapframe/visual остаётся pending.

**Уже готово, не повторять:** [географическая основа](docs/map/S04_03_PRODUCTION_HEIGHT.md), [спутник 2021](docs/map/S04_03_SATELLITE.md), [TB staging](docs/map/S04_03_SATELLITE_NATIVE.md), [Worker](docs/automation/S04_03_PRODUCTION_WORKER.md), [источники и очередь](docs/automation/S04_03_WORKER_SOURCE_QUEUE.md), [GM нарезка](docs/automation/S04_03_STAGE1_GEODATA.md), [точный native asset catalog](docs/automation/S04_03_STAGE2_ASSETS.md) (163 model refs, 16 usages, 27 generators registered, 201/203 loose files, два ZPB hash match), [современный OSM](docs/automation/S04_03_MODERN_OSM.md) получен. Исторический 2021 inbox больше не требуется, старые receipt messages — история. [Утверждённый шестиблочный план](docs/automation/ZONE80_CONVEYOR_PLAN.md); Stage001 PARTIAL, S04_03 единственный допущенный тайл.

## Не повторять
G1 новый owner-approved Copernicus GLO-30 Public 2021 pilot: GM native source download/export + 4096 valid/0 NoData, F32, пять source controls PASS; [отчёт](docs/map/P01_COPDEM_PILOT.md). Terrain-only TB COPDEM_PILOT: импорт, сохранение, повторное открытие и WGC PASS; свой редактор закрыт. Исторический пилот сохранён; теперь рабочий вход — S04_03, не повторять пилот. Старый SRTM diagnostic остаётся историей, его provenance pending; не повторять. G2: первый реальный EOX 2016 diagnostic GM export и geometry/alpha QC PASS (см. G2 report); production source/rights/detail/coverage и GRM alignment ещё pending. Не повторять тот же экспорт без причины. TBGEN0004 свежий экспорт 4563 объектов PASS; Buldozer center visual PASS; native Shapes export PASS (2 линии/20 вершин, Δ max 6.551 мкм, strict CRS/DBF acceptance PARTIAL); точная высота шаблонов и fresh recovery ещё open. Ссылки и границы доказательства — PROJECT_STATE и ledger.

## Работать до результата
Один крупный функциональный пакет, самостоятельные исправления в рамках допуска и бюджета, независимый QC, продолжение незаблокированных ветвей. При завершении — один отчёт Issue #42, обновить current_package и ledger. Никаких обещаний фонового выполнения. Без разрешения bulk acquisition, real placement, WRP/PBO, merge или Stage promotion не запускать. 

[Историческая длинная версия точки входа](https://github.com/zukera2-stack/STALKER-Zone80/blob/d5bd547c2bc6fe8802dc0bac3302d9a2c52c074b/AGENT_START.md) — полный индекс прежних checkpoint, НЕ очередное задание.
