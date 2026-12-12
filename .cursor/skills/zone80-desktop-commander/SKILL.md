---
name: zone80-desktop-commander
description: "Контролируемый локальный доступ Zukera Desktop Commander только при явном разрешении владельца; ограничения AGENTS и AI_WORKSPACE."
---

Runtime isolation: [D10 protocol](../../../docs/automation/ARMA_PARALLEL_RUNTIME_PROTOCOL.md).

# Zone80 Desktop Commander

**Scope:** inherit [AGENT_START](../../../AGENT_START.md) and its exact active_assignment_url; method only, no independent task or permission.

Use only the executor explicitly permitted by the current assignment and owner decisions. Check [PROJECT_DECISIONS](../../../docs/PROJECT_DECISIONS.md) and [AI_WORKSPACE](../../../docs/AI_WORKSPACE.md). An exception for one role or package never extends to other tasks. Historical channel choices and recovery sequences are archived in [the previous revision](https://github.com/zukera2-stack/STALKER-Zone80/blob/50db6f48f89685e3b443312c763dcca045eb92d2/.cursor/skills/zone80-desktop-commander/SKILL.md).


P: native data directory, shared cfg and scoped permissions: [AGENTS](../../../AGENTS.md) and [GO_NOGO](../../../docs/GO_NOGO.md). Historical exception is not authorization.

Retain GitHub for approved code and evidence. Keep private media and local QA on the authorized host unless transfer is approved. Record file names and SHA-256, verify transfers and exclude secrets.

**Правило владельца (27.11.2026) — завершение Buldozer:** после каждого испытания штатно закрывать только экземпляр Buldozer, запущенный агентом (проверить PID, время старта и путь exe). Если он уже завершён, повторно не запускать. Подтвердить завершение процесса и записать результат в отчёт, включая неудачный тест. При тайм-ауте сообщить о незавершённом процессе; не применять принудительное завершение без отдельного разрешения. Terrain Builder и чужие экземпляры не закрывать. Сохранять снимки и журналы в рабочем каталоге до закрытия.

**Решение владельца (27.11.2026) — параллельный Buldozer:** разрешено запускать собственный экземпляр Buldozer одновременно с экземпляром другого агента. Само наличие чужого Buldozer больше не является блокером. Перед запуском зафиксировать список уже работающих экземпляров; после штатного Connect идентифицировать новый собственный процесс по PID, времени старта, пути exe, родительскому редактору и фактическим аргументам/каналу подключения. Не требовать единственного Buldozer в системе; требовать единственного однозначно идентифицированного нового собственного экземпляра. Раздельные рабочие каталоги, profiles, журналы и выходные файлы обязательны; общий P:/buldozer.cfg read-only по D10. Не изменять общие настройки или тот же экземпляр редактора при конкурирующем доступе; не угадывать IPC, не трогать чужие процессы. Сохранять ограничения P: read-only, запрет имитации ввода, WRP/PBO, merge и stage promotion. После теста штатно закрыть только свой просмотрщик и проверить его завершение, даже если чужие продолжают работать. При неоднозначной принадлежности, конфликте файлов/настроек/каналов или нехватке ресурсов остановить конкретное действие. Это разрешение относится к Buldozer; не расширяет допуск к чужим игровым процессам или иным проектам. Старые требования свободной сессии из исторических отчётов в части наличия другого Buldozer заменены этим правилом.

## Начало работы
- Discover current capabilities. For a multi-device connector use list_devices and confirm the authorized online deviceId. For a single-host connector confirm the authorized host and root with read-only checks first. If identity is ambiguous, stop the affected operation. Cloud shell access does not establish a Windows connection.
- Прочитай актуальный SHA/Issue #42, AGENT_START.md, AGENTS.md и профильные скиллы. Если локально нет Git checkout, прочитай GitHub через доступный коннектор; используй локальную рабочую папку, не клонируй заново без необходимости. Не требуй запуска Cursor для работы плагина.
- Установи точный разрешённый корень, проверяй containment/reparse points, принадлежность процессов, изменяемые файлы. Существующие PASS и логи — основа, а не повод для повторного аудита. Выбери первый незавершённый исполнимый шаг.

## Возможности плагина и маршрутизация
- Файлы: list_directory, get_file_info, read_file/read_multiple_files, write_file, edit_block, create_directory. Точечные правки с резервной копией, хешами и повторным чтением.
- Поиск: start_search/get_more_search_results/stop_search в ограниченном корне; прекращай поиск после достаточных результатов.
- Нативные операции: start_process (PowerShell/Python/.NET/штатный CLI), read_process_output, list_sessions/list_processes; interact_with_process только для собственного терминала/REPL, не для эмуляции ввода в GUI. Проверяй реальные аргументы, exit code, журнал, артефакт и нативный readback.
- Если вызов возвращает call_id, получай результат через get_tool_result, не повторяй изменяющую операцию, пока она pending/executing. Если терминал ещё работает, читай вывод по PID; timeout не означает завершение. Не оставляй неучтённых процессов.
- GUI: плагин в проверенной версии 0.3.4 не предоставлял инструменты мыши/клавиатуры или управления редактором напрямую. Используй документированные CLI/API, штатный запуск собственного экземпляра и разрешённые семантические UIA patterns через Windows; проверяй фактический доступ в текущем сеансе. Скриншот — только реально доступным разрешённым способом, не выдумывать. Не выдавай terminal input за управление GUI.
- GitHub — версия кода, скиллов, issue и evidence. Cursor/Codex — дополнительный канал разработки/исполнения, если он доступен и применение согласовано; не использовать для обхода отказа Desktop Commander и не дублировать параллельную работу.

## Ошибки и ограничения
Отличай отсутствие инструмента, offline device, timeout/pending, реальный отказ доступа/лицензии, неподдерживаемый интерфейс приложения и остановку вызова клиентом. Следуй фактическому контракту инструмента: для явно остановленного клиентом вызова используй предусмотренный review_device_call после допустимой неизменной попытки согласно его описанию; не переформулируй, не дроби и не кодируй заблокированную команду для обхода. При отказе/отмене не повторяй. Не меняй конфигурацию плагина, ACL, политики, blockedCommands, allowedDirectories, привилегии или лицензии ради исполнения. Не используй другой канал для обхода ограничений. Подтверждение в панели инструмента не заменяется разрешением в скилле.
Если локальный способ недоступен, продолжи независимую разрешённую работу и запроси только минимальное конкретное действие владельца. Не закрывай пользовательские процессы, не используй shutdown/kill/force_terminate для них; остановка собственных процессов только если разрешена и проверена идентичность. Без P: writes, input emulation, WRP/PBO, full-world, merge и stage promotion.

## Самопроверка и сдача
Для каждого значимого действия: устройство/сессия (идентификаторы и приватные пути только локально), входные хеши, команда/вызов, результат, независимое чтение выходного артефакта, критерий и статус. При ошибке — обоснованное исправление в бюджете автономного скилла и повтор только изменённого шага. При невозможности нативной операции — точное доказательство и завершённые независимые артефакты. Сохраняй checkpoint в reports/, один итоговый очищенный отчёт в #42. Не обещай автономный фон и не выдавай доступ к ПК за подтверждённый импорт TB.
