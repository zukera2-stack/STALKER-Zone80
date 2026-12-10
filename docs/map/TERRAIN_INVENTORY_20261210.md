# Terrain inventory — 2026-12-10
Read-only snapshot; not a new technical authorization. Stage001 PARTIAL. Role zone80-terrain.
Owner channel decision: https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7579174357. Desktop Commander confirmed working; Cursor not required.
## Local evidence (read on PC; historical receipts not rerun)
| Component | Evidence | Status |
|---|---|---|
| Terrain | `P:\z\zone80\zone80.wrp`, 69,220,360 bytes, 01.12.2026 | Existing source, production parity not verified |
| Map aquatic candidate | `D:\Zone80\MapAquaticCandidate01\manifest.json`, `native_readback.txt` | Candidate, 344097 field cells, WRP unchanged, no swamp/duckweed |
| Water | `D:\Zone80\WATER_CURRENT.json` | Owner visual accepted; opacity .75, fog .32, waves 0; production integration false |
| Wetlands | `D:\Zone80\SWAMP_CURRENT.json` | Owner visual accepted pilot: 3105 reeds + 309 grass; production integration false |
| River | `D:\Zone80\RIVER_CURRENT.json` and candidate native_readback | Initial direction fidelity partial; candidate smoke 20.024 s, delta [-3.58203,-9.54688,0]; bank/MP validation pending |
| Static aquatic | `D:\Zone80\AquaticWorld01\status.json` | BLOCKED: no native pose receipt |
| Duckweed | `D:\Zone80\Duckweed_WorldDistribution01` through 06 exist; exact successors need verification | Do not infer completion; original D12 last-good retained |
## Candidate manifest pins (recorded, not recomputed)
- zone80.pbo: 14EA52719F2A621CA48CE52038B2E30472EB201973650D91A91EF6260CA49015
- z80_waterqa03.pbo: 6ABFB9362976A9EBBA660193454F5C8C3264FFB41809A832215654FFFE1D3185
- z80_mco_nativeqa01.pbo: 5EA08D466A243FCAA63E5DA5AAA56936EBBFCF2DD3013CB0F2AA82829A16D38C
- z80_river_runtime.pbo: 07D96F7AE0EE66C70CCFBA7D233D9236457E55D555F568FA999D5920FED30C2E
## Next
Reconcile current candidate SHA and native receipts, accepted lineage and outstanding D12. No P: writes, production WRP/PBO, game launches, other agents' tasks or release changes in this documentation package. Existing D12 isolated-test permissions remain subject to gates.
