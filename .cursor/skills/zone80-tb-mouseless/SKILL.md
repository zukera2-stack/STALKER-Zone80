---
name: zone80-tb-mouseless
description: "Управление Arma 3 Terrain Builder stable 1.32 и Buldozer из локального Cursor/Codex через PowerShell, Win32 read-only inspection и Windows UI Automation без имитации ввода; канал исполнения наследуется из AGENTS."
---

# Terrain Builder без мыши — Zone80

**Наследование (метод, не допуск):** сначала [AGENT_START](../../../AGENT_START.md), [PROJECT_DECISIONS](../../../docs/PROJECT_DECISIONS.md), [AGENTS](../../../AGENTS.md), current_package и верх Issue #42. Этот skill не задаёт свою очередь и не расширяет полномочия; старые Current/Next, датированные разрешения и команды — только исторические методы/доказательства. При расхождении действует корневая иерархия; не выполнять затронутую операцию до сверки.


**Действующие правила 29.11.2026:** [PROJECT_DECISIONS.md](../../../docs/PROJECT_DECISIONS.md) + [AGENT_START.md](../../../AGENT_START.md) + current_package. Production scope S04_03, existing terrain + RGB24 staging import/save PASS; no blind reopen of blocked candidate. P: native, shared cfg read-only, own profiles/IPC/output; no WRP/PBO/real placement. Исторические checkpoints ниже — справка, не задания.
**Действующий регламент D11:** [AI_WORKSPACE](../../../docs/AI_WORKSPACE.md). GitHub main и верх Issue #42 — код/задания/статус; Library — справка и разрешённые snapshots; локальный ПК — рабочие артефакты/QA. Передача только через реально доступный явно разрешённый канал с manifest/SHA256, без обязательной облачной синхронизации. Cursor/Codex и явно разрешённый Zukera Desktop Commander по AGENTS/D10; все технические gates сохраняются. Stage001 PARTIAL.

## 1. Область применения и приоритет

Применять при работе с Terrain Builder, импортом, экспортом, Save/Reopen, Mapframe и Buldozer. Это узкое дополнение к существующему skill arma3-tools-zone80, не новый конвейер и не новый контракт. Прочитать AGENT_START.md, AGENTS.md, активную Issue #42, ../zone80-luna-autonomous/SKILL.md, ../zone80-map003-gm-tb/SKILL.md и ../arma3-tools-zone80/SKILL.md. Справочник команд: ../arma3-tools-zone80/references/TERRAIN_BUILDER_COMMANDS.md. Каналы и допуск только по AGENTS/D10/D11 и current_package; TB-RECOVER-02 — исторический checkpoint. Не разрешает новые операции сам по себе.

## 2. Канал управления

- Терминал локального Windows Cursor/Codex в интерактивной пользовательской сессии. Сначала подтвердить настоящий Git checkout, ветку, HEAD, доступ к проектному sandbox на запись и текущий допуск.
- PowerShell/.NET UIAutomationClient + UIAutomationTypes; Win32 для чтения окна, процесса, HWND, иерархии/ID HMENU и проверки состояния; при явном разрешении владельца допускается штатный запрос активации своего окна согласно D10. Предпочитать уже проверенные локальные helpers, а не создавать конкурирующие.
- UIA: InvokePattern для кнопок/пунктов, ExpandCollapsePattern для меню, ValuePattern для полей, SelectionItemPattern для выбора, TogglePattern для флагов только при необходимости и с readback. Использовать реально объявленные и доступные паттерны. Не выдумывать AutomationId, PID, HWND или командные номера.
- **Измеренный guard TB-RECOVER-02 (2026-11-28):** `IUIAutomation2::put_AutoSetFocus(FALSE)` вернул `S_OK` с readback `FALSE`, но прямые UIA `Invoke` на собственной безопасной кнопке и `ExpandCollapse.Expand` на собственном ComboBox оба изменили foreground. Это не подтвердило no-focus маршрут. Не считать `AutoSetFocus=FALSE` разрешением раскрывать/вызывать контролы TB в неактивном окне; сначала проверять тот же паттерн на собственном безопасном контроле с неизменным foreground. Замер относится к этим двум контролам; после результата TB-меню не вызывалось.
- Никаких SendKeys, SendInput, mouse_event, keybd_event, pyautogui, координатных кликов, виртуальных клавиш, raw WM_COMMAND, обхода UAC, разблокировки чужой сессии или перехода на другой канал после отмены. Скриншот окна для чтения и доказательств, не средство ввода. Escape/STOP владельца немедленно прекращает управление; до нового явного разрешения не продолжать другими инструментами.
- Stable TB 1.32.0.153956 — подтверждённая версия; не переключаться на Dev. Перед действием сверить фактическую версию. CLI открытия tv4p в этой stable версии ранее проигнорирован; не считать запуск с аргументом открытием. Подтверждённого headless CLI импорта/сохранения нет.

