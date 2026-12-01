# Native Sea / AutomaticDatum (D12 review)

This is the isolated experimental profile, not a production or release profile.

- Upstream GRM pin: `2aef2040836daa11a8a368bb0c7f9ecd8f405d65`.
- Latest isolated source candidate: `../patches/zone80-native-sea-profile07.patch` (SHA256 `52b85183de09d861baf08a7cb071d11f286d2ae79153835740b72a2abf4ec91a`). Full original-GM chain last tested on patch05; patch07 direct stage1 plus final processor only. AutomaticDatum wetland repair accepts only validated self-touch repair with invariant area/bounds/grid clearance. Record WetlandRepairCount; do not promote on heights alone.
- `native-sea-multi-review05.json` contains the exact semantic settings used by the local multi-region review. Values are game design assumptions, not measured water levels or bathymetry.
- Start a fresh native `BuildContext` with deserialized `MapProcessingOptions`. Seed ONLY original pinned `RawElevationData` and approved input data; do not inject a previous `ElevationData` or `ElevationWithLakesData`. Request native `ElevationData` and require non-null `NativeSeaAudit` before rendering. Never mix transformed data with GM geographic height sources.
- Existing Worker and native-render stages pin an older runtime and can prepopulate `ElevationData`; they are not yet activated for this profile. Do not silently substitute the last-good build or the diagnostic C# harness as the production Worker.
- Cache identity must include exact profile SHA256, patch/compiled core and complete native runtime manifest, source admission policy/version and admitted OSM bytes, original GM height bytes, world grid/projection, and code version. A distinct identity must force regeneration. Raw and native-sea cache namespaces must be separated.
- Current native `ElevationBuilder.Read/Write` stores `Elevation.ddc` only. Persist a versioned audit receipt bound to output and all input hashes; fail closed if missing or mismatched. Do not certify a resumed cache by heights alone.
- Keep audit and coverage data for each generated contour and mapped river area. Reject invalid polygons, water outside the certified mask, and negative world-edge nodes. Conflicting datum seeds, skipped high elevations, dry area deformation, and narrow channels require review. Target datum gradients are bounded, not additive. A failed or partial geometry result cannot be published as a full map.
- MaxTide/MaxWave=0 is the separately tested engine configuration. Do not assume nonzero waves/tides have been certified.
- Last-good PBOs remain isolated. A new WRP/PBO and engine runtime need separate acceptance, no automatic promotion.
