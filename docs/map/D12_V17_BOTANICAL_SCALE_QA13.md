# D12 — QA13 botanical UV scale and opaque 1K tile (2026-12-05)

## Decision and botanical references
Accepted user-supplied visual: generated duckweed tile `плотный_ковёр_ряски_на_воде.png` (1254²). Botanical typical `Lemna minor` fronds 2–5 mm (Environment Canada / World Flora Online), with larger `Spirodela polyrhiza` 3–10 mm (Kew / World Flora Online). Representative references: https://www.canada.ca/en/environment-climate-change/services/wildlife-research-landscape-science/biological-test-method-publications/inhibition-growth-freshwater-macrophyte/appendices.html and https://www.worldfloraonline.org/taxon/wfo-0000313527 .

## Image measurement and math
Used original 1254x1254 RGB to measure green-region local distance-transform maxima (HSV green threshold with 17x17 local peak filter), heuristic leaf-feature diameters for `V>=45`: percentiles 10/25/50/75/90 = 13.4/20.3/31.1/41.2/54.5 source pixels. The method is a **feature scale estimate**, not a verified leaf segmentation because fronds touch and shadows intrude.
Resize to 1024² makes median feature ~25.4 pixels, p90 ~44.5 pixels.
- Original v17 P3D UV: one repeat per 2m (UV coordinates based on world x/2, z/2 in 8m chunks).
- Set desired tile world width to 0.16m, UV multiplier **2/0.16 = 12.5x**.
- 1024/0.16 = **6400 pixels per meter**, i.e. **0.15625 mm per texel**.
- Estimated rendered median feature diameter 25.4 * 0.15625 = 3.97mm, p90 44.5*0.15625 ≈6.95mm. Botanical consistency approximate and constrained by artificial generated image anatomy.
- 8m P3D chunk now repeats texture **50 times** per axis; verify temporal aliasing and mipmaps in game.

## Local native source and assembly
`D:\Zone80\Duckweed_V17_BotanicalScale_LocalQA13`
- Image converted to 1024x1024 RGBA, alpha precisely 255, seam-feathered around each pair of edges, opposite-edge rows/columns byte-equal. Source `duckweed_qa13_tile1024.png`, SHA256 `732B07DA4420F2978A9C1AF547262BD1C48F65BD7B0C49923085217F23815B38`. Image assembled from accepted source, not AI regenerated.
- Models `source\z80_dw_botanical13\models`: 23 P3D from exact original v17, 29,600 faces. UV adjusted **both on per-face refs and in the #UVSet# tag**; 113,936 UV corner pairs multiplied by 12.5. Geometry, winding, flags, normal, material, and visual LOD held otherwise unchanged. Only PAA link changed to `z80_dw_botanical13\data\duckweed_ca.paa`; original source generator `D:\Zone80\MAKE_V17_BOTANICAL_QA13.py`. Material `zone80_duckweed_v08\materials\duckweed.rvmat` retained.
- ImageToPAA native conversion and AddonBuilder native `Build Successful` using `BUILD_QA13.ps1`.
- QA13 PBO `@Zone80V17QA13\addons\z80_dw_botanical13.pbo`, **SHA256 `B9B2B23722E1514A8C01E6DB01E6F7A622D5E3842EBD6D115FD51846EF375B08`**, bytes 6,886,749. All old PBOs unchanged; stock v17 SHA256 `822B7638D3FD2A2DC85FB993A88AF4B787576380A5C55801CA96BEBD63FF0070`.
- Mission `QA_V17Botanical13.zone80`, three-way A/B/C: stock v17, new **BOTANICAL_16CM_TILE13** (default), historic ALPHA_QA09. HEIGHT+/-, WAVES on/off, screenshot, freecam via action menu.
- Launcher `START_QA13.ps1`, `START_QA13.cmd`.

## Arma 3 native test
Launched isolated Arma 3 PID 25036, **left open** for visual inspection.
RPT `profiles_qa13\arma3_x64_2026-12-05_22-46-17.rpt`:
`22:46:49 "Z80_QA13_READY world=zone80 counts=[23,23,23] modelHeights=0.035 stock=STOCK_V17 control=BOTANICAL_16CM_TILE13 alpha=ALPHA_QA09 waterSample=true"`.
No missing object/texture/material errors when checked. **This verifies native loading only; visual correctness, moiré, mipmaps, and user acceptance remain untested.** Do not close Arma on user's behalf.

## Caution
1024px over 0.16m is high texel density, potentially high-frequency aliasing at ordinary distances. Can test alternate 0.20m/0.24m UV as additional controlled candidates if visual feedback indicates shimmering. Preserve accepted QA12 and v17 unchanged.