**Уточнение 30.11.2026 — рабочий запуск stable TB и действующий канал.** При явно разрешённой задаче допустим Zukera Desktop Commander по AGENTS/D10, не только Cursor/Codex. Проверенный [запуск и установка материалов](../../../docs/automation/S04_03_V04_TB_MATERIAL_INSTALL.md): точный stable EXE с проверкой SHA/версии, штатный Start-Process -PassThru с рабочим каталогом EXE, сохранённый PID и время рождения, ограниченное ожидание готовности; пустой редактор стал отвечать через 2 секунды, последующее независимое чтение подтвердило его жизнь. Предыдущий Picker launch завершился до готовности; причина неизвестна, не повторять его вслепую. Если уже есть собственный редактор — использовать его после проверки, а не запускать новый.

**Разделять доступ, готовность и foreground.** MCP initialization conflict — ошибка канала, не доказательство падения TB; после восстановления связи проверить именно сохранённый PID/start/exe/HWND, не повторять мутацию. Сравнить SessionId исполнителя и редактора, наличие foreground HWND и PID его владельца (без чтения чужого заголовка или содержимого). 30.11 повторно измерено: редактор жив, обе сессии 1, foreground существует, но не принадлежит TB. Следовательно, активный desktop доступен, но запуск сам по себе не даёт разрешения на семантический Invoke/Expand в фоне. Владелец 30.11 явно разрешил штатную активацию проверенного собственного окна TB для S04_03. Допустим обычный SetForegroundWindow (ShowWindowAsync Restore только если окно свёрнуто), после проверки PID/start/exe/HWND, сессии и STOP. Фактический запрос вернул FALSE, foreground не принадлежит TB. Не обходить отказ ОС, не применять симуляцию ввода, AttachThreadInput, изменение AutoSetFocus или другой канал для обхода guard. Если штатная активация удалась или владелец активировал собственное окно, проверять foreground непосредственно перед каждым изменением, после каждого временного диалога и при возобновлении. При потере foreground остановить только затронутое действие, сохранить intent, повторно проверить native readback до возможного продолжения. Не открывать дополнительные тестовые окна ради повторного доказательства уже известного ограничения.

## 3. Read-only preflight и discovery

Пример PowerShell (инвентаризация, не автоматический выбор или запуск):

```powershell
Get-Process TerrainBuilder -ErrorAction SilentlyContinue |
  Select-Object Id, StartTime, Path, MainWindowHandle, MainWindowTitle, Responding
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
# $ownedHwnd: HWND уже проверенного собственного экземпляра
# не использовать первый найденный процесс и не управлять чужим проектом
$root = [System.Windows.Automation.AutomationElement]::FromHandle([IntPtr]$ownedHwnd)
$root.FindAll([System.Windows.Automation.TreeScope]::Descendants,
  [System.Windows.Automation.Condition]::TrueCondition) |
  ForEach-Object {
    [pscustomobject]@{
      Name = $_.Current.Name
      Id = $_.Current.AutomationId
      Type = $_.Current.ControlType.ProgrammaticName
      Enabled = $_.Current.IsEnabled
      Patterns = ($_.GetSupportedPatterns() | ForEach-Object ProgrammaticName) -join ','
    }
  }
```

