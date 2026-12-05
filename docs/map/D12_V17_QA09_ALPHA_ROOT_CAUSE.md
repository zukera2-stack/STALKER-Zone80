# D12 — QA09: root-cause analysis of failed transparent duckweed (2026-12-05)

## Outcome
**Strong evidence that the texture alpha mask is defective.** The height-below-water hypothesis is not supported by the current record; it cannot yet be ruled out universally, but QA09 tested several elevations and user reported transparency was still not working.

## First-party local checks on Windows
- Original pinned source: `D:\Zone80\Duckweed_Native_QA_669930cc71cd49888a382e736c23cb47\duckweed_source_co.png`, 2048² RGBA; alpha 255 on **100%** of pixels. Approximately **95.825%** of original image pixels have the green channel > red+10 and blue+10 and max RGB>45. Original photograph/texture has no existing independent water/background cutout mask.
- Accepted QA06b transformed PNG: `D:\Zone80\Duckweed_V17_WaterShore_LocalQA06b\source\z80_dw_layers06\data\duckweed_water_ca.png`. Alpha<=12 **6.8243%**, alpha>=128 **81.7799%**, alpha mean 205.78. Color-based mask mistakenly treats dark-green leaf/vegetation as a proxy for background.
- Simulated **box-filter** mipmap (NOT actual PAA mip decoding) shows alpha>=128 at level 2048=81.78%, 1024=83.18%, 512=85.68%, 256=91.23%, 128=96.89%, 64=98.66%, 32=99.41%. Thus transparency holes collapse dramatically with distance under threshold-based AlphaTest128.
- For alpha<=12, 15,492 disconnected gap regions; only 2.38% of total image pixels belong to individual gap regions >=100px. At threshold alpha<=127, 27,041 disconnected regions; large gap regions occupy 9.964% of image. Many cutouts too small to survive mip filtering.
- Compared original, QA06b and QA09 PAA headers: all are type `0xff05` and contain GGATGALF with flag 1. Thus the new texture is formally PAA-with-alpha but its alpha contents do not supply clean cutout coverage. Bohemia file-format docs recommend alpha FLAGTAGG=2 on textures with 1-bit alpha to avoid mip ghost outlines; not yet tested on these candidates.
- Native RVMAT: `renderFlags[]={"NoZWrite","AlphaTest128"}`; actual model references and RVMAT paths correct. QA09 model faces=29,600, all original geometry/material/UV equivalent to stock; original and transparent models separately referenced, spawned 23+23 in Arma.
- QA09 game log `profiles_qa09\arma3_x64_2026-12-05_20-57-26.rpt`: `Z80_QA09_READY world=zone80 stock=23 transparent=23 z=0.035 water=false`. Subsequent user interactive log records height changes +0.08m, +0.035, 0, -0.035 under calm and wavy conditions, plus variant toggles; no model/texture errors. User reports transparent duckweed not working. At launch player ground location is not water (`surfaceIsWater [36180,4500] false`); model coverage sampled elsewhere on water.

## External references
- Bohemia Interactive PAA file format https://community.bistudio.com/wiki/PAA_File_Format — Alpha FLAGTAGG and 1-bit alpha mip issue.
- Bohemia RVMAT basics https://community.bistudio.com/wiki/RVMAT_basics — AlphaTest128 threshold, NoZWrite Z buffer behavior.
- Bohemia ImageToPAA https://community.bistudio.com/wiki/ImageToPAA — proper conversion of PNG+alpha.
- Official forums caution on alpha sorting https://forums.bohemia.net/forums/topic/244092-merging-sections-in-models/.

## Corrective recommendation
1. STOP recycling the QA06b RGB-luminance threshold as a 'leaf mask'. It does not segment plants from background.
2. Produce a genuinely spatial/leaf-shaped separate cutout mask, with large enough water gaps (not arbitrary global opacity reduction), retaining original RGB and original v17 MLOD UV/geometry.
3. Test binary alpha with correct PAA alpha/mip handling and small candidate RVMAT alternatives in isolated PBOs; simultaneously test actual PAA mip coverage and in-game appearance. Compare stock v17 / masked v17 at same z and waves in one mission. AlphaTest is *not* translucency blending.
4. Preserve old accepted v17 SHA256 `822B7638D3FD2A2DC85FB993A88AF4B787576380A5C55801CA96BEBD63FF0070` and production WRP untouched.

**No new PBO built as part of this root-cause audit. Visual proof of correction pending.**
