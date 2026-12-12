# Project reference library

**Действующие правила 29.11.2026:** [PROJECT_DECISIONS.md](PROJECT_DECISIONS.md) + [AGENT_START.md](../AGENT_START.md) + current_package. Library archives/mirror are not the current queue. Current GitHub main and latest explicit owner decision win. Do not discover cloud copies when accepted local file is available. Исторические checkpoints ниже — справка, не задания.
**Действующий регламент D11:** [AI_WORKSPACE](AI_WORKSPACE.md). GitHub — код, задания, инструкции; Library — справочники и разрешённые snapshots; рабочие данные и QA остаются локально. Не предполагать автоматическую синхронизацию или доступ другого агента.

Two distinct locations serve different purposes:

- **GitHub repository:** `zukera2-stack/STALKER-Zone80` is the canonical, version-controlled source for code, tasks, agent instructions, approved schemas and sanitized documentation.
- **Personal ChatGPT Library:** `/Арма/STALKER-Zone80/` contains snapshots of the owner's reports, research and draft model configurations. It is **not automatically synchronized** to GitHub or automatically available to Cursor.

## Library folders

| Folder | Contents | Sensitivity |
|---|---|---|
| `01_Исследование` | Deep Research 2026-11-22, original project plan | Research, not in-game test evidence |
| `02_Агент` | Historical project skill, copy of AGENT_START and navigation index | If conflicting, prefer current GitHub entrypoint |
| `06_База_знаний_инструменты` | Проверенные рабочие маршруты инструментов, актуальное GitHub-зеркало | Справка, не расширяет допуск |
| `03_Отчёты` | Environment and GRM memory audits from 2026-11-21, Task001 ZIP, prototype config and draft GRM project | Local machine paths and unverified drafts; **do not upload publicly without review** |

## Retrieval order for a new engineer

1. Start [AGENT_START.md](../AGENT_START.md) and read [AGENTS.md](../AGENTS.md).
2. Check [docs/BASELINE_FROM_PRIOR_REPORTS.md](BASELINE_FROM_PRIOR_REPORTS.md) rather than treating prior "OOM" as established.
3. If access to personal Library is authorized, read `03_Отчёты/GRM_MEMORY_AUDIT.md` and `ENVIRONMENT_AUDIT.md`; do not assert local read if access is absent.
4. Keep important new public, sanitized conclusions in GitHub, raw evidence in local ignored reports and explicitly authorized artifact transfers, and link to relevant issue/pr with SHA.

## Document authority

A historical report proves what that report observed, not the current installed state. A passing CI validates config and small scripts only; it does not prove the WRP generation, model permissions, or game loading. When uncertain, label claims PROVISIONAL / NOT TESTED. Agent workflow described by root AGENT_START.md.

## Owner artifact register — 2026-11-25
Files delivered in conversation (not claimed copied to personal Library or local Cursor): Zone80_base.grma3a, Zone80_inventory.json, Zone80_v02.grma3a, Zone80_Config_Preflight_v03.zip and prior editor-only copies. Exact hashes and scope in [owner preflight](map/GRM_OWNER_CONFIG_PREFLIGHT.md), [inventory](map/GRM_LOCAL_INVENTORY_RESULT.md), [roundtrip](map/GRM_STUDIO_ROUNDTRIP.md), [v03](map/GRM_CONFIG_PREFLIGHT_V03.md). If unavailable request owner copy; no blind download or public upload. GIS audit ZIP names and hashes in [checkpoint](map/MAP_003_CURRENT_CHECKPOINT.md) linked reports. This is a register, not a file transfer.

## Persistent GRM toolchain and input snapshots (owner request, 2026-11-25)
Actual copies saved in personal ChatGPT Library under `/Арма/STALKER-Zone80/`, confirmed by successful uploads and recursive library listing. This supersedes the earlier register-only paragraph for these named files. Do not confuse personal Library with Project attachments or automatic Cursor access. No public binary/GIS redistribution; rights checks still apply.

