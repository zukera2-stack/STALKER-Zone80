# D12 — QA11 controlled texture-path A/B/C (2026-12-05)

## Purpose
Separate Arma 3 native texture-path/addon packaging correctness from QA06b/QA09 alpha-mask appearance failure. Do **not** assume an RPT success is a visual acceptance.

## Three mutually exclusive, exactly aligned variants
1. `STOCK_V17` — `z80_dw_shore17\models\shore_*.p3d` with original `zone80_duckweed_v08\data\duckweed_dense_ca.paa`.
2. `STOCK_TEXTURE_NEW_PATH` — `z80_dw_control11\models\shore_*.p3d`; the only model change is a new texture ref `z80_dw_control11\data\duckweed_ca.paa`; content is **byte-identical original stock PAA**. **Controls for PBO path, string replacement, mip handling and texture format**.
3. `ALPHA_QA09` — `z80_dw_alpha09\models\shore_*.p3d`, originally built alpha QA09 PAA (QA06b generated transparency). All faces retain exactly the same geometry, UV and material path.

Every mode: 23 models, 29,600 faces, stock vertex positions, UVs and `duckweed.rvmat`; base height +0.035m and toggleable levels [-0.035,0,0.035,0.08,0.15,0.25] on all groups; engine waves 0/0.3 optional. No global shader changes, production WRP or PBO updates.

## Local artifacts
Root: `D:\Zone80\Duckweed_V17_TexturePath_LocalQA11`.
Generation: `D:\Zone80\MAKE_V17_CONTROL_QA11.py`.
Builder: `BUILD_QA11.ps1`. Native AddonBuilder `Build Successful`.
New control PBO `@Zone80V17QA11\addons\z80_dw_control11.pbo`, SHA256 `055B0C2B76747970D10B82B32248E6BC593FBE4EBB8C011A4B00C0E18992388B`.
Stock v17 PBO SHA256 `822B7638D3FD2A2DC85FB993A88AF4B787576380A5C55801CA96BEBD63FF0070`.
Stock PAA SHA256 `1F1BC4EE6E6ED93847FD16AAAACB7A351EB783A743AF07D62AE6794EB61CEC03`.
Alpha PAA SHA256 `7942DE8877F827BC2E2129169E520B66C60845C7BBD16462CFBCC960C33F5E4F`.
Alpha PBO SHA256 `07F5625E393EA899C9AD057ED04F340AC60078E1EB65160106F95C9A6E445D2C`.
All old PBOs are isolated copies with unchanged SHA256.

Mission `QA_V17TexturePaths.zone80`, `START_QA11.ps1`, `START_QA11.cmd`. Actions: NEXT TEXTURE, PREVIOUS TEXTURE, HEIGHT +, HEIGHT -, WAVES on/off, SCREENSHOT current, FREE CAMERA. Records explicit `Z80_QA11_MODE` logs on user action. Only one group visible at a time; all 69 models instantiated, same XY, orientation, z.

## Native test result
Launched Arma 3 PID 30128 with isolated profile `profiles_qa11`; RPT `arma3_x64_2026-12-05_21-41-08.rpt`.
`21:41:42 "Z80_QA11_READY world=zone80 counts=[23,23,23] modelHeights=0.035 stock=STOCK_V17 control=STOCK_TEXTURE_NEW_PATH alpha=ALPHA_QA09 waterSample=true"`.
No missing model/texture error at this stage. **Process left running for user's visual inspection, do not stop automatically.** This does **not** prove any alpha appearance success. Need user visual readout and/or screenshot comparison.

## Interpret
- If 1 and 2 identical visually and 3 differs, new PAA's contents/mips/alpha behavior cause the difference, not addon prefix/path rewriting.
- If 2 differs from 1, debug PBO prefix, texture header, and source reference before adjusting alpha.
- If all 3 same, compare view distance and camera at higher transparency ratios, test actual PAA mip decode and land/water occlusion.
- QA10 had no measured physical wave displacement on Zone80 (`MaxWave=0`) and therefore cannot be used to certify wave sync. The original v17 has no baked water shader on duckweed faces.
