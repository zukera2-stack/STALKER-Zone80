# D12 — QA16 midpoint duckweed tint on fractal island geometry (2026-12-06)

## Status
Native PBO completed successfully and Arma 3 test mission launched. **Visual acceptance pending.** Stock v17, QA13, QA14, QA15, and production WRP were not modified.

## Why this version exists
Visual owner judged QA14 too bright and saturated, QA15 too dark. QA16 precisely blends original *registered* QA13/QA14 bright 1K tile and QA15 dark 1K tile pixel-by-pixel at 50% / 50% to isolate only color value while preserving all frond anatomy and edge tile coordinates. Compared mean RGB of input images:
- Bright: [86.429, 105.233, 19.615]
- Dark: [54.167, 65.433, 8.906]
- Midpoint: [70.298, 85.334, 14.258].
All alpha=255, identical top-bottom/left-right edge samples confirmed; 1024², world repeat 0.16m, existing Normal/Basic RVMAT unchanged. **This is an exact registered color midpoint, not a new artist-generated leaf layout**, so it is scientifically useful A/B control.

## Local pipeline
- Root `D:\Zone80\Duckweed_V17_MidGreen_LocalQA16`.
- Image `duckweed_qa16_mid_tile1024.png`, SHA256 `22CE4D20C902AF678CC0E85E91466F44281F7BD3DD7C8E58357E7597AEB79350`.
- Sources `D:\Zone80\MAKE_V17_MID_QA16.py`; local builder `BUILD_QA16.ps1`; launch `START_QA16.ps1` or `START_QA16.cmd`.
- All 23 MLOD P3D models are **byte-identical to QA15 except ASCII path substitution** of linked PAA `z80_dw_dark15\data\duckweed_ca.paa` → `z80_dw_mid16\data\duckweed_ca.paa`; 29,615 replacements because earlier tiny fringe model restored from baseline. Geometry/UV/fractal holes remain unchanged.
- `ImageToPAA.exe` produced `source\z80_dw_mid16\data\duckweed_ca.paa`.
- Native AddonBuilder `Build Successful`, `@Zone80V17QA16\addons\z80_dw_mid16.pbo`, 6,675,107 bytes, SHA256 `95C3AE5160F4CEF646215F5EF3D8DD4B81164291228E3E9DD95086F13A33C369`.
- QA15 PBO SHA256 `4D0D2D78A6BD5906A348F17D80B7E607CDA96CFC5751B2D6847FCDFE2C2008BC` retained and validated.

## Native Arma 3 QA
- Game PID **25236**, user session left open.
- Profile and RPT `profiles_qa16\arma3_x64_2026-12-06_20-16-12.rpt`.
- Confirmed `20:16:46 "Z80_QA16_READY world=zone80 counts=[23,23,23] modelHeights=0.035 stock=QA14_BRIGHT control=QA16_MID_GREEN alpha=QA15_DARK waterSample=true"`.
- No missing objects, texture, material or script errors at initial QA. This confirms only runtime loading, not visual acceptance.
- A/B/C menu switches same-geometry: **QA14_BRIGHT** (0), **QA16_MID_GREEN** (1, initial), **QA15_DARK** (2). Action menu NEXT / PREVIOUS TEXTURE, HEIGHT +/-, WAVES on/off, SCREENSHOT, FREE CAMERA.
