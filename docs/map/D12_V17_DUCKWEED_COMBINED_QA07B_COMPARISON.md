# D12 QA07 and QA07b — combined duckweed, 2026-12-05

**Result:** Native PAA/PBO build and real game model-load PASS; image visual acceptance and actual native water movement still pending.

At owner's request compared the original accepted `v17_shore_diagnostic/Z80DuckweedWalk17.zone80/init.sqf` with QA06c; combined:
- V17 canonical placement `setPosASLW [_px,_py,0.035]` when engine waves are ON.
- Accepted original QA06b water PAA and black-hole alpha (verified **byte identical**).
- Wide24-derived water coverage and 0.40m separate shoreline fragment; no inland land carpet.
- No QA06c pilot-perimeter taper. Important: exposed 64m sample boundary remains; must form adjacent cells continuously for world deployment.
- No production map WRP/PBO edited.

**QA07 native:** `D:\Zone80\Duckweed_V17_WaterShore_LocalQA07\@Zone80DuckweedLayers07\addons\z80_dw_layers07.pbo`, SHA256 `5CF0E5A94D7A3339C995A714FAE6A2586E724822FAE64AE07677B4E197AD2EBF`. AddonBuilder Build Successful. 33 water models, 9 shore models, water 600.488m², shore 25.4862m². Arma test loaded all 42 models (RPT `profiles_qa06_view\arma3_x64_2026-12-05_20-11-27.rpt` at 20:12:01 `Z80_LAYERS07_READY world=zone80 water=33 shore=9 total=42`). 20:12:24 `Z80_LAYERS07_V17_WAVE_PROBE delta=0 min=0.035 max=0.035`: native v17 setPosASLW alone **did not show measured movement** in this pilot. Game shut down normally at 20:12:42 (not left running).

**QA07b visual comparison mission prepared:** same **unchanged QA07 PBO**, only separate `QA_DuckweedLayer07b.zone80` mission offers `QA07b: switch v17 / hybrid bob` action. Hybrid combines v17 `setPosASLW` positioning with optional tiny shared ±12mm fallback animated offset; keeps shore fixed. Default hybrid waves enabled for inspection; toggle to pure v17. Separate safe launcher in the candidate root: `START_VIEW_QA07B.cmd`; launcher pins PBO hash and refuses to start while another Arma process is active. **NOT RUN** because independent librarian collision Arma `SAM_BIB_BODY60GUI` PID 25716 occupied the game at 20:13, and this session was preserved. Thus QA07b wave motion has NOT been verified in game; do not state it has.

Candidate root: `D:\Zone80\Duckweed_V17_WaterShore_LocalQA07`. Other accepted PBOs unchanged.

**Next:** after the unrelated Arma closes, launch QA07b; verify `Z80_LAYERS07B_READY`, `Z80_LAYERS07B_HYBRID_WAVE_PROBE`, compare visible waves and distance fade, check real screenshots. Do not promote before visual acceptance.