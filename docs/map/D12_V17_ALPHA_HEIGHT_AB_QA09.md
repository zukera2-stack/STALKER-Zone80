# D12 — QA09 stock-v17 vs transparent-v17 height A/B (2026-12-05)

**Status:** exact source parity PASS, native PBO build PASS. **Arma runtime NOT RUN (two other users' simultaneous Arma processes busy).** Candidate not visually approved.

**Hypothesis:** original v17 places floating duckweed at 0.035m absolute over sea level 0. At this height the surface may visually cover parts of cutout leaves, especially under waves. But this is *not established* as actual cause of failed QA08 image; an apples-to-apples height and alpha A/B is necessary.

Windows candidate: `D:\Zone80\Duckweed_V17_HeightAB_LocalQA09`.
Source generator: `D:\Zone80\MAKE_V17_HEIGHT_AB09.py`.
PBO: `@Zone80V17HeightAB\addons\z80_dw_alpha09.pbo`, SHA256 `07F5625E393EA899C9AD057ED04F340AC60078E1EB65160106F95C9A6E445D2C`. AddonBuilder native output: **Build Successful**.

Independent exact geometry, face and UV readback: 23 original P3D meshes, 29,600 faces and 29,600 texture pointers. For the new model the only changed P3D value is texture reference, from `zone80_duckweed_v08\data\duckweed_dense_ca.paa` to `z80_dw_alpha09\data\duckweed_ca.paa`; all vertex positions, UVs and material pointers remained unchanged. Accepted alpha PAA SHA256 `7942DE8877F827BC2E2129169E520B66C60845C7BBD16462CFBCC960C33F5E4F`. Stock v17 PBO SHA256 `822B7638D3FD2A2DC85FB993A88AF4B787576380A5C55801CA96BEBD63FF0070` is copied into isolated test mod, also original v08 base textures and RVMAT unchanged. No production WRP or PBO modified.

New mission `QA_V17HeightAB.zone80` loads original stock and transparent models separately and switches via action menu, hiding one set at a time. Transparent version height levels in meters: `[-0.035,0,0.035,0.08,0.15,0.25]`, initial 0.035. Other actions: toggle engine waves 0/0.3 (same v17 setPosASLW logic), free camera, map teleport. Distances can be compared from the same camera, without texture-name collision.

Launch with `D:\Zone80\Duckweed_V17_HeightAB_LocalQA09\START_QA09.cmd` or `START_QA09.ps1`. Launcher validates PBO hashes and prevents parallel GPU game launch or modification of other agents' game processes. Actual launch attempted, guard returned busy PIDs 28688 (SAM60C_animation librarian) and 28952 (ZPBVIEW049S building). **No game process was stopped, and QA09 not launched.**

Check RPT after launch for `Z80_QA09_READY world=zone80 stock=23 transparent=23`, `Z80_QA09_MODEL_FAIL` zero, `Z80_QA09_MODE`, `Z80_QA09_HEIGHT`. Visually compare identical position at 0.035, -0.035, 0, 0.08, 0.15, 0.25; if new alpha works at +0.08 or +0.15 but not +0.035, surface overlap is implicated. If always missing despite high z, investigate AlphaTest128 and mip/alpha conversion instead.

**Do not claim game outcome based on native PBO build.**