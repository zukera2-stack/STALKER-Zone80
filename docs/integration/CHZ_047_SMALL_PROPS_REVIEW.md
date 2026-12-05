# CHZ 0.47 — small urban props review

Date: 2026-12-02. Parent: [donor inventory](CHZ_047_DONOR_INVENTORY.md). Scope: first detailed visual screening of 57 models in `pripjat_drobnosti`, using all 57 original editor previews and the structural inventory. Not a new render of converted MLOD or an in-game acceptance test.

## Review result

| Disposition | Count |
|---|---:|
| Candidate for adaptation, pending provenance and QA | 32 |
| Compare against existing Zone80 work | 12 |
| Building/utility structure queue | 6 |
| Split/review composite or scattered objects | 5 |
| Reference only | 2 |
| Total | 57 |

The local review compared the subject families against discovered project-produced P3D names: zpb_bench_01/02/03, zpb_bumper_01/02/03/04, zpb_sandbox_01, zpb_slide_01, zpb_swing_flowers_01, zpb_stele_01, and local lamp development packages G01/Y01. This establishes category overlap, not exact geometrical duplicates. Retain the existing project baseline.

## Candidate groups (32)

All names below have prefix chz_ and suffix .p3d, within pripjat_drobnosti.

| Group | Models |
|---|---|
| Gazebo | besedka |
| Railings | bortik_1_01, bortik_1_02, bortik_1_03, bortik_2_01, bortik_2_02, bortik_2_03 |
| Utility details | drobnost_1, drobnost_2, drobnost_3 |
| Playground | kinder_item_basketball, kinder_item_besedka, kinder_item_elephant, kinder_item_giraffe, kinder_item_karusel, kinder_item_lestnica, kinder_item_petuch, kinder_item_rukochod, kinder_item_rukohod, kinder_item_stenka, kinder_item_wire, kinder_item_zamok |
| Containers | kontejner1_chz, kontejner2_chz, kontejner3_chz |
| Distinct lighting | lamppost_02_star, stolb_s_fonaryami |
| Street furniture | letterbox, table_of_names, telefoni_budka_1, telefoni_budka_2, telefoni_budka_3 |

Compare-own (12): bench_1, bench_1_br1, bench_1_br2, kinder_item_auto, kinder_item_gorka, kinder_item_gorka_2, kinder_item_pesochnica, lamppost_01, lamppost_02, lamppost_02_br, lamppost_03, lamppost_04.

Building queue (6): el_substation, garage, garaz1, garaz2, garaz3, garaz4.

Composite/split review (5): smeti_chz, strecha, sushilka, zelezo_01, zelezo_02. Do not scatter preassembled debris or drying-frame clusters indiscriminately; assess separate placements.

Reference only (2): bedna_hneda, bedna_zelena.

## Technical findings

- 50/57 models have just one visual LOD; among the 32 candidates this is 29/32. The candidate maximum near-LOD triangle estimate is 2,760. Low polygon counts are favorable, but distance optimization, shadows and thin geometry still need inspection.
- 56/57 have Geometry LOD; the exception is strecha, visually scattered flat debris. Its absent collision may be intentional.
- 15/57 have Roadway LOD. Confirm that walkable surfaces are intentional, not evidence that they work in game. Geometry/Fire/View validation, UV and material checks, and animation/interaction review remain required.
- The previous inventory uses raw XYZ extents. Apparent height aligns with the second coordinate for several previews (e.g. lamp posts); do not infer footprint or height from the raw order until Object Builder axis/orientation is verified.

## Provenance checkpoint

ArmanIII's post dated 2017-08-27 explicitly announces a source release under APL-SA: https://a3chz.blogspot.com/ . BI terms: https://www.bohemia.net/en/licenses/arma-public-license-share-alike . Attribution, noncommercial and Arma-only use, and share-alike requirements apply to covered material. The supplied v0.47 README credits GSC Game World assets, photographs from Panoramio/lplaces, Google Earth imagery, mikebart vegetation and BI assets. The release announcement is not proof every third-party contribution is covered, nor that the exact v0.47 archive is the released source archive. The DayZ port is not a substitute for checking original Arma provenance. All reviewed assets remain UNKNOWN at per-asset rights level; do not redistribute or integrate yet.

## Evidence (local, not uploaded)

Donor workspace CHZ_047 / inventory: review_props_1.jpg through review_props_3.jpg (contact sheets, visually inspected); props_review.csv, props_review.json, props_review_summary.json and build_props_review.py. SHA256:
- props_review.csv: 0f316cd5c4f6fa8f547f40b95302330251b20a93d277a005164b476e13f35421
- props_review.json: 69f86658530fbf6df34b8d62b711a31e9e913e9063286a6602b3ea0c2b23e391
- props_review_summary.json: f259c5b35d36c7cb67a9e17c4006489db9992931d3acac35af0eb159fcf9fb3