Перепроверять PID, время запуска, HWND, заголовок, путь открытого проекта, принадлежность, modal/dirty state после открытия меню и перед каждой мутацией. Если несколько совпадений, элемент устарел, выбран не тот проект, владелец работает в редакторе, есть неожиданный modal или происхождение процесса неизвестно — не действовать. Не закрывать GRMAUTO04 или чужие окна; новый собственный экземпляр через реально появившийся Start New Instance при разрешении. Сверить ресурсы и свободную память. Существующий Save disabled подтверждает только состояние кнопки; чистый проект подтверждать совокупностью признаков.

## 4. Цикл каждой нативной операции

DISCOVER → PRECONDITION → INTENT → INVOKE → READBACK → QC → CHECKPOINT.

1. Найти актуальное меню по семантике и типу, сверить native HMENU hierarchy и фактический ID при нестабильном UIA. Не исполнять ID через WM_COMMAND. ID динамические: прежний Save менялся 2017→2144.
2. Expand, сразу получить свежий popup (лишняя задержка уничтожает временный элемент), выбрать ровно один подходящий Enabled пункт. Принимая UIA Invoke, считать его только попыткой. На toolbar уже наблюдался no-op.
3. Для текстового поля проверить ValuePattern, отсутствие read-only, установить значение, перечитать; для выбора подтвердить IsSelected, для Toggle сверить состояние. Убедиться в правильном владельце диалога, пути и режиме импорта до OK. Не нажимать OK повторно вслепую.
4. После Invoke дождаться наблюдаемого результата в пределах бюджета существующего autonomy skill: диалог/сообщение, изменение count, активный проект, файл или readback. Не использовать неподтверждённый повтор. При таймауте сначала заново прочитать состояние.
5. Изменения только в проектном isolated sandbox, durable intent до мутации, хеши входов/last-good, собственный процесс. Логи и screenshots в локальный evidence bundle для передачи по D11 через явно разрешённый доступный канал; в GitHub код, отчёт, SHA и краткая сводка, не сырые файлы.

## 5. Проверенные маршруты (история проекта)

| Операция | Штатный маршрут | Независимая проверка |
|---|---|---|
| Открытие проекта | Поддерживаемый native Open Project, точный путь к подготовленной копии | Заголовок/путь, слои, count, контрольные хеши |
| Добавление объектов | File → Import → Objects, реальный picker, Relative(default) для проверенного fixture | Native count 4562→4563; свежий экспорт всех объектов |
| Сохранение | File → Save Project, актуальный semantic Invoke | Файл и sidecars, чистый reopen, свежий export |
| Экспорт объектов | File → Export → Objects, все нужные templates, Document, TB format | Полный независимый parse; ID/anchor, координаты, yaw modulo, pitch/roll, scale, relative Z |
| Экспорт высот | Native XYZ export, фактический выбор XYZ | Для прежнего fixture 4096/4096, max rounding 0.005 m; не выдавать за 1 mm или внутреннюю точность |
| Навигация | Tools → Goto position, Expand/Invoke/Value, readback E/N | Фактический CONN/Pos в Buldozer и screenshot |

Подготовка/копирование native template допускается только ранее проверенным ограниченным способом на pin-совместимой отдельной копии. Не изобретать сериализацию TV4P/TV4L/TV4S/TML. Для Mapframe/импорта растров/shapes пользоваться существующим справочником и измеренными native helpers; названия меню в справочнике не равны доказанному успешному вызову каждой операции. Полный native shape/template QC ещё не подтверждён.

## 6. Buldozer без мыши