### 04_Инструменты_GRM
| Exact filename | SHA256 |
|---|---|
| dotnet-sdk-10.0.404-linux-x64.tar.gz | c0610757a818fde4b960d27a0ac421f273068a05dc5ec7abafc01dbf84e9cb4d |
| dotnet-sdk-10.0.403-linux-x64.tar.gz | cd7224fe8e8ba57c15f1601439ff8785a1a72b54ae5c89dd5302a32dcfbddf18 |
| ArmaRealMap-2aef2040836daa11a8a368bb0c7f9ecd8f405d65.zip | 00c0ea9ae0d996df3476cd64117ca1c35de55caaf8554067e469008e03e9e3e0 |
| Zone80_NuGet_Offline_20261125_160739_4fc541e1.zip | 1227f3314680fbd103ea74fbf57c2e4a6c0f840b05d90836c6a7d63929a1b250 |
| Zone80_Arma3_Offline_20261125_164834_94b29532.zip | 87c01ec5ec21650af66eb2c5c5d090420913501ac3295eb9bbc798779161ce69 |

Use SDK 10.0.404; 10.0.403 reserve only. Second package archive includes the pinned BIS source; keep both feeds and validate manifests/lock before offline restore. Also saved Zone80_CC05E_source_transfer.md (original project code/log text, canonical source is Git). [SDK intake](automation/CC05C_ENVIRONMENT.md), [core build](automation/CC05C_RESULT.md), [Arma3 build](automation/CC05D_RESULT.md), [parser review](automation/CC05E_RESULT.md).

### 05_Входные_данные_GRM
| Exact filename | SHA256 |
|---|---|
| Zone80_base.grma3a | df349cf5fa8fec39f85d510c5b3127c533f586208752b3dbf483efa2753e920d |
| Zone80_inventory.json | bced5f4e610ef0c3667f1f91f6dd2016e5f0223fb147f5986664c17d9493668e |
| Zone80_v02.grma3a | 84e0cdee7501b7e9f01cc92b6635c70e8d6503f591e0b1a0ffffef2a2d6bf41a |
| Zone80_Config_Preflight_v03.zip | 5c1acdf80eaa5e0fd61adddd41845946e8df6e994881c16faaaf2a20cdbee90a |
| MAP-003-Pripyat-verification(1).zip | 457f1fdb363d0f586ef3fde82cec4f407784f1ab68af867e099c1bac84e72869 |

These are private review/diagnostic inputs, not approved release assets or full GM coverage. Historical ASC 629 NoData, no repair. Never transfer original Arma binaries into Git.

### Agent retrieval
Start with current GitHub main AGENT_START and exact task branch HEAD. If authorized, browse personal Library at the exact folder above or search exact filename in Library; select matching file snapshot, download/materialize original bytes into isolated scratch, compare SHA256 before extracting. If not accessible, owner attaches the file from Library or downloads it to local Cursor workstation; do not claim a successful attachment or re-download automatically. SDK tarball and source ZIP are large; reuse existing verified extraction rather than unnecessary duplication. Verify safe archive paths, manifests and transitive lock, extract BIS into the matching GRM submodule path only in isolated copy. Never use P: as build target. Actual saved names/sizes confirmed by listing; SHA values measured on original mounted files, not separately re-read stored copies. All canonical code and sanitized logs in Git. No files auto-synced across agents or to external services.

## CC-05F model cache
`/Арма/STALKER-Zone80/05_Входные_данные_GRM/modelinfo.json` — 72129 bytes; SHA256 `1177ec6d4618f198bd40f79880d3434ecbd7e0b8414881e23159c3e2a4cd9e94`. Upload succeeded and recursive listing confirmed. Obtain original authorized Library copy, verify hash; do not publish raw cache. 491 entries, only 163 v03 a3 paths selected; no runtime approval implied. [CC05F result](automation/CC05F_RESULT.md).

## Resume after CC-05P (verified Library listing, 25.11.2026)
[Historical CC05Q handoff](automation/RESUME_CC05Q.md) and root GitHub AGENT_START take precedence over historical copies of AGENT_START/START_АГЕНТ/SKILL in Library. Exact private paths under 02_Агент: Zone80_CC05J_source_transfer.md, Zone80_CC05K_source_transfer.md, Zone80_CC05L_source_transfer.md, Zone80_CC05M_source_transfer.md, Zone80_CC05N_source_transfer.md, Zone80_CC05O_source_transfer.md, Zone80_CC05P_source_transfer.md. Listing confirmed these seven entries and all five toolchain archives plus six input snapshots above; no independent byte rehash in this handoff. Source transfers are backup text; GitHub source/log blob IDs and reports remain canonical. Prior H/G/F transfer ZIPs are not confirmed in current Library listing, do not assume unavailable chat attachments are persistent. Historical CC05P code: tools/automation/cc05p, PR #47 (integrated via #52); not the current runner. Exact inner v03 filename Zone80_v03_EDITOR_ONLY.grma3a, SHA256 418a6b1db5493c8b9f89f288024a769522f568483a5e614383d934506e7a941e. BIS pin 5e406d5021ba19ced8babcadd89ed26119f71f48. Reuse offline packages and verified scratch if present; rebuild from reviewed snapshots when necessary. No redistribution of owner assets.

