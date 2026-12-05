# D12 — V17 real wave inputs audit + QA10 native probe (2026-12-05)

## Findings (verified in sources)
- V04 original `v04_models/qa/wave_probe.sqf`: EachFrame `setPosASLW [_px,_py,_offset]` for up to 16 1m/2m quads, logs per second `getPosASL` and `getPosASLW`; readme explicitly says center-only follows water, **no mesh slope or vertex deformation**, probe was not run at that stage.
- Experimental `D:\Zone80\Duckweed_Pilot04\wave_sparse.sqf`: explicit pseudo-wave formula `0.045 + 0.03 * sin(diag_tickTime * 130 + x * 13 + y * 17)`; creates up to 420 small simple objects, refresh each 0.15s, logs ASL/ASLW; this is **synthesized procedural motion**, not sampled native wave displacement.
- v06-v14 `init.sqf`: optional `follow waves` action changes `setWaves 0.3/0.4`, EachFrame `setPosASLW`, initial 0.035 fixed `setPosWorld`.
- Accepted v17 `v17_shore_diagnostic/Z80DuckweedWalk17.zone80/init.sqf`: default wave flag=false, uses `setPosWorld [_px,_py,0.035]`; toggle waves applies `0 setWaves 0.3` and EachFrame `setPosASLW [_px,_py,0.035]` to visible variant. It does NOT contain the Pilot04 sine or sampled local per-vertex water heights, and thus has no wave displacement independent of the engine. All original 29,600 faces use normal basic material `zone80_duckweed_v08\materials\duckweed.rvmat` (Normal/Basic; no specular). Wave-like appearance and sheen of stock v17 may come from underlying native water renderer rather than actual motion of the duckweed mesh.
- Previous D12 research `D12_DW_SHORE_RESEARCH01/RESEARCH.md`: extracted Zone80 config `MaxWave=0, MaxTide=0`; simulation-time ASLW cannot guarantee render shader phase; no global water edits.

## QA10 native test on original stock v17
- New isolated local mission: `D:\Zone80\Duckweed_V17_WaveDataNativeQA10\Z80V17WaveData.zone80`.
- Generator `D:\Zone80\MAKE_WAVEDATA_QA10.py`; exact original v17 addon PBO SHA256 `822B7638D3FD2A2DC85FB993A88AF4B787576380A5C55801CA96BEBD63FF0070` untouched. RPT `profiles_wave10\arma3_x64_2026-12-05_21-24-36.rpt`, process 25944 closed after completed native test; other sessions untouched.
- Native config: `world=zone80 MaxWave=0 MaxTide=0 WaterGrid=50 initialWaves=0`.
- Two bona fide wet sample points (water true): `[36220,4500]`, terrain -0.447861m; `[36210,4496]`, terrain -0.347224m.
- For each requested `setWaves` = 0, 0.3, 0.8, after 40 samples at ~0.15s intervals per stage, return `waves` correctly reported 0, 0.3, 0.8. Yet `setPosASLW(...,0.035)` → `getPosASL` always returned `0.035` at both points and both min/max =0.035 → displacement `0` over every 6s stage.
- This conclusively establishes **no detectable engine wave-height-driven ASLW vertical motion for these two sites under this Zone80 configuration and probe period**, notwithstanding the `waves` display changing. It does **not** prove no visible shader waves or specular shimmer; visuals cannot be equated to simulated height.
- QA10 does not check vertex deformation or water shader animation / specular appearance directly.

## Root cause and next controlled candidates
Original stock v17's perceived waves/shine are not produced by its Normal/Basic specular-zero rvmat or an internal sine in v17. Prior experimental Pilot04 procedural movement did exist but was omitted from v17. The subsequent alpha-texture QA08/QA09 inherited the same lack of physical motion, while their altered alpha exposed different depth/visual compositing with native water.
For actual duckweed motion: choose either (a) controlled, spatially coherent 2–3cm procedural bobbing using Pilot04 technique, ensuring phase continuity and no 8m seams and only where permitted; (b) enable genuine native waves through isolated world config review, with significant global impacts, not recommended casually; (c) visual synchronization with water render-phase requires additional APIs/research, since simulation ASLW alone gave zero here. Test alpha mask separately with real water gaps and mip behavior.
Do not rewrite production WRP or change stock v17. Source of official semantics: https://community.bistudio.com/wiki/PositionASLW , https://community.bistudio.com/wiki/setWaves , https://community.bistudio.com/wiki/Category%3ACommand_Group%3A_Render_Time_Scope .