Проверенный маршрут TB-P-NATIVE-06: EXE P:\buldozer_x64.exe, cwd и Data Directory P:\, общий P:\buldozer.cfg read-only, отдельное имя/профиль на D:. Аргументы карты:
```text
-buldozer -name=<unique-name> -window -exThreads=0 -disableSteam -noAsserts -cfg=P:\buldozer.cfg -profiles="<owned-D-profile>" -showScriptErrors -noPause
```
Запуск только штатным Connect TB; pipe генерирует TB, не подставлять самостоятельно. Не добавлять -noLand. Подтвердить отсутствие modal, свой viewer PID/parent/pipe/профиль, CONN, реальные координаты и RPT. В Goto position для доказанного synthetic mapframe E=200000+X, N=Z; например E200960/N960 → Pos=(960,109,960). Для TBGEN0002 probe E200240/N240; это не универсальный CRS/offset. Сравнить фактическую камеру и отображение, не считать OK доказательством. Закрывать только собственный viewer штатно; вернуть временные настройки. P: не менять; существующий dta восстановлен ранее по отдельному разрешению, не повторять копирование.

## 7. Recovery и приёмка

Продолжать существующий worker-v02 (prepare_change, verify_change, checkpoint_change, recover_change, resume_gate); не дублировать scheduler/schema/ZPB. До нативной записи подтвердить baseline и durable intent, удерживать существующий lock. После прерывания сначала fresh native readback, dirty/clean и ownership, затем:
- Exact applied: NO_REIMPORT; подтвердить save/reopen/export и checkpoint.
- Exact clean base: один допустимый повтор только в новой тестовой копии и после доказанного отсутствия эффекта.
- Mixed/unknown/dirty uncertain: BLOCKED, сохранить состояние без replay.

Не убивать TB принудительно без отдельного разрешения. Отличать сбой supervisor от crash самого TB. Не трогать accepted v01/v02, GRMAUTO04, TBGEN0001/0002, общий cfg и исходники. При недоступных паттернах проверить существующие проверенные helpers и безопасные native маршруты, не бесконечно сканировать UI; завершить независимые проверки и отчёт. Отсутствие свежего native readback не PASS. Не запускать WRP/PBO, реальные геоданные, P writes, merge, stage promotion или autostart.

## Источники измеренных результатов

- Issue #42 TB-P-NATIVE-06: https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7234714536
- TB-OPEN-02: https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7237840391
- TB-CHANGE-01: https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7238366618
- TB-RECOVER-01: https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7238766930
- Активный TB-RECOVER-02: https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7238916467
- Канал работы (решение владельца): https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7238823748

Статус этого skill: документационное извлечение из измеренных отчётов. Новый Windows/UIA прогон не проводился. Пример PowerShell — read-only шаблон, не готовый проверенный универсальный драйвер.


## FILE-CONNECT-01 — проверенный файловый запуск (28.11.2026)

Владелец подтвердил file-first вместо повторного заполнения Preferences. Изолированная локальная копия установленного stable TB 1.32.0.153956 (42 файла, 23 838 672 B, проверка SHA каждого файла; exe SHA256 69470c7fb029c5d63f849fddb197dce715ed219f7ae08bec132472ff333a7ac7) запускается из собственного ASCII каталога D: с собственным TerrainBuilder.opt. Не переносить executable/stock ресурсы в Git или Drive. На копии XML меняются только проверенные поля visitor/view/lastLoadedProject и visitor/buldozer/{workingDir,exeFilePath,launchCommand}; startupAction=0 не менялся, auto-open не доказан. A/B render/crosshair,rulers,rulersGrid 1→0: фактические UIA ToggleState On→Off; контроль terrain grid On в обоих запусках. Это реальное чтение local opt, а не только hash.

Для сохранённой диагностической TBGEN0004 использован минимальный штатный Open project (проверка точного пути ValuePattern/readback/Invoke), затем Connect to Buldozer с ToggleState Off. Никаких Preferences, заполнения настроек или foreground hacks. Реальный дочерний P:/buldozer_x64.exe получил заданные параметры из файла, -noPause, отдельный profiles, TB-generated dynamic -connect=pipe. PrintWindow после завершения конвертации показал CONN Pos=(960,109,960), лес. Viewer PID/creation/path/parent/argv сверены; штатно закрыт, чужие процессы не тронуты. RPT 0 Cannot load texture / Cannot open object / Bad texture format / Cannot load surface info; 16 registry BinMake warnings, 3 Preloaded entry. Движок сам создал 8 PAA в диагностической копии; не считать production asset acceptance. Исходные snapshots и диагностические pinned файлы неизменны. Probe E200240/N240, fresh native export/shapes/recovery ещё NOT RUN.

