# D12 — V17 P3D binary deep audit (2026-12-05)

## Proven by native Windows file inspection
Source MLOD directory: `D:\Zone80\Duckweed_Native_QA_669930cc71cd49888a382e736c23cb47\v17_shore_diagnostic\raw`.
Alpha QA09 MLOD directory: `D:\Zone80\Duckweed_V17_HeightAB_LocalQA09\source\z80_dw_alpha09\models`.
Audit tools `D:\Zone80\V17_MLOD_DEEP_AUDIT.py` and `D:\Zone80\V17_ALPHA_BYTE_IDENTITY_AUDIT.py`.

**All 23 QA09 .p3d are EXACTLY the original MLOD bytes apart from ASCII texture reference replacement:**
`zone80_duckweed_v08\data\duckweed_dense_ca.paa\0` → `z80_dw_alpha09\data\duckweed_ca.paa\0`, repeated once per face. Tested `source_bytes.replace(old_texture_ref,new_texture_ref) == alpha_p3d_bytes` on all 23, PASS, **29,600 substitutions total**. Even the UVSet tags, named properties, polygon flags, model/resolution metadata, normal data, vertex positions and material references are unchanged. This conclusively rules out binary P3D differences as the reason QA09 transparency differs, under the same game and runtime rendering conditions.

23 source P3Ds: 29,600 faces (25,136 quads, 4,464 tris), 32,182 vertex records; geometric surface area ≈367.0593 m², matching v17 report 367.06; 23 independent sections/chunks. Each MLOD header has only 1 `P3DM` LOD (Resolution 1.0); only a visual LOD, **no Geometry, Roadway, ViewGeometry, FireGeometry, ShadowVolume, secondary resolution LOD**; no animation/skeleton. All are planar: in local model coordinates `y=0`. One explicitly stored face normal `(0,+1,0)` per source model. In this MLOD the triangle winding cross-product calculated in x-z is negative-y for all 29,600 faces; do not conclude engine culling from that without a controlled ingame test because winding/normal conventions matter.

Inspected model `shore_02_01.p3d`: 352 points, 305 faces (47 tri,258 quad), point flags all 0, face flags all `0x10`. **Face flag 0x10 = disable shadow**, not water shader; `0x20` both sides is absent. Named MLOD Properties:
- `lodnoshadow=1`
- `canocclude=0`
- `autocenter=0`.
All tag names: `#UVSet#`, three `#Property#`, `#EndOfFile#`; one UV set, no named selections/bones. UV values for this one block U=[3.3905,4.0], V=[0.0,2.296], with ~72.5% of UV coordinate components outside [0,1] (per-UV-coordinate measure, **not area**). The generator uses `u=(global_x - chunk_x)/2` and `v=(chunk_y_upper - global_y)/2`: the image tiles every ~2m, and repeats across each 8m chunk. This is NOT a single texture covering the whole island. QA09's altered alpha pattern repeats in the same UV layout.

Stock `zone80_duckweed_v08\materials\duckweed.rvmat` used for every one of the 29,600 faces in both P3D variants:
`PixelShaderID="Normal"; VertexShaderID="Basic"; specular[]={0,0,0,0}; renderFlags[]={"NoZWrite","AlphaTest128"}`; `NoZWrite` means faces do not write into Z-buffer and `AlphaTest128` means alpha cutoff, not semitransparent glass-style blending. Source stock PAA alpha all 255; QA06b / QA09 PAA alpha>=128 on 81.78% of texels and near-zero on 6.82%. This is a material/alpha interaction, **not a native water shader on duckweed P3D**. Original stock green water sparkle probably is rendered native water beneath/between geometric islands; do not assert exact depth/sort blending without in-game shader capture.

v17 mesh generator `v17_shore_diagnostic/build.py`:
`step=.125` m, 8m chunks; height/distance/organic-noise implicit field `F`; triangles clipped on `F=0`; absence of geometry is what forms water gaps. All mesh y=0 local. 2m repeat UVs. No native simulated wave deform in P3D: wave follow was optional SQF `setPosASLW` per object. QA10 native probe found `MaxWave=0` and no vertical ASLW change at two water sample sites during setWaves 0,0.3,0.8.

## Previously untested/risk areas
- No dedicated far-distance LOD means full mesh is potentially drawn at all visible distances; optimize LODs only after controlled native QA, preserving alpha/UV and geometry edges.
- Thin planar single-sided faces; check underwater/side views if needed before considering `both sides`; do not change blindly.
- `NoZWrite` and alpha cutout may produce sorting/occlusion inconsistencies at the actual water surface; require a controlled RVMAT A/B, not untested global shader change.
- Real-world broad placement beyond 72×72m QA area not approved.

## References
- https://community.bistudio.com/wiki/P3D_File_Format_-_MLOD
- https://community.bistudio.com/wiki/P3D_Point_and_Face_Flags
- https://community.bistudio.com/wiki/Arma_3%3A_Named_Properties
- https://community.bistudio.com/wiki/RVMAT
- https://community.bistudio.com/wiki/LOD

## Verdict
QA09 alpha behavior is entirely explained by different *linked PAA* and its rendering (including shader alpha/NoZWrite/mips); does NOT originate in P3D geometry, flags, normals, or UV changes, because every such byte is identical to stock. The exact visual cause is still subject to alpha/map compositing QA. Preserve stock accepted v17 and production WRP.