## База знаний по инструментам — 29.11.2026
В существующей personal ChatGPT Library реально создана папка `/Арма/STALKER-Zone80/06_База_знаний_инструменты/` и загружен `ZONE80_TOOL_KNOWLEDGE.md` (21193 B, SHA256 исходного экспортированного snapshot `fe5ec89e40e7e3513938b783cbd06f4f22970fca56a64782987757c7416c0a03`; upload и listing/readback успешны, stored bytes отдельно не rehash). [GitHub-зеркало](TOOL_KNOWLEDGE.md) — для агентов без доступа к Library. Начинать с AGENT_START/AGENTS/current_package/Issue #42, затем база + нужный skill. Новый доказанный метод фиксировать в профильном skill, зеркале и Library snapshot; обновлять здесь дату/хеш. Не использовать библиотеку как live checkout, замену разрешённому каналу передачи или самостоятельный источник текущего задания. Не предполагать автоматическое подключение Library к Project или Cursor.

Обновление 29.11.2026: база знаний дополнена native GRM satellite seam probe (commit b1b241190f65f63d642d55ac7ea70b3ff97eaff7). Library snapshot заменён по прежнему пути, 21956 B, SHA256 экспортированного snapshot c30f9a5a0ee06cc5c44c55834a19fadcb2f9a627d9cc5742f8a5976d85330a7b; upload и совпадение полного текста с GitHub проверены.

Обновление 29.11.2026: добавлен общий WGC tool по пути владельца (commit 0a474d88759f08a1ab3781e58da3cd6af548484e). Library snapshot заменён по прежнему пути, 25128 B, SHA256 экспортированного snapshot 2e4c244896afe2a8e33193bc421cdc4f155d127e857415874c70b04d9ee7b6ea; upload и совпадение полного текста с GitHub проверены.

Обновление 29.11.2026: добавлен native TIFF probe и actual WGC TB (commit 0f5f923a94ef1a62fa3135475c2c109de0457008). Library snapshot заменён по прежнему пути, 26135 B, SHA256 1652abe4d481c273f1a6f6850d7bcb2447542de64599d00b241fc2b50514ded2; upload и совпадение полного текста с GitHub проверены.

## Правило наследования ссылок справочника
Пути в TOOL_KNOWLEDGE с исторической feature-веткой обозначают исходное доказательство, не рабочую ветку. Для исполнения открыть тот же относительный путь в актуальном main и проверить SHA/контекст; если не совпадает — STOP конкретной операции. Библиотечные копии не переопределяют root AGENTS, даже при совпадающем basename.

## Repository reference for the terrain channel revision

The repository copy of [TOOL_KNOWLEDGE](TOOL_KNOWLEDGE.md) contains 26773 bytes with SHA256 `61ce33a323a35b524783c89633db5b284f8ddf0e49f6989094cfd3b941c8bbaa`. The following Library inventory records the earlier snapshot. Synchronization of that external copy has not been verified.

## D11 — общий индекс материалов (read-only metadata snapshot, 29.11.2026)

GitHub main — live authority; Library AGENT_START is a redirect, previous entry preserved as AGENT_START_HISTORICAL_20261122.md. Library mirror re-read from stored bytes and verified against merged #55 main. Exact snapshot bytes 26529, SHA256 1a160fbabc095c1b19fcbeeaed0e46d58708e75251579498cdc58c38c8e22cba. The 70-file inventory below is a metadata snapshot, not an assertion that every file is downloadable or approved for use. No automatic transfer or duplicate copies. README and nested START_АГЕНТ now prepend canonical redirects, original text retained below historical marker; old skills and v01–v07 snapshots are not live assignments. v04 exact named file was not listed; v02 was listed, materialization blocked in previous Project-context check. For GIS/Worker use existing local source-cache.json (4) and sector-queue.json (64/1 authorized), accepted stage receipts and asset catalog, not a second index. Local worktree is separate from original dirty checkout; its location is recorded locally, not public.