**Параллельная работа:** применять решение владельца от 27.11 в zone80-luna-autonomous и zone80-grm. Не запрещать запуск только из-за наличия другого Buldozer; инвентаризировать PID/creation/path/parent/argv, проверять уникальный профиль/выходы/IPC и ресурсы, общий P:/buldozer.cfg read-only по отдельному решению. Не трогать чужой viewer/game/editor, не запускать второй TB в том же проекте, не конфликтовать по настройкам. Реальный одновременный запуск двух viewers в FILE-CONNECT-01 не испытан (на момент Connect других не было). Использование именно Zukera Desktop Commander было разрешено владельцем в текущем чате; не расширять допуск к другим remote channels. Stage001 PARTIAL, no P writes commanded, real data, WRP/PBO, merge/promotion.


## FOCUS-01 — штатная активация собственного Terrain Builder (28.11.2026)

Владелец прямо разрешил переключать фокус при необходимости. Проверенный маршрут для собственного stable TB 1.32: подтвердить PID, creation ticks, exe SHA256, HWND, заголовок, путь проекта, отсутствие неожиданного modal и STOP. Если окно Maximized, получить UIA WindowPattern и однократно вызвать SetWindowVisualState(WindowVisualState.Normal). Перечитать WindowVisualState и фактический foreground PID через GetForegroundWindow + GetWindowThreadProcessId. Только если foreground принадлежит проверенному TB, продолжить штатный ExpandCollapse/Invoke с актуальной семантикой и native HMENU ID. Если окно уже Normal или активация не удалась, не считать маршрут доказанным для этого состояния, не повторять бесконечно и не обходить ограничения ОС. SetForegroundWindow вернул false; AppActivate вернул true, но foreground остался Chrome. Не считать возвращаемый bool доказательством фокуса. Не применять SendKeys/SendInput, AttachThreadInput, raw WM_COMMAND, чужие процессы или обход STOP. Изменение размера окна является видимым побочным эффектом; не утверждать, что окно осталось Maximized.

Измеренный результат: TBGEN0004, собственный PID 24316, creation ticks 639314937929580538, HWND 460530; Maximized → Normal, foreground PID 24316. Затем ExportGuarded.exe проверил динамический HMENU Item 1155, раскрыл File → Export и вызвал Objects. Fresh readback: окно Export objects to text file и модальная подсказка Did you know ... ? о выборе Available templates. Это PASS активации и вызова диалога, не завершённый экспорт или QC. 4563 объекта подтверждены отдельной инвентаризацией до вызова. Источники локально: D:/Zone80/TBGEN0004/QA02/FileLaunch01/Export24316/da09f9ce9fc144f287bb44b3cb1d0e31/CHILD.log и FileLaunch01/5458ed0e3f5e45c688f2d9523b07aa41/CHILD.log. Не переиспользовать PID/HWND/ID между сеансами. Следующий шаг — подтвердить modal и выбрать все необходимые templates, экспортировать в отдельную QA-папку и проверить содержимое. Stage001 PARTIAL; прежние gates без изменений.

