# Zone80 — утверждённый укрупнённый план конвейера

**Действующие правила 29.11.2026:** [PROJECT_DECISIONS.md](../PROJECT_DECISIONS.md) + [AGENT_START.md](../../AGENT_START.md) + current_package. Действующий блок 2: восстановление A3-first v04 и оставшиеся vanilla-only gates. Датированные записи — история, не альтернативные entrypoints. Исторические checkpoints ниже — справка, не задания.
29.11.2026. Владелец принял шестиблочный план и дал команду начать этап 1. Этапы плана не равны Stage001/Stage promotion. Существующий Worker и CC03, одна карта 81920×81920 м, 4096²/20м, 64 сектора. Без новых планировщиков и повторных диагностических полигонов.
1. **Геоданные:** единый реестр законных источников, кэш оригиналов, штатный GM экспорт и QC тайла, современная общедоступная гражданская география OSM с идентификаторами/топологией и provenance. Результат — автоматическая подготовка доступных слоёв; неполученные слои остаются BLOCKED. Текущий статус: [S04_03 Stage1](S04_03_STAGE1_GEODATA.md).
2. **GRM:** дороги, вода, поверхности, растительность, поселения и объекты через существующие генераторы и проверенную библиотеку. Результат — полностью подготовленный первый производственный тайл, с отдельным допуском на real placement.
3. **Управление:** один вход, очередь, независимые состояния слоёв, восстановление, остановка, частичные обновления и ресурсы. Использовать текущие Worker/CC03, панель — интерфейс к ним, а не новый scheduler.
4. **Массовое производство:** после приёмки первого тайла и отдельного допуска остальных 63, обработка очереди, проверка 112 стыков и ресурсов. 
5. **Единый мир:** сборка общих растров/векторов и объектов, один Terrain Builder/Mapframe, Buldozer. Не 64 отдельных игровых мира.
6. **Игровая сборка и эксплуатация:** только после отдельного разрешения WRP/PBO, проверка Arma 3, оптимизация и обновление слоёв.
Критерии: реальный производственный результат, измеримый QC, атомарные last-good checkpoints, одна команда, штатные native tools, независимое продолжение доступных ветвей. Не считать file existence, exit0 или read-only metadata доказательством полного производства. Не запускать bulk acquisition, real placement, WRP/PBO, merge или Stage promotion без разрешения.
## 29.11.2026 — начало блока 2
Владелец разрешил начать GRM при незакрытом внешнем блокере архива OSM. [Результат подготовки ресурсов](S04_03_STAGE2_ASSETS.md): точный native v03 catalog, реальный read-only inventory P:, 27 зарегистрированных генераторов, единый stage2_run.py. Это PARTIAL, не принятие готового тайла. Реальная геометрия, маски, runtime/placement и подготовка векторных данных остаётся открытой на момент отчёта.

## Новое решение владельца — векторная основа
Современный OSM вместо обязательного 2021 архива; снимок 2021 сохраняется, вымышленная заброшенная игровая адаптация отдельно. Исключить актуальные военные и чувствительные объекты, не моделировать действующую инфраструктуру. [Фактический результат](S04_03_MODERN_OSM.md): PBF получен, native readback и 197 природных полигонов кандидата. Этапы 1/2 всё ещё PARTIAL по общей автоматизации, полноте, приоритетам и остальным игровым слоям. Один допущенный тайл, не расширять объём автоматически.

## Блок 2 — природные поверхности
[Фактическая кандидатная маска](S04_03_NATURAL_SURFACES.md), 1024²/10 м, native draw и независимый QC PASS. 18.18% с назначенным материалом; wetland hold, неизвестное прозрачное. Пригодность растительности — не размещение. Исторический вход surface_run.py, REVIEW_ONLY/retired. Полная маска и остальные слои PARTIAL.

## Коррекция архитектуры владельцем — native-first
[Аудит скриптов](ZONE80_WORKER_SCRIPT_AUDIT.md). Не расширять самодельную классификацию/маску: GRM штатно применяет конфиги, Default и приоритеты. Worker orchestrates only. После ревизии modern_run.py прошёл native stock render на v03; baseline, не production v04. Следующий пакет — D01/D02 из current_package. Предыдущие candidate masks — review evidence. Не запускать stock gentb вслепую. Все шесть блоков и допуски сохраняются.

## Блок 2 — штатный рендерер
[Фактический native result](S04_03_STOCK_NATIVE_RENDER.md): штатный GRM IdMap/SatMap по точному v03, 1024² opaque, native Default, 24 builders, natural-only scope, repeat SKIP. Custom mask не используется. Не считать полную географию и runtime принятыми; оставшиеся зависимости и игровые слои open.

