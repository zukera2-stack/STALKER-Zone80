# D12 — QA06b Water+Shore actual native result (2026-12-05)

**Status:** isolated PAA/PBO build and real Arma 3 mission load PASS; **owner visual acceptance PENDING**. Production Zone80/v17/Wide24/QA05 untouched.

## What was corrected
- Transferred byte-identical verified QA06 code to Windows from the prior QA05 source via 36 guarded diffs, verified builder SHA256 `C0A4F58967F880B7A74F050258A959EABAEC43E3853E215EEDBF7D8080238393`.
- Original QA06 failed *correctly* before PBO with `cutout ineffective: over 88% of water pixels still opaque`. Failure remains recorded in separate `D:\Zone80\Duckweed_V17_WaterShore_LocalQA06` source stage; it is not promoted.
- QA06b source: `D:\Zone80\Duckweed_V17_WaterShore_Source_20261205\build_qa06b.py`, separate launcher `BUILD_AND_VIEW_QA06B.ps1`. Replaced over-protection of dark green with brightness-dependent protection `smoothstep(45,108,hi)` and adaptive brightness ramp from `percentile24-35` to `percentile24+20`. Real original PNG SHA256 `427B79E74263D519E3D13C74548279358C6E6D2CB1A3AC65CC33C41B73B77CD8`.
- On the actual original 2048² image the resulting water alpha has 6.8243% alpha<=12, 11.3958% intermediate, 81.7799% alpha>=128. Opaque-black samples: zero. *This is visual QA candidate, not promise that every dark shape is correctly recognized as water.*
- Separate water and shore materials retain accepted v17 shader and AlphaTest128; no unsupported native water shader claim. Water 600.488 m², narrow shore 18.1182 m² (compared previous QA05 land 29.2346 m²); removed 11.1164 m² unnecessary inland carpet, face-counts water 49,128 / shore 2,196; total 33 water +9 shore P3D models. Geometry partition discrepancy 2.27e-13 m².

## Native result
- Isolated output: `D:\Zone80\Duckweed_V17_WaterShore_LocalQA06b`.
- Both `duckweed_water_ca.paa` (4,542,918 bytes) and `duckweed_shore_ca.paa` (4,385,117 bytes) converted using actual Arma 3 Tools ImageToPAA.
- AddonBuilder `Build Successful`. PBO `@Zone80DuckweedLayers06\addons\z80_dw_layers06.pbo`, SHA256 `53DB59AC3730546811B366F841A8B99B772E3829B1913746F04CB39B01B52505`.
- Arma 3 PID 29212 at the time of test, test mission `QA_DuckweedLayer06.zone80`, RPT `profiles_qa06_view\arma3_x64_2026-12-05_19-28-33.rpt`, marker at 19:29:08 `Z80_LAYERS06_READY world=zone80 water=33 shore=9 total=42`.
- Independent `VERIFY_NATIVE_QA06.ps1 -Output ...QA06b` PASS: 33 water, 9 shore, 42 total, addon-specific errors 0 and PBO hash exact. Left game open for owner.
- Safe viewer relaunch in isolated candidate: `START_VIEW_QA06B.cmd`; refuses to interrupt a running game or rewrite PBO.

## Remaining
Owner inspect at shoreline: whether *black interior texture gaps* now reveal water, dark fringes/mips, narrow shore vs ugly land carpet, and wave/view-distance behavior. Do not promote until visual signoff, multi-cell seams/performance and potential collision gates. No main map WRP/PBO changed.