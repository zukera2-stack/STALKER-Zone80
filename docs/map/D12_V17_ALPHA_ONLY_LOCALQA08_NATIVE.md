# D12 — V17 AlphaOnly LocalQA08, 2026-12-05

**Native PBO PASS, Arma 3 runtime PASS, visual acceptance PENDING.** User required a strictly minimal transplant of accepted QA06b transparent texture into **original v17**, without water/shores/geom rewrites.

## Guarded exact input and output
- Accepted v17 base: `D:\Zone80\Duckweed_Native_QA_669930cc71cd49888a382e736c23cb47\v17_shore_diagnostic`. Original v17 geometry PBO SHA256 `822B7638D3FD2A2DC85FB993A88AF4B787576380A5C55801CA96BEBD63FF0070`.
- Original material/texture dependency source: `...\v08_alpha\source\zone80_duckweed_v08`, bundled unmodified original dependency PBO SHA256 `DF49F3ABDCE66335D789D33C11ED07588239AEF092BD188A8461BE0A47E5A2C1`. Its RVMAT sha256 `264B4DC2AE6F48084333A76CA6F3F3026072AA1FAC9BFA46A8C914C38AF7FDDE`.
- Accepted QA06b transparent PAA: `D:\Zone80\Duckweed_V17_WaterShore_LocalQA06b\source\z80_dw_layers06\data\duckweed_water_ca.paa`, SHA256 `7942DE8877F827BC2E2129169E520B66C60845C7BBD16462CFBCC960C33F5E4F`.
- Target isolated candidate `D:\Zone80\Duckweed_V17_AlphaOnly_LocalQA08`.
- Source guard compared **all 23 source files** in the dependency; modified exactly one file `data/duckweed_dense_ca.paa`, and the contents are copied byte-for-byte from accepted QA06b water PAA. Original MLOD models, UVs, native v17 mission init.sqf, all RVMAT, other 5 textures and configs remain byte-identical.
- Since original v17 MLOD references `zone80_duckweed_v08\data\duckweed_dense_ca.paa`, repack the same dependency PBO *only in a completely isolated folder*, load it together with original v17 model PBO. Never load a second original v08 dependency simultaneously. Existing production world mod is unmodified.
- AddonBuilder packonly `Build Successful`: new dependency `@Zone80DuckweedV17Alpha\addons\zone80_duckweed_v08.pbo`, SHA256 `C1DD1B5A08C532E0D51D37460649E115AE110CB5AF70610E24D4011B8013CC5D`. Original v17 PBO copied byte-identically as `z80_dw_shore17.pbo`; comparison PBO copied untouched.
- Native Arma 3 launched PID **25540** using world `zone80` plus only isolated v17 alpha mod. RPT `profiles_v17alpha\arma3_x64_2026-12-05_20-21-00.rpt`, 20:21:32 `Z80_WALK READY world=zone80 a=23 b=23 dry=0 pos=[36180,4500,1.55828]`. No addon-specific missing texture/model or SQF expression errors observed. v17 original compare mission retained, including action `Duckweed: toggle v14 / v17`, waves, free camera. Arma left open for owner.
- Relaunch after closing Arma: `D:\Zone80\Duckweed_V17_AlphaOnly_LocalQA08\START_VIEW_ALPHA08.cmd`, verifies hashes and refuses duplicate game.

## Remaining
Owner visual review of actual transparent gaps, edge, waves and mip distances. No new wave shader or motion added (original v17 position update maintained). This is an isolated QA, not production release. The v17 accepted PBO SHA remains unchanged.