## Обязательные решения владельца
[PROJECT_DECISIONS](../PROJECT_DECISIONS.md) D01/D02: целевой профиль A3-first v04, без сторонних runtime модов. Штатный v03 render — только технологическое доказательство. Использовать уже выполненный v04 vanilla base/stock audit, не повторять исследование; оставшиеся ice/runtime gates закрывать в рамках vanilla-only.

## 30.11.2026 — close synthetic terrain diagnostic and move to Worker

[Actual own-world mission PASS](../map/GRM_CONFIG_PREFLIGHT_V04.md): 39/39 config and 33/33 points on 11 materials, own ice exact. No further diagnostic polygon expansion. Owner directed integration of accumulated PR57 foundation and focus first S04_03. Next migrate existing Worker/CC03 to pinned owned-ice v04 with separate checkpoint identity, preserve v03 last-good and fail-closed production gates. This is not authorization for real placement, other sectors, production generation or stage promotion. Visual clutter, entitlement, slope physics, residual Binarize diagnostics remain separate acceptance items.

## 30.11.2026 — real first-sector input migration

[Worker migration review](S04_03_WORKER_V04_MIGRATION.md) PASS: existing Worker and native renderer accept exact v04 input on S04_03, separate identity, no rendering or new map. Next bounded first-sector native layer generation with explicit authorization and separate checkpoints. Existing CC03 and last-good preserved.

## 30.11.2026 — actual S04_03 natural mask candidate

[Native v04 render](S04_03_V04_NATURAL_RENDER.md) PASS, existing Worker/Job Object, distinct checkpoint. Natural-only layer generated; no object placement, full geography or production promotion. Next road/hydrography admission and native geometry review on same sector, then remaining authorized layers.

## 30.11.2026 — road and hydrography admission review

[Aggregate native review](S04_03_V04_ROAD_WATER_REVIEW.md) PARTIAL. Bounded water geometry checked, strict explicit-public road admission zero. Existing natural mask preserved; next independent civilian road-source admission and water edge/coverage review before combined native candidate.

## 30.11.2026 — water QC and GM-only integration gate

[Water quality review](S04_03_V04_WATER_QC.md) PASS bounded admitted geometry; no combined mask. Native lake renderer depends on height-mutating builder. Resolve verified GM-origin native lake input or separate terrain-adaptation policy before combined generation; road admission still blocked. Preserve natural layer and original heights.

## 30.11 — owner-approved separate game height copy

[D09](../PROJECT_DECISIONS.md) now distinguishes geographic master and native GRM game derivative. [Actual first candidate](S04_03_V04_GAME_HEIGHT.md): immutable original, 226 changed cells, 2 detected lakes from 9 contours. Resolve lake coverage before combined mask; roads remain blocked. No mass production or placement.

## 30.11 — paired natural/water candidate

[Native pair](S04_03_V04_NATURAL_WATER_PAIR.md) PASS within admitted scope. 2/2 eligible lakes, 7 small contours unresolved; no road admission. Same-run game height/mask checkpoint, independent delta/PNG checks, master immutable. Integrate pair recovery into existing Worker and continue independent vegetation contract review; no real placement or release.

## 30.11 — paired Worker checkpoint

[Pair adoption/recovery](S04_03_V04_PAIR_CHECKPOINT.md) measured, no rerender. Next native geometry-only vegetation closure, D08 policy review and game-grid linkage; no real placement.

## 30.11 — vegetation geometry diagnostic

[Native review](S04_03_V04_VEGETATION_GEOMETRY.md) PARTIAL: five layers measured, 3 invalid polygons; game context not equal to paired grid. Next native lake/elevation serializer and supported polygon validity repair, no placement or release.

## 30.11 — native state and polygon repair

[Actual native state restore](S04_03_V04_NATIVE_STATE_REPAIR.md) PASS local byte-identical package through compatibility adapter; ordered geometry repair PASS in memory. Final native grid differs from intermediate, 24 edge cells changed; integrate same-final-grid mask/state checkpoint and boundary contract, no placement or release.

## 30.11 — owner delivery priority

Stop independent diagnostic variants. [First sector handoff](S04_03_V04_SECTOR_HANDOFF.md) assembled through existing Worker. Next actual TB material bindings and Mapframe import/save/visual; do not replace pair with separate final grid. Road/placement/build gates remain.

## 30.11 — native TB inputs ready

[Native TB materials and elevation](S04_03_V04_TB_INPUTS.md): 19 files, stock GRM LayersCfgGenerator, unified sector offset. No new diagnostic map. Next scoped P installation and real TB import/save/visual.

## 30.11 — native material installation

[Scoped installation](S04_03_V04_TB_MATERIAL_INSTALL.md) PASS, editor ready but not foreground. Next activate own blank editor and native import/save/Mapframe/visual, no further P writes inferred.
