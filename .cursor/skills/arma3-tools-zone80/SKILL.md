---
name: arma3-tools-zone80
description: "Safe Arma 3 Tools workflows for Cursor in STALKER-Zone80. Use for Terrain Builder, Work Drive, Object Builder, Addon Builder, Binarize, CfgConvert, Terrain Processor, Buldozer, environment inventory, and synthetic TB ASC/CSV validation."
---

**Расширение D10 (30.11.2026):** [Единый протокол параллельной работы Arma 3](../../../docs/automation/ARMA_PARALLEL_RUNTIME_PROTOCOL.md) распространяет изоляцию на собственные client/dedicated/HC/Buldozer; наличие чужого процесса не блокер, отдельный допуск конкретного теста и все ограничения сохраняются. Исторический абзац от 27.11 ниже относится к Buldozer, а не ограничивает новое решение.


# Arma 3 Tools — STALKER-Zone80 / Cursor

**Наследование (метод, не допуск):** сначала [AGENT_START](../../../AGENT_START.md), [PROJECT_DECISIONS](../../../docs/PROJECT_DECISIONS.md), [AGENTS](../../../AGENTS.md), current_package и верх Issue #42. Этот skill не задаёт свою очередь и не расширяет полномочия; старые Current/Next, датированные разрешения и команды — только исторические методы/доказательства. При расхождении действует корневая иерархия; не выполнять затронутую операцию до сверки.


**Действующий регламент D11:** [AI_WORKSPACE](../../../docs/AI_WORKSPACE.md). GitHub main и верх Issue #42 — код/задания/статус; Library — справка и разрешённые snapshots; локальный ПК — рабочие артефакты/QA. Передача только через реально доступный явно разрешённый канал с manifest/SHA256, без обязательной облачной синхронизации. Cursor/Codex и явно разрешённый Zukera Desktop Commander по AGENTS/D10; все технические gates сохраняются. Stage001 PARTIAL.

**Уточнение владельца 28.11.2026 — новый сеанс:** если штатный интерфейс при запуске предлагает `Start New Instance`, выбирать его для собственного нового экземпляра, не перезапускать и не закрывать чужой. Подтвердить реальный диалог и доступную семантическую команду UIA; это не подтверждённый ключ CLI и не разрешение на имитацию ввода. Проверить новый PID, время, путь, родительский редактор, профиль и канал подключения. Общий cfg read-only; не менять общие стартовые скрипты без отдельного допуска.