## WGC — общий инструмент Windows (решение владельца 29.11.2026)
Использовать существующий общий инструмент, не создавать отдельный захватчик Zone80:
`D:\Zagruzka\ZPB_SHARED_TOOLS\windows-wgc-v1\capture_window.exe`.
Рядом README.md и MANIFEST_SHA256.json. Перед использованием проверить актуальный manifest, путь и хеш; 29.11.2026 все шесть записей совпали по размеру и SHA256. Проверенный exe: SHA256 fb002b7d8ec4384176cf42302096162e78c1425e5bccd6e486315c9fc8620f67, 334336 B. Не изменять общий инструмент без отдельного согласования.
CLI: capture_window.exe HWND PID PNG EXE CREATION_FILETIME TITLE_TOKEN. HWND/PID/FILETIME в десятичном виде, EXE точный полный путь, TITLE_TOKEN уникальная часть текущего заголовка (не менее 4 символов), PNG новый файл в собственном QA-каталоге. FILETIME = $p.StartTime.ToUniversalTime().ToFileTimeUtc(), не .Ticks. Перед вызовом сверить принадлежность процесса, parent, session, конкретный проект и HWND, не выбирать чужой процесс. Exit0/WGC_OK означает записанный PNG; exit2 WinRT error; exit3 validation/runtime error. Проверять актуальность, размер, содержание, hash и scene markers; не повторять вслепую. Исторический fixture_report.json: два разных PNG 642×392, неверное время создания и title отвергнуты без output, fixture закрыт. Отчёт прочитан, хеши проверены, тест не повторялся. Собственный предыдущий WGC fixture Zone80 также реально прошёл (386×273, два контрольных цвета, exit0), но новый локальный захватчик больше не нужен.
WGC — получение изображения окна, UIA — семантика и управление, CLI/API — выполнение. Не захватывать рабочий стол/чужие окна, не отключать системные индикаторы и не обходить ограничения. PrintWindow/BitBlt не основной путь. Ограничения v1 по исходнику: окно видимо и не свёрнуто, same session, размер 320×200–8192×8192, alpha принудительно 255; мелкие popup/menu могут не поддерживаться. Реальный захват GM/TB/Buldozer этим EXE в Zone80 ещё NOT RUN; при отсутствии кадра — диагностика и независимая работа, не обход. Сохранить путь как shared dependency; не копировать бинарник в GitHub или библиотеку.

### WGC small-window QA — 29.11.2026
Owner asked to test the v1 minimum-size restriction. Original shared source/exe unchanged (exe SHA256 fb002b7d8ec4384176cf42302096162e78c1425e5bccd6e486315c9fc8620f67). Separate scratch candidate only: local `D:\Zone80\WGC_SMALL_7876418de5884e7dba3a613077cb2452\capture_window.exe`, SHA256 7c08116f2b37efa2c66bc69a68c84c47385e7ad8a59a959a7df6bcb66b009f4d. Changed three minimum-size guards from 320x200 to 1x1; upper bounds and identity checks unchanged. Build exit0. Same owned synthetic Windows Forms fixture: original exit3 WGC_ERROR size/no PNG; candidate exit0, item226x129, content220x126, 3 frames, PNG SHA256 53ac45ff158c85f42f4055d11759eef2a64fbc4654c528ac1c935d7403b7c6c1; independent pixel QC 11000 red/11000 blue. Wrong-title candidate exit3/no PNG. Fixture closed. PASS for 220x126 dialog fixture only; actual TB popup/menu, 1x1, minimized window and production replacement NOT RUN. Shared v1 remains canonical until coordinated promotion; do not overwrite or duplicate shared tool. Local report.json retained.

**T01 WGC actual PASS:** shared pinned WGC v1 captured own GRMAUTO04 TB window at 1010×761, 3 frames, inspected 4563 objects and scene; [scope](../../../tools/gm26/imagery/native-tiff-probe/README.md). No popup/shape export or Buldozer proof; keep identity guards and no focus assumptions.

**T01 Shapes actual:** [result](../../../docs/map/T01_NATIVE_SHAPES_RESULT.md). Reuse verified semantic route File→Export→Shapes; dynamic Objects ID−3 only with exact verified menu layout and current foreground. Actual dialog Export shapes to shp file, Document, filename ValuePattern exact readback, Ok InvokePattern once, native Export SHP - DONE!; close exact own success modal by fresh ID and Unicode name (UTF8 action). Exported all four files; 2/20, Δ max 6.551µm, ID/ORDER preserved, strict DBF/CRS gate partial. No repeat unchanged export, no PrintWindow. Untitled popups use UIA, no desktop capture fallback.
