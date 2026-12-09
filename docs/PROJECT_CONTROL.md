# PROJECT CONTROL — единственный навигатор
29.11.2026. Stage001 PARTIAL. Основная база актуальная main; новая рабочая ветка от актуального main. Stage promotion и самостоятельные merge не разрешены. Фактический HEAD проверять при каждом старте.

| Вопрос | Источник истины | Кто обновляет |
|---|---|---|
| Как начать | [AGENT_START](../AGENT_START.md) | При изменении навигации |
| Какие решения владельца действуют, что отвергнуто | [PROJECT_DECISIONS](PROJECT_DECISIONS.md) | Только при явном новом решении владельца |
| Какие правила обязательны | [AGENTS](../AGENTS.md), [GO_NOGO](GO_NOGO.md), решения владельца | Только при изменении правила/допуска |
| Что сейчас доказано и чего нет | [PROJECT_STATE.yaml](PROJECT_STATE.yaml), только current_package | После нового подтверждённого результата |
| Что выполнять | `current_package.active_assignment_url` в [PROJECT_STATE.yaml](PROJECT_STATE.yaml), точный комментарий Issue #42 | Один крупный пакет, не микро-issues |
| Куда идём | [Утверждённый шестиблочный план](automation/ZONE80_CONVEYOR_PLAN.md); P01–P07 — функциональная декомпозиция, не вторая очередь | При смене цели/этапа |
| Как производить | [Production Pipeline](automation/ZONE80_PRODUCTION_PIPELINE.md), профильные skills | При проверенном изменении технологии |
| Что считать принятым | [REQUIREMENTS_MATRIX](REQUIREMENTS_MATRIX.md), [GO_NOGO](GO_NOGO.md) | При изменении требования/допуска |
| Где доказательство | [VERIFICATION_LEDGER](VERIFICATION_LEDGER.md), исходные Issue/PR/QA | Добавлять, не переписывать историю |
| Как использовать инструменты | [TOOL_KNOWLEDGE](TOOL_KNOWLEDGE.md) — единая база проверенных методов, [Library path](LIBRARY_INDEX.md) | После проверенного нового метода |
| Где данные | [AI_WORKSPACE](AI_WORKSPACE.md), [LIBRARY_INDEX](LIBRARY_INDEX.md) | Подтверждённая передача по D11; единый индекс материалов |

## Наследование
Корневые решения и AGENTS определяют полномочия, GO_NOGO критерии; current_package — факты и указатель на точное поручение; Issue #42 — журнал. Скиллы/методы наследуют их; автоматические .cursor/rules только маршрутизируют. Старые разделы state, отчёты, архивы и Next не задания. При смене агента проверить actual HEAD, exact inputs and gates; [HANDOFF](HANDOFF.md) содержит cold-start test.

## Рабочая последовательность
1. Прочитать PROJECT_DECISIONS, входные правила, current_package и active_assignment_url, проверить HEAD, незакоммиченные правки и локальную среду. Не читать подряд все отчёты как приказы.
2. Взять только пакет по active_assignment_url, не первый пункт roadmap. Определить критерии/зависимости/ресурсный бюджет. До запуска закрыть необходимые gates.
3. Выполнить штатный производственный маршрут: Global Mapper (реальная география) → общий геоконтракт/CC03 sectors → GRM (слои) → TB stable (единственный мир) → Buldozer/Arma по допускам. ZPB развивается независимо; незавершённые модели остаются review.
4. При ошибке: существующие проверенные способы прежде новых, исправить обратимую причину и повторить затронутую проверку; сохранить last-good. Не блокировать независимые ветви. Не проводить общий SOAK/UIA ради отчёта. Не расширять допуск.
5. Измерить артефакт независимо, нативный consumer если нужен; записать actual vs reported и synthetic vs real. Завершить пакетом или доказанным блокером и всеми доступными независимыми результатами.
6. Одним отчётом обновить Issue #42 + current_package + ledger; требования/ADR только если реально изменились. Не обновлять AGENT_START после каждой команды. Никаких дублирующих систем статусов/планировщиков.

## Привязка текущей работы
Не хранить текущую задачу в навигаторе: только current_package.id / next / active_assignment_url. При смене задания обновить эти поля, date, channel, last_good и gates в одном коммите; перед действием проверить более поздние явные указания владельца. Несогласованность — STOP затронутого действия, безопасный read-only preflight допустим. Линтер CI проверяет структуру и относительные ссылки, но не заменяет живую сверку Issue. Исторический снимок — [audit 29.11](audits/PROJECT_AUDIT_20261129.md); новые подтверждения в ledger.

История: [предыдущий навигатор](https://github.com/zukera2-stack/STALKER-Zone80/blob/d5bd547c2bc6fe8802dc0bac3302d9a2c52c074b/docs/PROJECT_CONTROL.md); [длинная точка входа с checkpoint](https://github.com/zukera2-stack/STALKER-Zone80/blob/d5bd547c2bc6fe8802dc0bac3302d9a2c52c074b/AGENT_START.md); [MAP-003 исторический индекс](map/MAP_003_CURRENT_CHECKPOINT.md). Старые указания в них и LUNA_HANDOFF/CCxx не исполнять заново.

## Native-first / актуальность скриптов
[Ревизия Worker](automation/ZONE80_WORKER_SCRIPT_AUDIT.md) — реестр ролей; [native render](automation/S04_03_STOCK_NATIVE_RENDER.md) уже выполнялся на v03, исторический технологический baseline. Далее только v04. Custom mask, historical XML inbox, прежние entrypoints и Next в исторических отчётах не являются заданиями.

## Классы документов
Решения — PROJECT_DECISIONS; задача — current_package/верх Issue #42; критерии — GO_NOGO/REQUIREMENTS_MATRIX; методы — skills/TOOL_KNOWLEDGE; доказательства — ledger, отчёты, архивы. Пример конфигурации не означает допуск. [Аудит всего корпуса](audits/PROJECT_AUDIT_20261129.md) — статический инвентарь. Старые Current/Next не команды. Проверить HEAD, не читать старый checkout как актуальный регламент.