| Library relative path | Bytes | Role |
|---|---:|---|
| 01_Исследование/deep-research-report-2026-11-22.md | 44478 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 01_Исследование/PLAN_STALKER_ZONE80.md | 12209 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/probe_cursor_globalmapper.ps1 | 11249 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/SKILL_STALKER_ZONE80.md | 8320 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/START_АГЕНТ.md | 2309 | HISTORICAL_WITH_REDIRECT |
| 02_Агент/TASK_CURSOR_001_GM_ENV.md | 5202 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/VEGETATION_SUCCESSION_POLICY.md | 5665 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Windows Shell/Probe-Windows.ps1 | 3371 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Windows Shell/REPORT_TEMPLATE.md | 653 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Windows Shell/SKILL.md | 20085 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Windows Shell/windows-shell-skill.zip | 10143 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Zone80_CC05J_source_transfer.md | 33219 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Zone80_CC05K_source_transfer.md | 26391 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Zone80_CC05L_source_transfer.md | 22494 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Zone80_CC05M_source_transfer.md | 28859 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Zone80_CC05N_source_transfer.md | 21826 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Zone80_CC05O_source_transfer.md | 56141 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Zone80_CC05P_source_transfer.md | 52697 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/G2/export-imagery.gms.example | 861 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/G2/imagery.profile.json | 920 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/G2/qc_imagery.py | 5224 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/G2/test_qc_imagery.py | 2119 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Bridge-Client-v01.py | 2851 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Bridge-Client-v02.py | 3597 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Bridge-Client-v03.py | 3584 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Bridge-Client-v04.py | 3602 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Bridge-Client-v05.py | 3602 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Bridge-Client-v06.py | 3625 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Bridge-Client-v07.py | 3602 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Bridge-v01.py | 5507 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Bridge-v02.py | 14911 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Bridge-v03.py | 14965 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Bridge-v04.py | 18683 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Bridge-v05.py | 19153 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Bridge-v06.py | 18831 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Bridge-v07.py | 23466 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Online-Elevation-Probe-v01.py | 5997 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Online-Elevation-Probe-v02.py | 8626 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Online-Elevation-Probe-v03.py | 8216 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/GM-Python-Smoke-v01.py | 1249 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/QC-MAP003-v04.py | 8121 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/QC-MAP003-v05.py | 8197 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/QC-MAP003-v07.py | 8490 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/test_bridge_v02.py | 6015 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/test_bridge_v03.py | 6587 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/test_bridge_v04.py | 5487 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/test_bridge_v05.py | 6444 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/test_bridge_v06.py | 4119 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 02_Агент/Скрипты/test_bridge_v07.py | 5530 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 03_Отчёты/ENVIRONMENT_AUDIT.md | 7701 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 03_Отчёты/GRM_MEMORY_AUDIT.md | 17545 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 03_Отчёты/PROTOTYPE_CONFIG.md | 1548 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 03_Отчёты/zone80_proto.grma3m | 587 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 03_Отчёты/Zone80_Task001_Report.zip | 26200 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 04_Инструменты_GRM/ArmaRealMap-2aef2040836daa11a8a368bb0c7f9ecd8f405d65.zip | 155536706 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 04_Инструменты_GRM/dotnet-sdk-10.0.403-linux-x64.tar.gz | 240199984 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 04_Инструменты_GRM/dotnet-sdk-10.0.404-linux-x64.tar.gz | 243138887 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 04_Инструменты_GRM/Zone80_Arma3_Offline_20261125_164834_94b29532.zip | 27967925 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 04_Инструменты_GRM/Zone80_CC05E_source_transfer.md | 10934 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 04_Инструменты_GRM/Zone80_NuGet_Offline_20261125_160739_4fc541e1.zip | 23548350 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 05_Входные_данные_GRM/MAP-003-Pripyat-verification(1).zip | 229200 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 05_Входные_данные_GRM/modelinfo.json | 72129 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 05_Входные_данные_GRM/Zone80_base.grma3a | 152873 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 05_Входные_данные_GRM/Zone80_Config_Preflight_v03.zip | 15804 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 05_Входные_данные_GRM/Zone80_inventory.json | 181176 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 05_Входные_данные_GRM/Zone80_v02.grma3a | 104153 | HISTORICAL_OR_INPUT_SNAPSHOT |
| 06_База_знаний_инструменты/ZONE80_TOOL_KNOWLEDGE.md | 26529 | REFERENCE_MIRROR |
| AGENT_START_HISTORICAL_20261122.md | 2474 | HISTORICAL_OR_INPUT_SNAPSHOT |
| AGENT_START.md | 1529 | CANONICAL_REDIRECT |
| README_БИБЛИОТЕКА.md | 3359 | HISTORICAL_WITH_REDIRECT |
