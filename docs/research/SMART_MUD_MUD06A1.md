# MUD06A.1 — независимый расчёт контакта

2026-12-09 — **PARTIAL / INDEPENDENT_CONTACT_REFERENCE_PASS / NATIVE_CHRONO_NOT_RUN**. [Отчёт, воспроизводимый код и тесты](../../tools/smart_mud/mud06a1/README.md), PR #64. Расчёты выполнены в Linux-среде ChatGPT, без ПК владельца; базовый MUD06A.0 не изменён. Chrono недоступен: отсутствует runtime, загрузка пакетов блокируется DNS. 27 из 36 синтетических случаев в области применимости, 7/7 новых и 26/26 baseline тестов PASS. Средняя ошибка геометрического приближения 23.00% → 0.25% относительно независимой квадратуры, не реального Chrono. Шаг 5 см — предварительный кандидат по 1D сходимости. Не калибровка реальных свойств почвы или CarX. Native MUD06A.1b остаётся открытым, SURF3/C4A независимы. Никаких изменений D12/current_package, P:, карты и production.

## Follow-up 2026-12-09
Native Chrono runtime obtained on an isolated GitHub-hosted Linux runner. See [MUD06A.1b native comparison](SMART_MUD_MUD06A1B.md). Initial contact geometry confirmed for six synthetic mesh cases; hold-force discrepancy and rolling rig remain open. Prior local DNS blocker is not a blocker for the GitHub runner. Overall PARTIAL.
