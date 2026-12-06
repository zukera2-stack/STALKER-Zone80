# D12 — QA15 darker duckweed texture on QA14 fractal geometry (2026-12-06)

## Status
**PBO built with Arma Tools, game loaded native Zone80 mission successfully. Game left open for user visual review.** Not marked visually accepted.

## Image and conversion
- Input user-approved generated darker swamp/pond duckweed `плотный_ковёр_тёмной_ряски.png`, original 1254x1254 RGB.
- New tile derived by image resize to 1024x1024 with 48px opposite-edge feathering. Verified opposite rows and columns identical and all alpha values **255** (opaque). Material remains inherited QA14 standard `Normal/Basic`, same `AlphaTest128,NoZWrite`; there is no water painted via alpha.
- Output `D:\Zone80\Duckweed_V17_DarkFractal_LocalQA15\duckweed_qa15_dark_tile1024.png`, SHA256 `72796B9BAB6298513DDBD890EDDB6C4E114FFB78726557557AD1A3E5B792080E`, 1,995,812 bytes. Transferred from chat to Windows with exact SHA256 verification.
- Converted on Windows using official ImageToPAA to isolated `z80_dw_dark15\data\duckweed_ca.paa`.
- UV tiling **unchanged QA14: 0.16m physical tile**, 1024px, ~6400px/m. Original v17 physical geometry, shoreline fractal edge and ~30 water windows remain identical to QA14.

## Models / PBO
- 23 P3D MLODs are **byte-identical to QA14 except for texture path ASCII replacement** `z80_dw_fractal14\data\duckweed_ca.paa` → `z80_dw_dark15\data\duckweed_ca.paa`, verified exact reverse-string replacement in generation script. No UV, geometry, material, normals, or face flag changes.
- Original QA14 PBO SHA256 `5C09D35CDA6C04C5A35F8CE125C5AAA6F15A690E6709BE58963140C63DDA6633` retained in isolated QA15 addon folder.
- Native AddonBuilder `Build Successful`; new PBO `D:\Zone80\Duckweed_V17_DarkFractal_LocalQA15\@Zone80V17QA15\addons\z80_dw_dark15.pbo`, 6,697,046 bytes; SHA256 `4D0D2D78A6BD5906A348F17D80B7E607CDA96CFC5751B2D6847FCDFE2C2008BC`.
- Local reproducible build scripts `D:\Zone80\MAKE_V17_DARK_QA15.py`, `D:\Zone80\Duckweed_V17_DarkFractal_LocalQA15\BUILD_QA15.ps1`.

## Native game verification
- Guarded launcher `D:\Zone80\Duckweed_V17_DarkFractal_LocalQA15\START_QA15.ps1` / `START_QA15.cmd` refuses to start if any other Arma process exists.
- Arma 3 PID **24216**, left open; RPT `profiles_qa15\arma3_x64_2026-12-06_20-07-38.rpt`.
- `20:08:11 "Z80_QA15_READY world=zone80 counts=[23,23,23] modelHeights=0.035 stock=QA14_OLD_GREEN control=QA15_DARK_FRACTAL alpha=QA13_OLD_GEOMETRY waterSample=true"`.
- Three switchable mutually exclusive model groups: **0 QA14_OLD_GREEN** (same fractal geometry, old brighter opaque tile), **1 QA15_DARK_FRACTAL** (new darker opaque tile, default), **2 QA13_OLD_GEOMETRY** (old pre-fractal geometry). Additional HEIGHT+/-, WAVES on/off, SCREENSHOT, FREE CAMERA controls.
- No missing objects, texture, material or script-expressions errors detected at initial load. **No visual user acceptance yet**, photo and gameplay visual assessment required.
- Existing production WRP, original v17, QA13 and QA14 accepted artifacts were not modified.
