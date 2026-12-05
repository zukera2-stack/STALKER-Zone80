# Native Sea / AutomaticDatum (D12 review)

This is the isolated experimental profile, not a production or release profile.

- Upstream GRM pin: `2aef2040836daa11a8a368bb0c7f9ecd8f405d65`.
- Latest isolated source candidate: ../patches/zone80-native-sea-profile09.patch (SHA256 9ba5af3d07005cb5cc8c12888e15c28d764c4f4aea4ea5035ee74841cf7dec62). Directed-wave native solver, deterministic soft-cell traversal, 37 selected tests. Full water-only chain repeat identical final grid/audit in 44.92/44.80s; stage2 introduces 36,621 edges >10pp and raw-to-final 40,029. Not production Worker; unresolved coverage and datum conflicts. Patch08 audit and wetland repair retained.
- `native-sea-multi-review05.json` contains the exact semantic settings used by the local multi-region review. Values are game design assumptions, not measured water levels or bathymetry.
- Start a fresh native `BuildContext` with deserialized `MapProcessingOptions`. Seed ONLY original pinned `RawElevationData` and approved input data; do not inject a previous `ElevationData` or `ElevationWithLakesData`. Request native `ElevationData` and require non-null `NativeSeaAudit` before rendering. Never mix transformed data with GM geographic height sources.
- Existing Worker and native-render stages pin an older runtime and can prepopulate `ElevationData`; they are not yet activated for this profile. Do not silently substitute the last-good build or the diagnostic C# harness as the production Worker.
- Cache identity must include exact profile SHA256, patch/compiled core and complete native runtime manifest, source admission policy/version and admitted OSM bytes, original GM height bytes, world grid/projection, and code version. A distinct identity must force regeneration. Raw and native-sea cache namespaces must be separated.
- Current native `ElevationBuilder.Read/Write` stores `Elevation.ddc` only. Persist a versioned audit receipt bound to output and all input hashes; fail closed if missing or mismatched. Do not certify a resumed cache by heights alone.
- Keep audit and coverage data for each generated contour and mapped river area. Reject invalid polygons, water outside the certified mask, and negative world-edge nodes. Conflicting datum seeds, skipped high elevations, dry area deformation, and narrow channels require review. Target datum gradients are bounded, not additive. A failed or partial geometry result cannot be published as a full map.
- MaxTide/MaxWave=0 is the separately tested engine configuration. Do not assume nonzero waves/tides have been certified.
- Last-good PBOs remain isolated. A new WRP/PBO and engine runtime need separate acceptance, no automatic promotion.
