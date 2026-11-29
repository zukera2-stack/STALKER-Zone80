---
name: zone80-sector-pipeline
description: "Plan deterministic sector jobs, coordinate conversion, seams and output validation for one Zone80 world."
---
# Sector pipeline

**Наследование (метод, не допуск):** сначала [AGENT_START](../../../AGENT_START.md), [PROJECT_DECISIONS](../../../docs/PROJECT_DECISIONS.md), [AGENTS](../../../AGENTS.md), current_package и верх Issue #42. Этот skill не задаёт свою очередь и не расширяет полномочия; старые Current/Next, датированные разрешения и команды — только исторические методы/доказательства. При расхождении действует корневая иерархия; не выполнять затронутую операцию до сверки.


**Действующие правила 29.11.2026:** [PROJECT_DECISIONS.md](../../../docs/PROJECT_DECISIONS.md) + [AGENT_START.md](../../../AGENT_START.md) + current_package. S04_03 10240m square, 512²/20m, EPSG:32635 approved; CC03 queue 64/one authorized/zero complete; never widen scope automatically. Исторические checkpoints ниже — справка, не задания.
Read docs/map/MAP_003_GRM_AUTOMATION.md, docs/automation/WORKER_CONTRACT.md, docs/map/MAP_003_GM26_TILES.md, Issue #42 and historical Issue #13. 
- Current real scope: S04_03 only; approved production grid in config/terrain_extent.json. Historical 1920m/EPSG:32636 reference only.
- Future target: 81920m, 4096x20m, 8x8 sectors each 10240m. Do not generate all sectors. Synthetic two-neighbor fixture is historical; repeat only for changed inputs or a concrete regression. Real two-sector expansion requires gate. One eventual world not 64 WRP.
- Use canonical projected coordinates, world-local offsets, half-open core ownership (outer boundary explicit), halo for cross-boundary geometry and algorithm radius; canonical IDs and deterministic seeds, no simple coordinate rounding dedup. Road segments clipped with stable IDs; crossing features and placements ownership explicit. Validate north/east axes, grid centers/corners, seams, rotation, scale, relative/absolute height; TB XShift=200000 applied once only where format contract proves it. Never apply to raw UTM twice.
- Pin source snapshot, generator/config hashes, assets and transformation version. If GRM independent sector output not deterministic or seam-safe, BLOCKED; use common-source generation or propose limited adaptation after approval.
- Keep facts, procedural proxies, gameplay layers separate; no building placement. Separate line/polygon/point and material Unknown. GM-only height authority; no NoData filling or seam interpolation.
- Native TB import only per current #42 gate, only the current approved isolated TB operation. No WRP/PBO/Stage 002. Produce reports with hashes, boundary tests, measured resources.

## CC-03 implementation checkpoint
Use tools/automation/cc03 (see docs/automation/CC03_RESULT.md) for synthetic logical planning; reuse existing tools/validation/build_sector_manifests.py. The prototype uses exact integer mm translation against a synthetic origin, half-open core including exclusion of maximum world bounds, conservative clipped halo, exact rational segment seam events, collinear review, stable point IDs and dirty-set detection. No native clipping/placement, CRS transformation, actual height seam, seed generation or Worker submission yet. Production origin/CRS approved; adjacent-sector halo/seam and scheduling pending.
