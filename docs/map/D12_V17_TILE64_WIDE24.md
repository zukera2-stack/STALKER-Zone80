# D12 — V17 Shore Tile64 Wide24 (2026-12-05)

**Owner feedback:** the last native Tile64 looked acceptable in Arma, but the water-side coverage should extend farther out from the bank. Preserve the accepted v17 render method and the already visually reviewed Tile64 LocalQA01.

## Change isolated to the tested native generator

Baseline on authorised Windows host: `D:\Zone80\Duckweed_V17_Tile64_LocalQA01\build_tile64_from_v17.py`.
Do NOT replace this with an independently authored synthetic algorithm.

Only change the unique `density=np.interp(...)` line, guarded by exact source fingerprints:

```python
# LocalQA01 original:
density=np.interp(D,[0,1.5,3,6,9,12,16],[1.08,1.02,.92,.66,.35,.10,-.03])
# Proposed water-side Wide24:
density=np.interp(D,[0,1.5,3,6,9,12,16,20,24,28],[1.08,1.02,.92,.66,.35,.23,.17,.08,.015,-.08])
```

Everything for **0–9m** from the waterline stays as before, including the accepted bank edge and its 0.45m low-bank overlap. Only the offshore taper is extended to around 24m, retaining sparse farther patches, unchanged PAA/RVMAT, 8m MLOD patches, 0.125m vertex spacing and original native-wave behavior.

The complete candidate is in the conversation artifact `Zone80_V17_Tile64_Wide24_CANDIDATE.zip`, including `patch_native_v17.py`, `stage_native_wide24.py`, `BUILD_AND_VIEW_NATIVE.ps1`, `START_WIDE24.cmd`. Strict guards check accepted v17 PBO SHA256, native height SHA256 and original LocalQA01 report. The output root is separate: `D:\Zone80\Duckweed_V17_Tile64_Wide24_LocalQA02`. Source LocalQA01 and production WRP/PBO must not be overwritten.

## Completed verification

6/6 offline tests PASS (guarded surgical patch, deterministic synthetic 64m+64m seam/geometry, accepted dry-bank limit, no change to 0–9m water band). Synthetic neighboring squares 64x128m: 1031.444m² old visible geometry, 1412.289m² Wide24 (+36.9%); these values are **synthetic QA only** and do not predict the exact in-game area. The Wide24 PBO, native object count/readback and visual acceptance are **PENDING**.

## Native gate

Use the sanctioned local Cursor/terminal runner; `START_WIDE24.cmd` builds via AddonBuilder and launches separate Arma QA mission at 12:00 with teleport, camera and wave toggles. Verify RPT `Z80_WIDE24_NATIVE_READY`, model dependencies, no new shore gap/stripe, wave/surface behavior and performance. Do not promote until owner accepts it.
