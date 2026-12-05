# D12 — QA05 native Windows build and in-game loading (2026-12-05)

**Status:** isolated PAA/PBO native build PASS, Arma 3 test mission loading PASS, **owner visual acceptance PENDING**. Production Zone80/v17/Wide24/BankHalf unchanged.

## Native inputs
- Source archive: `D:\Zagruzka\Zone80_Duckweed_V17_Layers05_SOURCE_CANDIDATE.zip`, SHA256 `59020B3571278AC979207290D008A8BC7012CDB156551A8F84FED193C7E7C6D9`.
- Extracted source: `D:\Zone80\Duckweed_V17_Layers05_Source_20261205`.
- Original source PNG verified SHA256 `427B79E74263D519E3D13C74548279358C6E6D2CB1A3AC65CC33C41B73B77CD8`.
- Accepted v17 and BankHalf source SHA256 guards passed.

## Actual execution
- Synthetic tests PASS.
- Launcher PowerShell preflight initially failed because Windows dropped internal double quotes in `py -c`. Corrected in isolated extracted script; original ZIP unchanged.
- Generated native geometry and two alpha PNGs, ImageToPAA made `water_ca.paa` (3,011,329 bytes) and `land_ca.paa` (2,933,476 bytes).
- 33 water models, 9 land models (42 total). 49,128 water faces, 3,366 land faces. Water area 600.488 m2 and land 29.2346 m2; source 629.7226 m2, area conservation discrepancy ~2.27e-13 m2.
- Native AddonBuilder `Build Successful`: `D:\Zone80\Duckweed_V17_Layers05_LocalQA05\@Zone80DuckweedLayers05\addons\z80_dw_layers05.pbo`, SHA256 `72196D45BE7DB4AB2C7AEA67D520A58BF7E3980CE5001D3ADCF173A175E607E5`.
- Arma 3 PID 3168, mission `QA_DuckweedLayer05.zone80`, RPT `profiles_qa05_view\arma3_x64_2026-12-05_16-22-27.rpt`, 16:23:00 `Z80_LAYERS05_READY world=zone80 water=33 land=9 total=42`.
- Independent RPT/PBO/quantity verification `QA05_GAME_READBACK_PASS water=33 land=9 total=42`, addon-specific errors 0. Script originally failed to read the live RPT due to exclusive file lock; corrected only the verifier to use ReadWrite sharing. Game remained open for owner.

## IMPORTANT alpha visual risk
Pixel analysis of **actual original 2048x2048 PNG** shows `water solid_pixel_fraction=0.99585`, `zero_alpha_fraction=0.0000951`; land solid fraction 0.99381. Thus ~99.6% of water texture pixels are still opaque at alpha>=128. The black-pixel key passed its explicit checks but may make the requested black interior gaps only minimally transparent. Native PAA conversion does not prove meaningful visual improvement. Owner must inspect; if black gaps remain, inspect source actual textures/alpha channel and retune/fix the mask rather than declare the black-gap task done.

## Pending gates
Visual check water/land edge, alpha holes and dark fringes/mips, bank drape, water motion/waves, FPS, collisions and shoreline tile seams. **No production promotion**.