## Gate

PASS: preview-based classification for 57/57. PARTIAL: full archive visual review (remaining 1,058 models), own-library comparison and technical qualification. NO-GO: release/production intake. Proposed next step: establish original-source and per-asset licensing, then test a small permitted batch of playground models, railings and phone booths in Object Builder and Buldozer. No assets, previews or project binaries committed.

## Follow-up — direct MLOD technical screening, 2026-12-02

Rechecked all 57 original editor previews across the three contact sheets. Selected ten models for direct inspection of the converted MLOD files in the isolated CHZ_047 workspace. This is a static screen, not an Object Builder, Buldozer or engine acceptance test.

| Model (chz_ prefix omitted) | Near triangles | Shadow 10000 triangles | Shadow 11000 triangles | Geometry component tags | Diagnostic render | Proposed action |
|---|---:|---:|---:|---:|---|---|
| bortik_1_01 | 248 | 1216 | 304 | 1 | PASS | Pilot: rectangular railing |
| bortik_2_01 | 116 | 496 | 124 | 1 | PASS | Pilot: tubular railing |
| kinder_item_elephant | 1234 | 5744 | 1436 | 32 | FAIL | Inspect topology: 20 nonmanifold edges, 80 winding-conflict edges |
| kinder_item_giraffe | 1052 | 7536 | 1884 | 14 | PASS | Pilot: unique playground model |
| kinder_item_petuch | 1276 | 5568 | 1392 | 1 | PASS | Secondary candidate |
| kinder_item_karusel | 1934 | 8608 | 2152 | 107 | PASS | Review collision components and interaction |
| kinder_item_zamok | 880 | 4736 | 1184 | 42 | PASS | Review stairs, Roadway and collisions |
| telefoni_budka_1 | 388 | absent | absent | 1 | PASS | Pilot: verify collision and add suitable Fire Geometry/shadows if needed |
| lamppost_02 | 214 | 1016 | 254 | 1 | PASS | Compare own accepted G01 V3; retain own baseline |
| lamppost_04 | 602 | 2784 | 696 | 1 | FAIL | Inspect topology: 34 nonmanifold edges, 70 winding-conflict edges |

All ten nearest visual LODs have zero detected degenerate triangles, zero invalid point/normal indices and zero nonfinite UV corners. All ten have just one visual LOD. Eight untextured diagnostic renders were produced and visually reviewed. The two failures are strict mesh-validator results; investigate double-sided/open surfaces, converter effects and winding before deciding on repair. These results do not prove engine failure.

UV coordinates outside 0–1 occur in all ten models, consistent with possible tiled materials. This is not a UV overlap or material acceptance test; do not automatically clamp or unwrap. Check tiling and face assignments, and prepare new UVs only if an individual atlas is needed. Material references still point into donor CHZ textures. No independent texture loading or rights clearance was performed.

Shadow-volume LOD 10000 triangle counts are substantially higher than the near visual meshes in nine inspected models. This is a screening flag for optimization, not measured FPS or GPU cost; verify the converted representation and actual engine shadow behavior before simplification. Geometry component counts are named-selection counts, not convexity validation. The phone booth has a 12-triangle Geometry LOD, no explicit Fire/View Geometry or shadow LOD. Verify passage, sight and bullet behavior before finalizing collision/shadow requirements.

The untextured render uses raw MLOD coordinates transformed for preview (x,z,y); placement orientation remains unverified. Donor lamppost_02 has approximately 9.00 m extent along raw Y, with a silhouette broadly similar to accepted own lamp G01 V3. No exact duplicate claim, replacement or merging of models.

### Local evidence register (not published)

Relative to CHZ_047 / inventory / props_technical_20261202:

| Artifact | SHA-256 |
|---|---|
| batch.json | f1f165772cd8d154b53016133ae77533a10c19bb121445f535424abeb9bedab0 |
| screen_batch.py | d4c2ce3857585e5187e0006b4628e8f9552449b34dd82daec287d14e780e84f6 |
| mesh_review.jpg | 7eda3bed06bb29135fc614ba5231a27f47f2afd1bfc8d4091aa2dff3863ee2f4 |

Eight diagnostic PNGs are also retained locally. Existing props_review.csv hash rechecked unchanged.

### Next bounded batch and acceptance gate

Pilot order: bortik_1_01, bortik_2_01, telefoni_budka_1, kinder_item_giraffe. Verify source/asset/texture rights first; keep any permitted adaptation in an isolated candidate workspace. Inspect in Object Builder and Buldozer, check UV/materials, build justified distance and shadow LODs, validate Geometry/Fire/View/Roadway as applicable, test in Arma, record per-model passport and reproducible QA. Retain all accepted own models, including G01 V3. No donor assets or previews uploaded, no production PBO/WRP changes. Status: static screening PARTIAL; production NO-GO pending rights and QA.
