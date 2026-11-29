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
**Решение владельца: штатный GRM по готовым конфигам, Worker только управляет производством.** [Ревизия скриптов](docs/automation/ZONE80_WORKER_SCRIPT_AUDIT.md) выполнена, 19 Python + PS1, новый код не дублирует GRM. Единственный поддерживаемый локальный вход — `modern_run.py` напрямую в существующем WorkerV03R1: read-only readiness PASS, не запуск генерации. Старый `surface_run.py` — REVIEW_ONLY; его запуск фактически заблокирован exit2. Не требовать 100% ручной классификации, не заменять Default и штатные приоритеты GRM собственными алгоритмами. Исторические отчёты и артефакты сохранены, не являются заданием.

**Следующий крупный пакет:** native execution с существующими BuildersCatalog/BuildContext, renderer и layer generators, используя точный `Zone80_v03_EDITOR_ONLY.grma3a` как проверенную основу. Нужен минимальный мост проверенных локальных GM/OSM входов и решение известных dependency gates: две ice texture, BaseWorld/closure. Не запускать stock gentb вслепую: он сам обращается к OSM, готовит ресурсы и размещение. Допустимые операции ограничить, не использовать сырой карантинный PBF как игровой вход. Полный native IdMap/игровые слои NOT RUN. В рамках разрешения, no P: writes, real placement, other sectors, WRP/PBO, merge или Stage promotion.

**Уже готово, не повторять:** [географическая основа и первый тайл](docs/map/S04_03_PRODUCTION_HEIGHT.md), [спутник 2021](docs/map/S04_03_SATELLITE.md), [GM/GRM и TB staging](docs/map/S04_03_SATELLITE_NATIVE.md), [Worker](docs/automation/S04_03_PRODUCTION_WORKER.md), [источники и очередь](docs/automation/S04_03_WORKER_SOURCE_QUEUE.md), [GM нарезка](docs/automation/S04_03_STAGE1_GEODATA.md), [точный native asset catalog](docs/automation/S04_03_STAGE2_ASSETS.md) (163 model refs, 16 usages, 27 generators registered, 201/203 loose files, два ZPB hash match), [современный OSM](docs/automation/S04_03_MODERN_OSM.md) получен, исторический 2021 inbox больше не требуется. [Природная маска](docs/automation/S04_03_NATURAL_SURFACES.md) — исторический кандидат, не production prerequisite. TB Mapframe/visual и повторное открытие ещё не приняты. [Утверждённый шестиблочный план](docs/automation/ZONE80_CONVEYOR_PLAN.md); Stage001 PARTIAL, S04_03 единственный допущенный тайл. Не возобновлять устаревшие точки входа из предыдущих отчётов.

## Не повторять
G1 новый owner-approved Copernicus GLO-30 Public 2021 pilot: GM native source download/export + 4096 valid/0 NoData, F32, пять source controls PASS; [отчёт](docs/map/P01_COPDEM_PILOT.md). Terrain-only TB COPDEM_PILOT: импорт, сохранение, повторное открытие и WGC PASS; свой редактор закрыт. Исторический пилот сохранён; теперь рабочий вход — S04_03, не повторять пилот. Старый SRTM diagnostic остаётся историей, его provenance pending; не повторять. G2: первый реальный EOX 2016 diagnostic GM export и geometry/alpha QC PASS (см. G2 report); production source/rights/detail/coverage и GRM alignment ещё pending. Не повторять тот же экспорт без причины. TBGEN0004 свежий экспорт 4563 объектов PASS; Buldozer center visual PASS; native Shapes export PASS (2 линии/20 вершин, Δ max 6.551 мкм, strict CRS/DBF acceptance PARTIAL); точная высота шаблонов и fresh recovery ещё open. Ссылки и границы доказательства — PROJECT_STATE и ledger.

## Работать до результата
Один крупный функциональный пакет, самостоятельные исправления в рамках допуска и бюджета, независимый QC, продолжение незаблокированных ветвей. При завершении — один отчёт Issue #42, обновить current_package и ledger. Никаких обещаний фонового выполнения. Без разрешения bulk acquisition, real placement, WRP/PBO, merge или Stage promotion не запускать. 

[Историческая длинная версия точки входа](https://github.com/zukera2-stack/STALKER-Zone80/blob/d5bd547c2bc6fe8802dc0bac3302d9a2c52c074b/AGENT_START.md) — полный индекс прежних checkpoint, НЕ очередное задание.