**Новое решение владельца 27.11.2026 — штатная среда P: (TB-P-NATIVE-01, [Issue #42](https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7226176532)).** Использовать `P:\` как Data Directory Terrain Builder/Buldozer и штатные ресурсы `a3`, `bin`, `core`, без копирования набора ресурсов на D:. Общий `P:\buldozer.cfg` единственный, штатный, read-only; не менять и не создавать альтернативных cfg. Профили, GIS-производство, логи и архивы на D:. Исторически разрешалась узкая запись в собственный новый каталог `P:\zone80`; в текущем пакете запись на P: запрещена, отдельный допуск обязателен. Остальное на P: неприкосновенно; не монтировать/размонтировать диск. Историческая оговорка не меняет текущий запрет P: writes; изоляция профилей, выходов, editor/IPC, принадлежности процесса и контроль хешей обязательны. Для TB использовать штатный Connect, без `-noLand`; чужой Buldozer не закрывать. При конфликте редактора или нехватке ресурсов STOP. Сохраняются запреты WRP/PBO, имитации ввода, merge, stage promotion. Исторические результаты не переписывать. Официальная инструкция: https://community.bistudio.com/wiki/Buldozer_Manual.

**Проверенный маршрут TB-P-NATIVE-03 (28.11.2026) — [результат #42](https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7233711770).** Для дальнейших испытаний карты предпочитать установленный `P:\buldozer_x64.exe` (2.22) вместо x86: x64 реально запущен штатным Connect, получен CONN, тогда как предыдущий x86 запуск не наблюдался. Это не доказательство универсальной несовместимости x86.
- Terrain Builder: Data Directory и Working Directory — `P:` , Executable — `P:\buldozer_x64.exe`; общий `P:\buldozer.cfg` только чтение. Временный профиль и журналы в уникальном собственном каталоге на D:.
- Проверенные аргументы карты: `-buldozer -name=Zone80Preview64 -window -exThreads=0 -disableSteam -noAsserts -cfg=P:\buldozer.cfg -profiles=<уникальный каталог на D:> -showScriptErrors` (подставить реальный путь, при пробелах заключить в кавычки). Не добавлять `-noLand` (он для Object Builder), не отключать RPT. Канал `-connect=pipe...` создаёт сам TB; не подставлять вручную.
- До/после проверить процессы, RAM, cfg, проект; после теста закрыть только идентифицированный собственный viewer штатно, проверить выход, восстановить временные настройки TB.
- Фактически: CONN, поверхность видна, RPT при проверке без Cannot load texture / Cannot open object / Bad texture format. Камера (-197475,91,2925) вне синтетического участка; корректное отображение деревьев и материалов НЕ ПОДТВЕРЖДЕНО. Zoom extent не переместил камеру, Goto position через UIA не открылся. Следующий gate — штатная навигация в центр (локально 960,109,960; исходное начало TB E200000/N0; проверить формат координат диалога), снимок и сравнение RPT. Не повторять x86/копирование ресурсов без новой причины. Stage001 PARTIAL; прежние запреты сохраняются.

**TB-P-NATIVE-06 (28.11.2026) — [проверенный визуальный результат и навигация](https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7234714536).** Эта контрольная точка уточняет исторический TB-P-NATIVE-03: карта GRMAUTO04 реально показала текстурированные 3D-берёзы без прежних белых плоскостей на контрольном снимке. После отдельного разрешения владельца восстановлен отсутствующий `P:\dta` из установленной Arma 3, 11/11 SHA256 совпали ([TB-P-NATIVE-05](https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7234308436)); это разовый допуск, не разрешение менять другие общие ресурсы.
- Проверенные параметры следующего сеанса карты: `-buldozer -name=Zone80NoPause64 -window -exThreads=0 -disableSteam -noAsserts -cfg=P:\buldozer.cfg -profiles=<уникальный каталог на D:> -showScriptErrors -noPause`. EXE `P:\buldozer_x64.exe`, cwd/Data Directory `P:\`, штатный Connect TB; уникальные имя/профиль на каждый тест. `-noPause` сохраняет работу без фокуса; в сочетании с восстановленным dta и текущим состоянием TB тест успешен, единственная причина прежних сбоев не доказана. Если появляется `Start New Instance`, использовать новый собственный сеанс; в данном тесте такого диалога не было.
- Навигация без мыши/клавиатуры подтверждена: после Connect использовать Tools → Goto position через проверенный UIA ExpandCollapse/Invoke/Value; актуальные элементы и визуальная идентичность меню, не угадывать ID. Убрать лишнюю задержку после Expand (popup краткоживущий). Проверять отсутствие modal перед Connect и после OK. Для этого синтетического mapframe ввод E=200000+X, N=Z (метры); проверено E200960/N960 → Pos=(960,109,960), затем E201200/N1200 → Pos=(1200,107.2,1200). Снять окно, прочитать фактический CONN/Pos, сравнить RPT; принятие диалога само по себе не доказывает перемещение. Сохранять снимки в D:, затем закрыть только свой viewer, восстановить временные настройки TB и сверить хеши.
- Текущий результат: визуальная проверка растительности и навигации PASS, полный QC материалов, размещения и нативный экспорт поз ещё не выполнены. Синтетическая поверхность цветная, не финальный спутник. RPT без проверенных ошибок загрузки моделей/текстур/DXT1; остаются предупреждения keys и анимационных записей. Общий initBuldozer.sqf не нужен для доказанного маршрута и не создавался. Stage001 PARTIAL; продолжать проверку нативного экспорта поз, интервалов между объектами и материалов; без WRP/PBO build, merge или stage promotion.




Read AGENT_START.md, AGENTS.md, docs/PROJECT_STATE.yaml, docs/GO_NOGO.md and current Issue #42. Mandatory: read ../zone80-luna-autonomous/SKILL.md and ../zone80-map003-gm-tb/SKILL.md. Stage and scope come only from current_package and AGENTS; MAP-005/TB-01 examples are historical. Do not merge PRs automatically.

## Use

1. Identify whether this terminal is local Cursor on the owner's Windows machine or Codex/remote. Only real local Windows evidence can prove installed tool access.
2. Reuse verified installation, versions and P: evidence; refresh only changed or task-critical facts. Do not turn preparation into a repeated audit. Start the next authorized production step immediately.
3. For MAP-005, use the existing synthetic ASC/BMP/BPW/SHP/mask handoff. Create the owned mapframe, import layers, save and reopen the project using confirmed supported operations. Check every result. TB-01 remains historical. Preserve input hashes, screenshots and errors; a successful file validation is not a native import.
4. Use references/TOOLCHAIN.md and references/TERRAIN_BUILDER.md for tool-specific procedures. Record evidence using references/PROVENANCE.md.

## Commands (from repository/workspace root)

Read-only Windows tools inventory:

    pwsh -NoProfile -File .cursor/skills/arma3-tools-zone80/scripts/inspect_arma_tools.ps1

For a known root use -ToolsRoot "<verified path>". Do NOT guess the real path or recursively search entire disks.

Synthetic TB format preflight (requires files produced by GRM-01):

    python .cursor/skills/arma3-tools-zone80/scripts/validate_tb_inputs.py --asc reports/grm01-example/world/elevation.asc --absolute reports/grm01-example/world/absolute_fixture.txt --relative reports/grm01-example/world/relative_fixture.txt

Offline tests:

    python -m unittest discover -s .cursor/skills/arma3-tools-zone80/scripts -p "test_*.py" -v

These tests validate input syntax only. They do not prove Terrain Builder import or model availability.

## Tool boundaries

- Terrain Builder: mapframe, terrain ASC, satmap/idmap, object CSV and TML. For Zone80 import absolute and relative layers separately and check XShift=200000.
- Work Drive / P:: inspect only, NEVER mount/unmount or write automatically.
- Object Builder: work only with owner-authorized editable models; do not de-binarize copyrighted P3D.
- Addon Builder / Binarize: packaging and compilation. NOT authorized in Stage 001.
- CfgConvert: inspect location/version, no conversion of original game files.
- Terrain Processor: plan controlled synthetic placement, NOT production WRP.
- Buldozer: MAP-005 permits a bounded visual check of the owned sandbox when supported and safe, without P: writes; requires actual graphical evidence. Do not claim a preview without evidence.
- GRM gentb: upstream may fetch OSM and convert imagery. Do not run blindly or treat a format-contract test as full native gentb.

## Safety rules

Keep original GIS sources and game assets read-only. Never upload PBO/P3D/PAA, satellite rasters, credentials, license keys or personal absolute paths. Stage 001 excludes actual 10.24 km pilot, full 81.92 km map, WRP/PBO, binarization, large downloads or unapproved model extraction. Write only to a new ignored reports/ sandbox, not P: or installed tool directories.

If a dependency is unavailable, follow the autonomy skill: test all materially different applicable authorized routes within budget, fix reversible faults, finish independent outputs, then report a precise BLOCKED/NOT RUN for the affected criterion. Do not stop at an intermediate check or hand back an executable next step. Do not silently use substitute tests as PASS. Return exact branch/SHA, tool versions, commands, sanitized logs, timing/working set if measured, hashes, blockers and a GO/PARTIAL/NO-GO conclusion.

This portable copy is intended for the currently opened Cursor workspace. It does not turn a non-Git folder into a Git clone.

## Terrain Builder command reference

- For researched Terrain Builder menu commands and CLI compatibility, read [Terrain Builder commands](references/TERRAIN_BUILDER_COMMANDS.md).

**Binarize WRP diagnosis (30.11.2026, method only):** [measured evidence](../../../docs/map/GRM_CONFIG_PREFLIGHT_V04.md). For own world fixture, cwd P:/ resolves stock models; -binpath=<installed Arma 3 Tools/Binarize> plus -addon=a3\\map_data and -addon=a3\\sounds_f resolve most base config diagnostics. Own resource prefix must also be resolvable relative to cwd; D: source alone caused 25 missing RVMAT. No P: write permission inferred. Obtain explicit narrow own-prefix staging approval; D: output and logs, no shared config mutation/stock copying, no missing models/RVMAT, native readback, retain residual warnings; exit0 alone not PASS.

**Measured successor 30.11:** owner explicitly authorized only P:/zone80_qa_surface; 144 verified own files staged, Binarize corrected command resolves all named/empty models and own RVMAT/texture errors, 0 asserts; 73 residual config messages retained. This narrow approval is not general P: write permission. Native successor package readback PASS, own-world runtime not run. See [manifest](../../../configs/grm/zone80-v04-owned-ice.staged-world-fixture.review.json).

**Own-world runtime 30.11:** menu probe (with or without -skipIntro) did not establish active terrain. Official -autotest on same own PBO with isolated D: mission and actual player returned 39/39 configuration, 33/33 terrain points/11 materials and normal exit0. Use tracked runtime_world_review.py prepare-autotest; strict fresh RPT independent of END1. No need for more synthetic map expansion. Visual/entitlement/slope and production gates remain. [Evidence](../../../docs/map/GRM_CONFIG_PREFLIGHT_V04.md).
