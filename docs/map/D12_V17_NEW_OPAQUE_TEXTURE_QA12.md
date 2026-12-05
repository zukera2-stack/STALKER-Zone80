# D12 — QA12: new generated opaque seamless duckweed on original v17 MLOD (2026-12-05)

## Purpose
Integrate the newly generated duckweed-on-dark-water RGB texture into an isolated native Arma 3 test PBO, with no alpha transparency, without touching accepted v17 / WRP / production map.

## Original art & texture preparation
- Input generated PNG: `плотный_ковёр_из_ряски_на_тёмной_воде.png`, 1254x1254 RGB; transferred to Windows intact. Windows source `D:\Zone80\Duckweed_V17_NewOpaque_LocalQA12\source_original_1254.png`, SHA256 `E471F1D2102A7DB7E9162709E2A12FA898D87D9C795BBD6C7BFFDBE4AD25280A`.
- Derived isolated test texture `duckweed_seamless_2048_opaque.png` is resized 2048x2048, seam-feathered across 128-pixel borders, RGBA alpha exactly 255 everywhere. Both opposite edge pixel arrays are byte-identical by audit; this meets periodic edge color equality, not a fully validated visual seamlessness test. SHA256 `6562AF61721DACC1F3CB783B05FF3641205B2D537373569FF48940A713ED9A2E`; 8,107,638 bytes. Created from generated user-approved image (not QA06b opaque/alpha).
- Converted using native Arma 3 Tools `ImageToPAA.exe`: `source\z80_dw_opaque12\data\duckweed_ca.paa`, 3,107,001 bytes, PAA format code 0xff05.

## Model / addon
- Addon source `D:\Zone80\Duckweed_V17_NewOpaque_LocalQA12\source\z80_dw_opaque12`, 23 MLOD originals from v17, 29,600 faces; every P3D differs from accepted v17 only by replacing its linked texture path once per face. Geometry/UV/normals/material/LOD tags unchanged byte-for-byte; source generator `D:\Zone80\MAKE_V17_OPAQUE_QA12.py`.
- Required stock v17 addon SHA256 `822B7638D3FD2A2DC85FB993A88AF4B787576380A5C55801CA96BEBD63FF0070`.
- Native AddonBuilder `Build Successful`, `@Zone80V17QA12\addons\z80_dw_opaque12.pbo`, 9,105,635 bytes, SHA256 `218C6186BE353FBFB2E593D94176373B181E56DCF796FF1287296534B63D7106`. Builder `BUILD_QA12.ps1`; native `-packonly`, separate namespace; not production.

## Native Arma 3 QA
- Mission `QA_V17Opaque12.zone80`, cloned from previous QA11 three-way comparison with the middle variant replaced by `NEW_OPAQUE_TILE12`. Three modes: 0 STOCK_V17, 1 NEW_OPAQUE_TILE12 (initial selected), 2 ALPHA_QA09. Includes NEXT / PREVIOUS TEXTURE, HEIGHT +/-, WAVES on/off, SCREENSHOT, FREE CAMERA.
- Launcher `START_QA12.ps1` or `START_QA12.cmd` guarded against multiple Arma processes and checks pinned stock and QA12 PBO hashes.
- Game launched successfully PID **17936**, left open for user inspection, responding=True. Log `D:\Zone80\Duckweed_V17_NewOpaque_LocalQA12\profiles_qa12\arma3_x64_2026-12-05_22-17-21.rpt`:
`22:17:54 "Z80_QA12_READY world=zone80 counts=[23,23,23] modelHeights=0.035 stock=STOCK_V17 control=NEW_OPAQUE_TILE12 alpha=ALPHA_QA09 waterSample=true"`.
No missing model/texture/material, error in expression, or QA12_ERROR matches at initial launch.
- **Visual texture fidelity in-game not yet owner approved**. Do not equate QA_READY log with visual acceptance. Game explicitly left open; do not close while owner is inspecting.
