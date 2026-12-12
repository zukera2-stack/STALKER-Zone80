# AGENT_START — STALKER-Zone80
Единственная точка входа; не журнал истории и не второе задание.

**Канал terrain (10.12.2026):** ChatGPT + авторизованный Zukera Desktop Commander; Cursor не требуется. [Решение владельца](https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7579174357). Все прежние технические gates сохраняются.

1. Прочитать [PROJECT_DECISIONS](docs/PROJECT_DECISIONS.md), [AGENTS](AGENTS.md), [GO_NOGO](docs/GO_NOGO.md).
2. Открыть [PROJECT_STATE.yaml](docs/PROJECT_STATE.yaml), только `current_package`: id, date, active_assignment_url, current_package.next, channel, last_good, gates. Перейти по точному active_assignment_url; проверить, не заменено ли поручение более поздним явным указанием владельца в [Issue #42](https://github.com/zukera2-stack/STALKER-Zone80/issues/42). Ни положение комментария, ни его дата сами по себе не определяют задание. При недоступности ссылки или несогласованности — STOP затронутой операции, только безопасный read-only preflight и согласование.
3. Сверить remote main HEAD, локальный status, входы/SHA, last-good, разрешённый исполнитель и критерии. Новый пакет — отдельная ветка от актуального main, один PR; не менять чужой checkout.
4. [PROJECT_CONTROL](docs/PROJECT_CONTROL.md) — порядок; [REQUIREMENTS_MATRIX](docs/REQUIREMENTS_MATRIX.md), [VERIFICATION_LEDGER](docs/VERIFICATION_LEDGER.md) — требования и доказательства. [HANDOFF](docs/HANDOFF.md) — проверка чистого старта.
5. Загрузить [автономный скилл](.cursor/skills/zone80-luna-autonomous/SKILL.md) и только необходимые профильные skills, [TOOL_KNOWLEDGE](docs/TOOL_KNOWLEDGE.md). Методы не выдают допуск. D11: [AI_WORKSPACE](docs/AI_WORKSPACE.md), [LIBRARY_INDEX](docs/LIBRARY_INDEX.md).

For Concord roles, use the [role routing guide](tools/agent_audit/ROUTING.md) to select methods for the verified assignment.

## Работать до результата
Один крупный пакет; существующие инструменты прежде новых, исправление обратимых ошибок, независимая самопроверка, сохранение last-good. Не повторять принятые проверки без изменившихся входов. При завершении — один отчёт Issue #42, обновить current_package и ledger. Никаких обещаний фоновой работы. Без конкретного допуска не запускать bulk acquisition, real placement, P: writes, WRP/PBO, merge или Stage promotion. Утверждённый [конвейер](docs/automation/ZONE80_CONVEYOR_PLAN.md) — направление, не очередь. Старые Next/Current и исторические примеры не выполнять.
