# AGENT_START — STALKER-Zone80
Единственная точка входа; не журнал истории и не второе задание.

## Сначала прочитать
1. [PROJECT_DECISIONS.md](docs/PROJECT_DECISIONS.md) — действующие решения владельца (D01–D12).
2. [AGENTS.md](AGENTS.md) — правила и границы, включая иерархию наследования.
3. [PROJECT_CONTROL.md](docs/PROJECT_CONTROL.md) — порядок работы.
4. [PROJECT_STATE.yaml](docs/PROJECT_STATE.yaml), только current_package — текущий снимок, и верх [Issue #42](https://github.com/zukera2-stack/STALKER-Zone80/issues/42) — поручение и последние явные решения владельца. Сверить их; при противоречии остановить затронутую операцию, не выбирать старое задание. Новый пакет от актуального main, один PR; проверить фактический remote HEAD и локальный status, сохранить dirty checkout.
5. [GO_NOGO](docs/GO_NOGO.md), [REQUIREMENTS_MATRIX](docs/REQUIREMENTS_MATRIX.md) — критерии и допуски; [VERIFICATION_LEDGER](docs/VERIFICATION_LEDGER.md) — уже доказанное.
6. [Автономный скилл](.cursor/skills/zone80-luna-autonomous/SKILL.md), нужные профильные методы и [TOOL_KNOWLEDGE](docs/TOOL_KNOWLEDGE.md). Скиллы наследуют AGENTS и решения; не выдавать новый допуск. D11: [AI_WORKSPACE](docs/AI_WORKSPACE.md), [LIBRARY_INDEX](docs/LIBRARY_INDEX.md); GitHub-зеркало знаний доступно без Library.

## Работа сейчас
Задание берётся только из current_package.next и верхней актуальной секции Issue #42. Не выполнять старые Next/Current или исторические примеры. Утверждённая последовательность — [шестиблочный конвейер](docs/automation/ZONE80_CONVEYOR_PLAN.md); функциональная декомпозиция не вторая очередь.

## Работать до результата
Один крупный функциональный пакет; проверить входы, SHA, допуски и last-good, использовать существующие инструменты, исправлять обратимые ошибки и продолжать независимые ветви. При завершении — один отчёт Issue #42, обновить current_package и ledger. Никаких обещаний фонового выполнения. Без разрешения bulk acquisition, real placement, P: writes, WRP/PBO, merge или Stage promotion не запускать.

[Исторический снимок подробного входа](https://github.com/zukera2-stack/STALKER-Zone80/blob/5ece129c25d427aaa3761ae2560b1f9fe1c09f48/AGENT_START.md) — справка, не задание. Для чистого старта пройти [HANDOFF](docs/HANDOFF.md).
