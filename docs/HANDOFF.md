# Agent handoff — один Issue → один результат → один аудит

**Действующие правила 29.11.2026:** [PROJECT_DECISIONS.md](PROJECT_DECISIONS.md) + [AGENT_START.md](../AGENT_START.md) + current_package. Current task upper Issue #42 and S04_03/v04. Old 1.92km example historical. ChatGPT can perform authorized local work via Zukera Desktop Commander; Cursor/Codex also allowed, access and scope separately verified. Исторические checkpoints ниже — справка, не задания.
**Владелец** разрешает действия, source/asset licensing, исторический канон и переход стадий. **ChatGPT** выдаёт в GitHub только конкретные координаты/тайл/приёмку и проверяет доказательства. **Cursor/Луна** действительно выполняет локальные операции на Windows и сдаёт воспроизводимое evidence. ChatGPT can use the explicitly authorized Zukera Desktop Commander for this Zone80 package; no automatic access assumed.

**Старт:** `AGENT_START.md` → `AGENTS.md` → [`PROJECT_CONTROL.md`](PROJECT_CONTROL.md) → [`PROJECT_STATE.yaml`](PROJECT_STATE.yaml) → **[Issue #42](https://github.com/zukera2-stack/STALKER-Zone80/issues/42)** → [`map/S04_03_PRODUCTION_HEIGHT.md`](map/S04_03_PRODUCTION_HEIGHT.md). Начинать с актуального main; отдельная короткая ветка для нового пакета. Issue #35 — эпик. `TASK_CURSOR_001.md` — исторический foundation, **не текущее поручение**.

## Cold-start acceptance (без предыдущего чата)

Новый агент получает только ссылку на репозиторий и AGENT_START. Не передавать ему ожидаемый ответ, старый чат или готовый план. Он самостоятельно читает цепочку, сверяет actual main/HEAD и верх Issue, извлекает current_package.next, допуск, критерии, последний подтверждённый checkpoint и точные пути/хеши входов. Выполняет только безопасный read-only preflight, проверяет существование builder/receipt, не запускает генерацию или native UI ради теста.

Отчёт: base SHA, Issue, task/decision IDs, current next, last-good proof, input availability and SHA, BLOCKED/NOT RUN gates, одно следующее действие, отсутствие изменений. При противоречии STOP конкретного действия. Отдельный проверяющий сопоставляет с actual GitHub и receipt. Fresh checkout + автоматический тест — T0, не независимый AI-agent behavioral PASS. Если отдельный агент недоступен, явно NOT RUN; не выдавать self-review за независимый. Не переносить разрешения между проектами.

## Наследование межпроектного контракта

D06: проверять обе фактические версии общего файла. [ZPB producer AGENT_START](https://github.com/zukera2-stack/STALKER-Pripyat-Buildings/blob/feat/zpb-prop-001/AGENT_START.md) и [producer contract](https://github.com/zukera2-stack/STALKER-Pripyat-Buildings/blob/feat/zpb-prop-001/docs/integration/ZONE80_ZPB_CONTRACT.md) после PR #17 — проверенный источник; сопоставлять с [контрактом карты](integration/ZONE80_ZPB_CONTRACT.md) по blob/SHA, не считать ZPB main полной производственной веткой. Проверить фактические ref/HEAD и нужный трек; при несовпадении STOP передачи, независимые ветви продолжаются. Базовый согласованный blob edf2d7e980b45091f74f7190980ddec7ff8e09e6. Это указатель на существующий контракт, не разрешение на размещение.

## Протокол назначения задачи

В каждой новой Issue/корректировке старой обязательно:
1. **Контекст:** одна цель, owner directive/ADR, точный базовый SHA/ref и связанный PR; явно указать, находится ли код в Draft, а не в `main`.
2. **Вход:** точный tile, bbox, EPSG/units, сетка, источник, snapshot/license, существующие файлы/hashes (либо явное `NOT PROVIDED`).
3. **Действия:** только разрешённые инструменты/настоящие команды; для высот **только локальный Global Mapper 26.2 Pro**; для зданий только отдельный GIS-инвентарь.
4. **Один измеримый результат:** имя/путь собственного выходного файла, формат, критерии полноты, точность координат, образцы, лог, exit, скриншот/хеш.
5. **Стоп-условия:** лицензия/NoData/CRS, несохранённый пользовательский TB проект, чужие процессы, отсутствие безопасной изоляции, системные привилегии — **STOP**, никаких незапрошенных обходов.
6. **Приёмка:** по [`REQUIREMENTS_MATRIX.md`](REQUIREMENTS_MATRIX.md), [`VERIFICATION_LEDGER.md`](VERIFICATION_LEDGER.md) и [`GO_NOGO.md`](GO_NOGO.md); без auto-merge и самовольного Stage GO.

## После выполнения

D11: [AI_WORKSPACE](AI_WORKSPACE.md) — локальные evidence с manifest/SHA256; передавать только через явно разрешённый доступный канал, Library для разрешённых snapshots. Не блокировать задачу из-за передачи, не публиковать raw данные.

Локальная Луна добавляет комментарий к **той же Issue** со ссылкой на Draft PR/commit/отчёт:
- `UTC time; Windows context; actual GM/TB version; exact executed commands`, а не примерные команды;
- `source/license/date/size; file SHA256; geometry/NoData`; источник `Copernicus DSM` не равен bare-earth/1986;
- каждый Gate **`PASS/PARTIAL/BLOCKED/FAIL/NOT RUN`** отдельно — **CI**, **GM**, **GIS heightmap**, **TB**, **Arma**;
- где фактические логи/артефакты и что **НЕ** выполнялось. Исходные GIS/OSM/P3D/PBO/приватные пути не публиковать;
- при ошибке — конкретный первый безопасный STOP и **один** минимальный следующий шаг, не повторять SOAK или массовые тесты автоматически.

ChatGPT сопоставляет с отчётом и SHA, обновляет `PROJECT_STATE.yaml`, `VERIFICATION_LEDGER.md` и `REQUIREMENTS_MATRIX.md` **только если есть новый реальный факт**. Приёмка одной операции **не** означает приёмку следующей (например, ASC ≠ TB ≠ WRP ≠ in-game).

## Исторический пример MAP-003 24.11 (не текущее задание)

Вход `N51E030`, `EPSG:32636`, 64×64×30м, XLL 294373.084, YLL 5698122.108. Выход — **реально локально экспортированный Global Mapper** ASC с 0 NoData и пятью подтверждёнными ячейками, source/layer/GMS/GM log/SHA. Второй, **необязательный** gate — один terrain-only TB импорт в отдельном пустом проекте, если доказана безопасность. Никаких зданий/3D, Python/CI heightmap генерации, пользовательского рабочего TB проекта, WRP/PBO, массовых тестов или merge.

Шаблон: [`AGENT_REPORT_TEMPLATE.md`](AGENT_REPORT_TEMPLATE.md). Старые отчёты — доказательства прежних действий, а не задание их повторить.
