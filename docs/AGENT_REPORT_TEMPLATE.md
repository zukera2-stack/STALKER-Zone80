# Agent evidence report — универсальный шаблон

**Отчёт по какой Issue:**  
**Название операции / Gate (T0–T5):**  
**Исполнитель и реальная среда (local Windows / GitHub Linux / другое):**  
**UTC время (start–end) и версия ОС / программы:**  
**Git branch / base SHA / exact HEAD SHA / PR (Draft или merged):**  
**Фактический итог:** PASS / PARTIAL / BLOCKED / FAIL / NOT RUN  

> Никогда не переносить `PASS` между самостоятельными программами, площадками, тайлами и видами работ. `NOT RUN` означает отсутствие запуска; `BLOCKED` — доказанный запрет/сбой до нужной проверки. Отсутствие ошибки ≠ PASS.

## 1. Что требовалось и что реально сделано

- Соответствующие **REQ IDs** из `docs/REQUIREMENTS_MATRIX.md`:
- Точная цель и границы (без домыслов):
- Команды **фактически выполненные**, а не предложенные:
- Выполненные шаги:
- **НЕ выполнено** (обязательно):

## 2. Входные данные / происхождение

| Объект | Источник / тайл / лицензия | UTC snapshot | CRS / units / размер | SHA-256 | Проверено? |
|---|---|---|---|---|---|
| | | | | | |

Факт доступности Online Data в конкретной версии Global Mapper: `PASS/NOT RUN/BLOCKED`. Исторический GitHub raster из PR #43 нельзя выдавать за новый локальный output Global Mapper.

## 3. Реальные артефакты и контроль точности

| Выходной файл (путь локально, в Git только метаданные) | Формат | cells / cellsize | EPSG / origin | NoData | SHA-256 | Статус |
|---|---|---|---|---|---|---|
| | | | | | | |

- Для текущего S04_03 по D09: **512×512; 20м; EPSG:32635/EGM2008**, exact shared origin/grid in config/terrain_extent.json and current_package. Старый MAP-003 64×64/30м/UTM36 — только исторический fixture. Для другого разрешённого пакета брать его точный контракт.
- Минимум **пять реальных** контрольных точек: row/col, `E/N`, исходный слой, реальная высота, расхождение; axis/order/center-vs-corner явно описать.
- Диапазон высот / datum / `DSM vs DTM` / наличие неизвестной исторической высоты:
- Фото/скриншоты и условия лицензии (Google 360 — только ссылки):

## 4. Исполняемые процессы и журналы

- Global Mapper EXE/version/license status (факт в GUI vs текст из лога):
- GMS/input/output/checkpoint и **настоящий код завершения**, если есть:
- Terrain Builder workspace/project: новый пустой sandbox **доказан безопасным**? Если нет — `BLOCKED`, не выполнять импорт:
- Логи (relative path/хеш), screenshots и сообщения ошибки; D11 local evidence / manifest / size / SHA256 / доступность разрешённого канала:
- Изменились ли чужие файлы/проект/P:/оригинальные PBO/P3D/PAA? Должно быть **NO**.

## 5. Пооперационная приёмка

| Проверка | Status | Фактическое доказательство / причина отсутствия |
|---|---|---|
| T0 GitHub unit/CI | NOT RUN | |
| T1 Source tile/rights/coverage | NOT RUN | |
| T2 Actual local Global Mapper export | NOT RUN | |
| T3 Grid per current_package / no real NoData / 5 points | NOT RUN | |
| T4 Isolated TB terrain-only import | NOT RUN | |
| T5 Game WRP/PBO/in-game runtime | NOT RUN | (не требуется на MAP-003) |
| Separate OSM building catalog | NOT RUN | (не размещать здания) |

## 6. STOP и решение

- Что блокирует следующий gate:
- Можно ли устранить **одну** конкретную ошибку без смены объёма задания:
- Что нуждается в решении владельца:
- Какие REQ/evidence ledger rows теперь имеют новое подтверждение:
- Следующее **одно** действие, не новый комплекс тестов:
- **Оценка только этого задания:** PASS / PARTIAL / BLOCKED / FAIL / NOT RUN. Общий Stage 001 = PARTIAL до отдельной приёмки.
