# D12 — QA06 Water + Shore / adaptive alpha (2026-12-05)

**Стадия:** программная реализация и независимое синтетическое тестирование завершены; Windows ImageToPAA/AddonBuilder, финальный PAA/PBO, реальный Arma render и визуальное принятие **НЕ проводились** в этом прогоне.

Владелец потребовал убрать грубый land-ковёр, привязать береговой переход к визуалу воды и заменить все чёрные внутренние интервалы водной ряски на прозрачность, затем подготовить PBO. Последняя QA05 действительно оставила около 99.6% пикселей исходного water-слоя непрозрачными, поэтому порог RGB≈0 недопустим.

## Подготовленное

В артефакте текущего чата: `Zone80_Duckweed_V17_WaterShore_QA06_SOURCE.zip` (23 997 bytes), SHA256 `0BF88A203B56CD37480CD038985AB3C6DF2CB8A8768D91B508A48C32BE25E809`. Комплект:
- `build_qa06.py` — читает только PINNED оригинальный 2048×2048 `duckweed_source_co.png`, адаптивно учитывает тёмный процентиль яркости, насыщенность и преимущество зелёного, сохраняет листья, переводит тёмный фон в AlphaTest128; заполняет RGB под низкой альфой цветом ближайших видимых листьев для профилактики тёмных mip-кромок;
- производит `duckweed_water_ca.png` и `duckweed_shore_ca.png`; второй менее яркий и 57% от альфы первого;
- сохраняет принятый материал/шейдер v17, изолированные `water.rvmat` и `shore.rvmat`. **Не является нативным шейдером водной поверхности Arma**;
- сохраняет геометрию water из исходного BankHalf; на сухой стороне оставляет только прибрежную полосу около 0.28 м по горизонтальному расстоянию до воды на исходной нативной сетке 0.25 м, не ограничивая её высотой или уклоном. Прежний land-ковёр отрезается;
- `BUILD_AND_VIEW_QA06.ps1` — проверяет реальные PIN hashes, запускает официальный ImageToPAA (2 PAA) и AddonBuilder в отдельный `@Zone80DuckweedLayers06` без изменения production, затем отдельную Arma миссию с телепортом, камерой и переключателями water/shore/waves **только если нет чужого процесса Arma**;
- `START_VIEW_ONLY_QA06.ps1` — безопасное возобновление просмотра уже собранного PBO по SHA без повторной сборки; `VERIFY_NATIVE_QA06.ps1` — проверка game RPT через ReadWrite shared access;
- `test_qa06.py`, `png_compat.py`, manifest and readme.

## Completed independent QC

Synthetic source poly 4.0 m²: water retained 1.4375 m², narrow shore 0.3725 m², rejected old inland carpet 2.19 m². Zero area balance error. MLOD P3D parser/serializer, UVs and layer references PASS; black synthetic gaps zero-alpha with green leaves surviving; fallback PNG equals Pillow pixel-for-pixel; overwrite refused. Further **23 existing pilot MLOD samples** independent parser readback PASS.

## Native gate (PENDING)

The original source texture is on authorised Windows host, not present in the sandbox. Original SHA256 pin: `427B79E74263D519E3D13C74548279358C6E6D2CB1A3AC65CC33C41B73B77CD8`. All native resources and accepted PBOs remain untouched. `AGENT_START.md` directs Cursor/Codex/authorised local terminal and prohibits Desktop Commander Remote. Therefore it is not truthful to say a native QA06 PBO exists or the water holes are visually fixed.

Run from authorised local terminal after importing the zipped source:
```powershell
py -3.14 test_qa06.py
.\START_QA06.cmd
.\VERIFY_NATIVE_QA06.ps1
```
Output intended at `D:\Zone80\Duckweed_V17_WaterShore_LocalQA06`. Do not promote until original texture alpha, native PAA and game closeup have actually been inspected. Maintain accepted v17/Wide24/QA05 untouched.