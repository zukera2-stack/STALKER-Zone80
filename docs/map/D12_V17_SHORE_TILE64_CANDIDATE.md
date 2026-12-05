# D12 — V17 Shore Tile64 (isolated candidate, 2026-12-05)

**Status:** geometry generator and synthetic QA PASS; native Windows / Arma 3 validation PENDING. No promotion or changes to accepted v17 or the production map.

## Owner decision

Use **accepted v17 rendering technique**, not the later Pilot04 or Tile05B rectangular textures. Build a reusable **64 × 64 m shoreline cell** that can be generated per location and placed consecutively along the coast. Permit a limited duckweed lip over low dry ground; do not extend onto steep elevated banks. Reuse accepted texture/material references unchanged.

## Implementation delivered in conversation artifact

`Zone80_V17_ShoreTile64_candidate.zip` contains:
- `build_tile64.py`: accepts native v17 0.25m height survey, cuts one 64m cell or processes adjacent 64m cells from a common atlas; creates clipped 0.125m polygons in 8m MLOD patches, with original v17 UV scale, water placement and reference PAA/RVMAT. No image generation.
- `stage_native.py`: stages an isolated addon with PBO prefix `z80_dw_tile64` and a separate Arma QA mission, copying only the validated mission template.
- `BUILD_NATIVE_WINDOWS.ps1`: pinned native survey input + accepted v17 PBO SHA256; isolated AddonBuilder packonly and optional `-Launch` viewer, preserving last-good state.
- `test_tile64.py`: independent P3D readback, shared-edge vertex equality and density/overhang gates.
- Synthetic 64×64 and 64×128 generated example models, layout, manifests and computed preview.

The generated local conversation artifact is not automatically stored in GitHub. The files must be brought into the working tree by the authorised local Cursor/terminal workflow before any PR.

## Preserve v17 identity

Accepted test add-on: `z80_dw_shore17.pbo`, SHA256 `822B7638D3FD2A2DC85FB993A88AF4B787576380A5C55801CA96BEBD63FF0070`.
Pinned native v17 survey: `native_heights.npy`, SHA256 `381F13F9BB6C419EA34F2A48BA1EC80FCE5A0AF97BB18244A582311F767A091B`.
Material references: `zone80_duckweed_v08\data\duckweed_dense_ca.paa`, `zone80_duckweed_v08\materials\duckweed.rvmat`. Do not change alpha shader or introduce Tile05B imagery.

## Candidate parameters

- 64×64 m cell; 8m sub-chunks; 0.125m polygon grid, v17 clipping/UV/MLOD structure.
- Water coverage high in 0–2m band, decreases through 2–6m, 6–12m, 12–16m.
- New dry-ground overlap **at most 0.45m**, and only where ground is <= +0.065m ASL (water level 0). Geometry at +0.035m ASLW.
- Shared noise and shoreline field across cells: **no independent per-tile quantile normalisation or border taper**; each 64m cell follows real local geometry instead of stamping an identical quad on every cove.
- Existing v17 ASLW update, not Pilot04's custom sine bob.

## Synthetic QC actually run

Two neighboring 64m cells (64×128m) generated from a synthetic meandering shoreline; **46 MLOD sub-chunks, 80,706 faces, max 4,179 vertices/chunk**. Independent model face/index/UV readback passed; shared points at the 64m cell boundary matched exactly, and repeated generation produced byte-identical hashes.

Synthetic water-side vertex coverage by shoreline distance:
- 0–2m: **99.69%**
- 2–6m: **74.3%**
- 6–12m: **36.04%**
- 12–16m: **3.89%**

The dry-overlap gate admitted 3,369 low-land sample vertices over the two-square test, with no visibility beyond specified distance/height limits. A single 64×64m sample generated 23 MLOD patches and 38,747 faces. **All of this is synthetic/offline QC**, not native game visual proof.

## Next native gate

The accepted height input exists on the authorised Windows host at:
`D:\Zone80\Duckweed_Native_QA_669930cc71cd49888a382e736c23cb47\v17_shore_diagnostic\native_heights.npy`.
After importing artifact scripts via Cursor, execute `BUILD_NATIVE_WINDOWS.ps1 -Launch`. Check PBO package, in-game `Z80_TILE64_READY expected=N active=N`, render over the actual shoreline, wave=0/0.3 seams, waterline/land overhang, boat collision, RPT and FPS. The accepted v17 original, main WRP/PBO and common P: remain untouched.

**Important:** A fixed 64m P3D cannot fit every naturally irregular bank. Tile concept is a common *spatial cell*; its mesh is regenerated with the real local shoreline height/mask. Whole-world placement still requires river exclusion and footprint checks.
