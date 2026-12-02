# D12 — wetland asset intake: stock-first checkpoint

Date: 2026-12-02. Parent contract: [D12_WETLAND_SURFACE_CONTRACT](D12_WETLAND_SURFACE_CONTRACT.md), base 3c2ceb52f3fe4d58cc1f5612c59ccfe7a7657a4e. Related issue #42. Scope: asset preparation and evidence, independent of the native height solver. No placement, PBO/WRP or stage promotion.

## Measured stock availability

Read-only check on owner P: workspace. Relative engine paths below; all files present; sizes and SHA-256 measured. All seven P3Ds have ODOL v73 headers. This proves local availability, not dependency closure, model-cache import, runtime behavior or entitlement.

| Engine path | Bytes | SHA-256 |
|---|---:|---|
| a3/map_data/gdt_mud_co.paa | 1368801 | 9b41cf7aea2978db4ce681dd9b4e6d4b8569daf7b5dfc5bbe1816e694bebfea7 |
| a3/map_data/gdt_mud_nopx.paa | 3974856 | 8891b5d7606ed8d49f91d2598027d1df71aaa6f1c5c720e93725d61fdbc02879 |
| a3/map_data/gdt_marsh_co.paa | 2396847 | 9f189f522162af54aa4e4ea83d7a92fa7ac2d838347c006b399f124149c78240 |
| a3/map_data/gdt_marsh_nopx.paa | 5592464 | 2756ad9f41d60e6c617d8645c0e13901117f60dd525a8ced95c25a1080c531b2 |
| a3/plants_f/plant/p_reeds_f.p3d | 97129 | 7a0789f7c7088eb06d0bb38b2c4a20670825b730d48f7f20455837feabcefb05 |
| a3/vegetation_f_enoch/bush/b_phragmites_australis.p3d | 23083 | 1c4a29811099c69340537f2efcc5f84e4a4633adf9ccb8a9ee23c5180c471f20 |
| a3/vegetation_f_enoch/tree/t_salix2s.p3d | 784883 | 4dff37675410e61b9c8ee56c07999c0aef8b66b03423d8d085eef4c1dd4c1d94 |
| a3/plants_f/clutter/c_grasstall.p3d | 5244 | 1d26c7300b609511e453d0fcf7ad80a83024b2db4614fd04a6f3bdd90cb0a35 |
| a3/plants_f/clutter/c_grasscrooked.p3d | 1944 | 43d56dfd8d22a3d60ecce8b83f8d364eaee87038e0daF1e357412008f22588c2 |
| a3/vegetation_f_enoch/clutter/c_ferntall.p3d | 60095 | c5960205767f00c06e50f1a91bde12cc2350b34ff7f5cd02beaa7b1abefc0980 |
| a3/vegetation_f_enoch/clutter/c_grasslow.p3d | 6599 | 60cdfd16a459dedc7bc35f5d8105c177d783aba98410168a421e873bf61ca97d |

## Direct config evidence

Read stock config.cpp at a3/map_data, a3/plants_f and a3/vegetation_f_enoch:

- A3_Map_Data requires A3_Data_F, A3_Roads_F, A3_Structures_F.
- A3_Plants_F requires A3_Data_F.
- A3_Vegetation_F_Enoch requires A3_Data_F_Enoch. Enoch is a separate dependency candidate, not an accepted entitlement conclusion.
- GdtMud: files gdt_mud_*, character MudClutter, grassCover 0.04, maxSpeedCoef 0.8, dust 0.32.
- MudClutter contains StrWeedBrownTallGroup, StrWeedGreenTall, StrGrassDry, ThistleHighDead with probabilities 0.1, 0.1, 0.15, 0.2.
- GdtMarsh: files gdt_marsh_*, character Empty, grassCover 0, maxSpeedCoef 0.8, dust 0.1.
- Both use dirt sound environment and soft_ground hit sound.

Important: the existing mud texture's stock surface is not an underwater-specific no-clutter material. Confirm effective world-local binding or use a distinct project-owned surface/texture naming solution if necessary. Do not overwrite or redefine global stock surfaces. GdtMarsh has no automatic vegetation.

## Candidate semantics (not accepted settings)

| Role | Candidate | Rule |
|---|---|---|
| Submerged freshwater bed | gdt_mud texture pair | Suppress dry-land clutter; runtime verification required |
| Shallow/exposed wetland | gdt_marsh or gdt_mud | Dry-land clutter excluded in submerged portions; reeds only after anchor/depth checks |
| Inland bank | gdt_marsh/dirt | No generic ocean beach material; sand only if supported by source |
| First-pass reed object | p_reeds_f | Prefer base A3 dependency; inspect anchor, bounds, LODs, native cache |
| Alternative reed | b_phragmites_australis | Enoch dependency/entitlement gate |
| Sparse bank willow | t_salix2s | Dry bank only; Enoch dependency/entitlement gate |
| Low grass clutter candidates | c_grasstall, c_grasscrooked | Evaluate on exposed damp soil; not automatically in water |
| Fern/low grass candidates | c_ferntall, c_grasslow | Enoch alternative, dry/exposed transitional bank |

No numerical thresholds, density, bank width or material IDs frozen. Preserve admitted polygons, Q3 2021 imagery, 10m mask vs 20m height-grid distinction. Features unresolved at mask resolution remain audit entries.

## CHZ donor reference (not approved for reuse)

Local CHZ inventory provides comparisons: p_Phragmites (6 visual LODs, 3582 to 64 triangles), t_salix2s (5, 8991 to 12), b_salix2s (4, 2324 to 10), c_fern (4, 1256 to 76), c_fernTall (4, 772 to 84), c_GrassCrooked (4, 390 to 40), c_GrassCrookedGreen (4, 376 to 40), c_GrassTall (2, 550 to 298), mb_c_grassWet01 (2, 44 to 24). Counts are from converted MLOD structural inventory, not native cache or runtime. CHZ README credits third-party vegetation and BI content. Use for visual/LOD reference only until rights established; no need to copy donor stock derivatives. No stock or donor binaries committed.

## Handoff and next gates

PASS: stock file presence, SHA-256, ODOL header and direct CfgPatches/surface binding checks. PARTIAL: asset readiness (native model cache, transitive model/material dependencies, entitlement, anchor/LOD/geometry and runtime still open). NO-GO: production placement/PBO or accepted clutter configuration.

1. Prepare a stock-first isolated asset QA scene or synthetic fixture, subject to project gates. Verify reed/grass appearance and model origin/anchor; compare Enoch dependency against base A3 option.
2. Verify effective CfgSurfaces/CfgSurfaceCharacters and world-local clutter for submerged mud vs exposed marsh; no dry clutter in water.
3. Derive and review depth/anchor/density rules with map agent, preserving polygon containment and grid distinction. Do not proceed to real placement while final game grid and dependency/entitlement gates are unresolved.
4. Only if stock visual review identifies a gap, author original repeatable mud/silt/wetland material or plant models in project-owned scratch. No stock duplication or global surface modifications.

No map solver changes, no P: writes, no PBO/WRP, no change to accepted imagery, no production promotion.

## Compact handoff

[Сводка материалов и растительности D12](D12_WETLAND_MATERIALS_SUMMARY.md): exact resource paths, surface roles, dependency tiers and placement gates for the map agent.
