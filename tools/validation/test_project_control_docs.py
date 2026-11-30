"""Guard against stale agent entrypoints and unverifiable cross-stage PASS claims.

Offline, stdlib-only; does not read user files, query GitHub or execute GIS.
Update deliberately when the owner changes a project decision.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


class ProjectControlDocumentsTests(unittest.TestCase):
    def test_all_authority_documents_exist(self):
        paths = [
            "docs/PROJECT_CONTROL.md",
            "docs/PROJECT_STATE.yaml",
            "docs/REQUIREMENTS_MATRIX.md",
            "docs/VERIFICATION_LEDGER.md",
            "docs/audits/PROJECT_AUDIT_20261124.md",
            "docs/DECISIONS/ADR-0002-owner-pivot-map-and-gm-only.md",
            "docs/map/MAP_003_GM26_TILES.md",
            "docs/HANDOFF.md",
            "docs/AGENT_REPORT_TEMPLATE.md",
        ]
        for name in paths:
            with self.subTest(name=name):
                self.assertTrue((ROOT / name).is_file())

    def test_one_active_issue_shared_across_entrypoints(self):
        state = read("docs/PROJECT_STATE.yaml")
        match = re.search(r'^  active_issue: "https://github.com/[^"]+/issues/(\d+)"$', state, re.M)
        self.assertIsNotNone(match)
        active = "Issue #" + match.group(1)
        for path in ["AGENT_START.md", "docs/PROJECT_CONTROL.md",
                     "docs/HANDOFF.md", "docs/REQUIREMENTS_MATRIX.md"]:
            with self.subTest(path=path):
                self.assertIn(active, read(path))

    def test_stage_is_partial_not_game_ready(self):
        state = read("docs/PROJECT_STATE.yaml")
        self.assertIn('stage: "001-foundation"', state)
        self.assertIn('status: "PARTIAL"', state)
        self.assertIn('game_engine_load_test: false', state)
        self.assertIn('terrain_builder_import_pass: false', state)
        self.assertIn('main_contains_map_work: true', state)
        self.assertIn('integrated_baseline_sha: "306c3b3166daf0f82711645fc155c2752f6243ce"', state)
        self.assertIn('auto_merge_authorized: false', state)
        self.assertIn('stage_promotion_authorized: false', state)
        self.assertFalse((ROOT / ".github/workflows/map001-public-geodata.yml").exists(),
                         "Retired cloud acquisition workflow must not be dispatchable")

    def test_heightmap_method_is_owner_approved_local_gm(self):
        state = read("docs/PROJECT_STATE.yaml")
        self.assertIn("heights_acquired_and_exported_by:", state)
        self.assertIn("Local Global Mapper 26.2 Pro 64-bit only", state)
        self.assertIn("python_gdal_or_github_actions_new_heightmap_generation_authorized: false", state)
        # Current authority is D09 and the measured first production sector.
        decisions = read("docs/PROJECT_DECISIONS.md")
        self.assertIn("D09", decisions)
        self.assertIn("EPSG:32635/EGM2008", decisions)
        self.assertIn("map/S04_03_PRODUCTION_HEIGHT.md", decisions)
        self.assertIn("GM-only", decisions)
        height = read("docs/map/S04_03_PRODUCTION_HEIGHT.md")
        self.assertIn("GM Pro 26.2", height)
        self.assertIn("EPSG:32635", height)
        self.assertIn("Copernicus_DSM_COG_10_N51_00_E030_00_DEM", read("docs/map/MAP_003_GM26_TILES.md"))

    def test_pilot_and_world_grids_never_conflated(self):
        state = read("docs/PROJECT_STATE.yaml")
        self.assertRegex(state, r"(?m)^  grid_cells: 4096$")
        self.assertRegex(state, r"(?m)^  cell_size_m: 20$")
        self.assertRegex(state, r"(?m)^  ncols: 64$")
        self.assertRegex(state, r"(?m)^  nrows: 64$")
        self.assertRegex(state, r"(?m)^  xllcorner_m: 294373\.084$")
        self.assertRegex(state, r"(?m)^  no_data_required_for_tb: 0$")
        self.assertIn("PILOT ONLY", state)

    def test_evidence_ledger_has_independent_gates(self):
        ledger = read("docs/VERIFICATION_LEDGER.md")
        for code in ["E-006", "E-007", "E-010", "E-013", "E-014", "E-015", "E-016"]:
            with self.subTest(code=code):
                self.assertIn(code, ledger)
        for label in ["T0 docs/CI", "T2 GIS local", "T4 TB sandbox", "T5 Arma runtime"]:
            self.assertIn(label, ledger)

    def test_agent_handoff_has_all_gates_and_real_log_requirement(self):
        template = read("docs/AGENT_REPORT_TEMPLATE.md")
        for t in ("T0 GitHub", "T1 Source", "T2 Actual local", "T3 Grid", "T4 Isolated TB", "T5 Game"):
            self.assertIn(t, template)
        self.assertIn("Фактическое доказательство", template)

    def test_no_literal_escaped_newlines_in_entrypoints(self):
        for path in ["AGENTS.md", "README.md"]:
            self.assertNotIn(r"\n\n", read(path), path)

    def test_current_management_policy_and_cold_start(self):
        decisions = read("docs/PROJECT_DECISIONS.md")
        state = read("docs/PROJECT_STATE.yaml")
        start = read("AGENT_START.md")
        workspace = read("docs/AI_WORKSPACE.md")
        self.assertIn("| D11 |", decisions)
        self.assertIn("D11:", state)
        self.assertIn('branch: "main"', state)
        self.assertIn("current_package", start)
        self.assertIn("A3-first v04", decisions)
        self.assertIn("current_package.next", start)
        self.assertIn("D11", start)
        self.assertIn("Google Drive исключён", workspace)
        self.assertNotIn("drive.google.com/drive/folders/", workspace)
        self.assertIn("manifest", workspace)
        self.assertIn("SHA256", workspace)
        skill = read(".cursor/skills/zone80-luna-autonomous/SKILL.md")
        self.assertIn("restricted natural native renderer S04_03 на v03", skill)
        self.assertNotIn("modern_run.py сейчас только readiness", skill)
        self.assertIn("в текущем пакете запись на P: запрещена", skill)
        for name in [
            ".cursor/skills/arma3-tools-zone80/SKILL.md",
            ".cursor/skills/arma3-tools-zone80/references/TERRAIN_BUILDER_COMMANDS.md",
            ".cursor/skills/zone80-map003-gm-tb/SKILL.md",
            ".cursor/skills/zone80-tb-mouseless/SKILL.md",
        ]:
            with self.subTest(name=name):
                self.assertIn("регламент D11", read(name))
                self.assertNotIn("AI_WORKSPACE / Google Drive", read(name))
        self.assertIn("EPSG:32635/EGM2008", read("docs/AGENT_REPORT_TEMPLATE.md"))

    def test_reference_mirror_and_material_index(self):
        import hashlib
        idx = read("docs/LIBRARY_INDEX.md")
        mirror = (ROOT / "docs/TOOL_KNOWLEDGE.md").read_bytes()
        self.assertIn(hashlib.sha256(mirror).hexdigest(), idx)
        self.assertIn("CANONICAL_REDIRECT", idx)
        self.assertIn("AGENT_START_HISTORICAL_20261122.md", idx)
        self.assertIn("REFERENCE_MIRROR", idx)
        self.assertNotIn("current draft PR HEAD", idx)
        self.assertIn("/blob/main/AGENT_START.md", mirror.decode("utf-8"))

    def test_shared_contract_uses_owner_approved_production_grid(self):
        contract = read("docs/integration/ZONE80_ZPB_CONTRACT.md")
        self.assertIn("production grid approved by owner 29.11.2026", contract)
        self.assertIn("EPSG:32635, vertical datum EGM2008", contract)
        self.assertIn("661777.1794401305 N0=5667823.728932744", contract)
        self.assertIn("Historical pilot EPSG:32636", contract)
        self.assertIn("only S04_03 authorized", contract)
        self.assertIn("No actual placement authorized now.", contract)

    def test_hierarchical_inheritance(self):
        for path in sorted((ROOT / ".cursor/rules").glob("*.mdc")):
            with self.subTest(path=path.name):
                t = path.read_text(encoding="utf-8")
                for required in ("AGENT_START.md", "PROJECT_DECISIONS", "AGENTS.md", "current_package", "Issue #42"):
                    self.assertIn(required, t)
                for stale in ("bounded MAP-003 only", "Map:** elevation and roads only", "autonomy v2.0", "read docs/automation/LUNA_HANDOFF.md"):
                    self.assertNotIn(stale, t)
        skills = sorted((ROOT / ".cursor/skills").glob("*/SKILL.md"))
        self.assertTrue(skills)
        for path in skills:
            with self.subTest(path=path.parent.name):
                t = path.read_text(encoding="utf-8")
                self.assertIn("Наследование (метод, не допуск)", t)
                self.assertIn("PROJECT_DECISIONS", t)
                self.assertIn("current_package", t)
                self.assertNotIn("Разрешена запись только в собственный новый каталог", t)
                self.assertNotIn("**не Desktop Commander**", t)
                self.assertNotIn("source/production approval pending", t)

    def test_current_package_authority_and_historical_headings(self):
        state = read("docs/PROJECT_STATE.yaml")
        current = re.search(r"(?ms)^current_package:\n(.*?)(?=^[a-zA-Z_][a-zA-Z_0-9]*:)", state)
        self.assertIsNotNone(current)
        self.assertIn('roadmap: "docs/automation/ZONE80_CONVEYOR_PLAN.md"', current.group(1))
        self.assertRegex(current.group(1), r'(?m)^  next: ".+v04')
        self.assertIn("only current_package", state.lower())
        for path, phrase in [
            ("docs/MASTER_PLAN.md", "Текущий исполняемый план"),
            ("docs/GO_NOGO.md", "## MAP-003 — отдельные практические ворота (актуальное"),
            ("docs/automation/LUNA_HANDOFF.md", "## ACTIVE — MAP-005"),
            ("docs/REQUIREMENTS_MATRIX.md", "## Актуальные уточнения"),
        ]:
            self.assertNotIn(phrase, read(path))
        self.assertIn("Cold-start acceptance", read("docs/HANDOFF.md"))
        self.assertIn("NOT RUN", read("docs/HANDOFF.md"))

    def test_cold_start_exact_builder_and_receipt_route(self):
        state = read("docs/PROJECT_STATE.yaml")
        current = re.search(r"(?ms)^current_package:\n(.*?)(?=^[a-zA-Z_][a-zA-Z_0-9]*:)", state).group(1)
        def field(name):
            m = re.search(r'(?m)^  ' + name + r': "([^"]+)"', current)
            self.assertIsNotNone(m, name)
            return m.group(1)
        for key in ("target_profile_builder", "target_profile_report", "stock_native_render_report", "worker_source_queue_report"):
            self.assertTrue((ROOT / field(key)).is_file(), key)
        self.assertIn("EDITOR_ONLY_BLOCKED_FOR_GENERATION", field("target_asset_profile"))
        self.assertIn("HISTORICAL_TECHNOLOGY_BASELINE", field("v03_disposition"))
        self.assertIn("only", field("first_sector_authorized").lower())
        for key in ("source_cache_sha256", "sector_queue_sha256", "native_render_current_sha256", "worker_current_code_sha256"):
            self.assertRegex(field(key), r"^[0-9a-f]{64}$")
        import hashlib
        runner = ROOT / "tools/automation/grm-auto04/pipeline-v01/worker-v03-production/modern_run.py"
        self.assertEqual(hashlib.sha256(runner.read_bytes()).hexdigest(), field("worker_v04_tb_inputs_entry_sha256"))
        self.assertEqual(field("worker_current_code_sha256"), "2d01dba856e41b8a02678e6d6ae09809b493a0f464a5198c7695baaa99fb231a")
        self.assertIn("feat/zpb-prop-001", read("docs/HANDOFF.md"))
        self.assertIn("edf2d7e980b45091f74f7190980ddec7ff8e09e6", read("docs/HANDOFF.md"))

    def test_cursor_metadata_is_safe_yaml_scalar_subset(self):
        # JSON-quoted strings are valid YAML, including colons in descriptions.
        # Keep this CI test stdlib-only; native YAML parsing is also checked in cold-start QA.
        import json
        paths = list((ROOT / ".cursor/skills").glob("*/SKILL.md")) + list((ROOT / ".cursor/rules").glob("*.mdc"))
        for path in paths:
            with self.subTest(path=path):
                text = path.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---\n"))
                front = text.split("---", 2)[1]
                desc = re.search(r"(?m)^description: (.+)$", front)
                self.assertIsNotNone(desc)
                self.assertIsInstance(json.loads(desc.group(1)), str)

    def test_v04_recovery_remains_review_only(self):
        state = read("docs/PROJECT_STATE.yaml")
        current = re.search(r"(?ms)^current_package:\n(.*?)(?=^[a-zA-Z_][a-zA-Z_0-9]*:)", state).group(1)
        self.assertIn("exact recovery on disk and native catalog review PASS", current)
        self.assertIn("EDITOR_ONLY_BLOCKED_FOR_GENERATION", current)
        for key in ("target_profile_recovery_receipt_sha256", "target_profile_native_review_receipt_sha256", "target_profile_native_catalog_sha256"):
            self.assertRegex(current, key + r': "[0-9a-f]{64}"')
        parser = read("tools/automation/grm-auto04/pipeline-v01/worker-v03-production/stage2-assets/Program.cs")
        self.assertIn('args[0]=="--review-v04"', parser)
        self.assertIn("V04_NATIVE_ASSET_REVIEW_ONLY_BLOCKED_FOR_GENERATION", parser)
        self.assertIn("e2c4963027c0d8da854511772c91ca23db7238feb608136c836f8e10ac58c27e", parser)
        self.assertIn("Check(Hash(config)==expectedConfig", parser)
        self.assertIn("stock material Data must be absent/null", parser)

    def test_owned_ice_native_review_only(self):
        state = read("docs/PROJECT_STATE.yaml")
        current = re.search(r"(?ms)^current_package:\n(.*?)(?=^[a-zA-Z_][a-zA-Z_0-9]*:)", state).group(1)
        self.assertIn("OWNED_ICE_NATIVE_EXPORT_PASS_REVIEW_ONLY", current)
        for key in ("target_owned_ice_profile_sha256", "target_owned_ice_receipt_sha256", "target_owned_ice_conversion_receipt_sha256"):
            self.assertRegex(current, key + r': "[0-9a-f]{64}"')
        parser = read("tools/automation/grm-auto04/pipeline-v01/worker-v03-production/stage2-assets/Program.cs")
        for marker in ("--bind-v04-ice", "TerrainMaterialDataFormat.PAA", "UnpackEmbeddedFiles", "MaterialConfigGenerator.GenerateConfigFiles", "ImageryCompiler.MakeRvMat", "Zone80Ice", "approved_for_generation=false", "native output whitelist"):
            self.assertIn(marker, parser)

    def test_owned_ice_installed_dependencies_review_only(self):
        import json
        import hashlib
        path = ROOT / "configs/grm/zone80-v04-owned-ice.dependencies.review.json"
        m = json.loads(path.read_text(encoding="utf-8"))
        self.assertFalse(m["approved_for_generation"])
        self.assertEqual(m["profile_sha256"], "227bc137747c6bd233e2e70b37d11f2c01e4a9ba93364bce7978fee3b5b0a179")
        self.assertEqual(m["native_required_addons_emitted"], ["A3_Map_Data"])
        self.assertEqual((m["stock_references"], m["native_archive_owners"], m["selected_config_count"]), (201, 24, 76))
        self.assertEqual(len(m["direct_required_addons_candidate"]), 34)
        self.assertEqual(sum(r["leaf_count"] for r in m["direct_required_addons_candidate"]), 201)
        self.assertEqual(len(m["formerly_unresolved_declared_classes"]), 28)
        self.assertTrue(all(len(r["providers"]) == 1 for r in m["direct_required_addons_candidate"] + m["formerly_unresolved_declared_classes"]))
        self.assertTrue(m["world_config_fixture"]["synthetic_geography"])
        self.assertEqual(len(m["world_config_fixture"]["native_outputs"]), 7)
        self.assertEqual(m["remaining_gates"]["production_generation"], "FORBIDDEN")
        state = read("docs/PROJECT_STATE.yaml")
        self.assertIn(hashlib.sha256(path.read_bytes()).hexdigest(), state)
        parser = read("tools/automation/grm-auto04/pipeline-v01/worker-v03-production/stage2-assets/Program.cs")
        for marker in ("--review-world-config", "--review-pbo-deps", "PboFileSystem", "ReadAsConfig", "nearest_leaf_configs", "PBO_METADATA_REVIEW_ONLY"):
            self.assertIn(marker, parser)

    def test_model_reference_review_only(self):
        import json
        import hashlib
        path = ROOT / "configs/grm/zone80-v04-owned-ice.model-dependencies.review.json"
        m = json.loads(path.read_text(encoding="utf-8"))
        self.assertFalse(m["approved_for_generation"])
        self.assertEqual(m["profile_sha256"], "227bc137747c6bd233e2e70b37d11f2c01e4a9ba93364bce7978fee3b5b0a179")
        self.assertEqual(m["counts"]["stock_total_paths"], 1074)
        self.assertEqual(sum(m["candidate_patch_leaf_counts"].values()), 1074)
        self.assertEqual(len(m["candidate_patch_leaf_counts"]), 42)
        self.assertEqual(len(m["new_patch_candidates"]), 8)
        self.assertEqual(m["remaining_gates"]["production_generation"], "FORBIDDEN")
        self.assertIn(hashlib.sha256(path.read_bytes()).hexdigest(), read("docs/PROJECT_STATE.yaml"))
        parser = read("tools/automation/grm-auto04/pipeline-v01/worker-v03-production/stage2-assets/Program.cs")
        for marker in ("--review-model-deps", "--review-model-extra-deps", "ReadODOL", "GetTextures()", "GetMaterials()", "MODEL_EXTRA_PBO_METADATA_REVIEW_ONLY"):
            self.assertIn(marker, parser)

    def test_patch_closure_review_only(self):
        import json
        import hashlib
        path = ROOT / "configs/grm/zone80-v04-owned-ice.patch-closure.review.json"
        m = json.loads(path.read_text(encoding="utf-8"))
        self.assertFalse(m["approved_for_generation"])
        self.assertEqual(m["profile_sha256"], "227bc137747c6bd233e2e70b37d11f2c01e4a9ba93364bce7978fee3b5b0a179")
        self.assertEqual(m["counts"]["reachable_classes"], 1001)
        self.assertEqual(m["counts"]["installed_metadata_or_prior_verified_classes"], 998)
        self.assertEqual(len(m["static_reconciliation"]), 3)
        self.assertEqual(m["mixed_graph_unresolved"], [])
        self.assertEqual(m["mixed_graph_cycles"], [])
        self.assertEqual(len(set(m["candidate_requiredAddons"])), 42)
        self.assertEqual(m["synthetic_config"]["readback_addons"], 42)
        self.assertEqual(m["remaining_gates"]["production_generation"], "FORBIDDEN")
        self.assertEqual(m["remaining_gates"]["installed_parity_three_config_classes"], "NOT_RUN")
        self.assertIn(hashlib.sha256(path.read_bytes()).hexdigest(), read("docs/PROJECT_STATE.yaml"))

    def test_parallel_runtime_policy_inherited_without_waiving_gates(self):
        path = "docs/automation/ARMA_PARALLEL_RUNTIME_PROTOCOL.md"
        protocol = read(path)
        for marker in ("dedicated server", "headless client", "Само наличие чужого процесса Arma НЕ блокер", "отдельный предметный допуск", "TCP/UDP", "run receipt", "PID + start time", "только при отдельном разрешении", "NOT RUN"):
            self.assertIn(marker, protocol)
        self.assertIn("automation/ARMA_PARALLEL_RUNTIME_PROTOCOL.md", read("docs/PROJECT_DECISIONS.md"))
        self.assertIn(path, read("AGENTS.md"))
        self.assertIn(path, read("docs/PROJECT_STATE.yaml"))
        for skill in ("zone80-desktop-commander", "zone80-luna-autonomous", "zone80-grm", "arma3-tools-zone80"):
            self.assertIn(path, read(".cursor/skills/" + skill + "/SKILL.md"))
        self.assertIn("Native launch only separately authorized", read("docs/integration/MINIMAL_DEPENDENCIES.md"))

    def test_own_world_fixture_review_only(self):
        import json
        import hashlib
        path = ROOT / "configs/grm/zone80-v04-owned-ice.world-fixture.review.json"
        m = json.loads(path.read_text(encoding="utf-8"))
        self.assertFalse(m["approved_for_generation"])
        self.assertTrue(m["synthetic_geography"])
        self.assertEqual((m["size_m"], m["grid"], m["cell_m"], m["materials"]), (2048, 128, 16, 11))
        self.assertEqual(m["objects"], 0)
        self.assertEqual(m["packed_entries"], 85)
        self.assertEqual(m["required_addons"], 42)
        self.assertTrue(m["wrp_readback"]["material_cells_exact"])
        self.assertEqual(m["binarize"]["status"], "DIAGNOSTICS_OPEN_NOT_CLEAN_BUILD")
        self.assertEqual(m["remaining_gates"]["world_runtime"], "NOT_RUN")
        self.assertEqual(m["remaining_gates"]["production_generation"], "FORBIDDEN")
        self.assertIn(hashlib.sha256(path.read_bytes()).hexdigest(), read("docs/PROJECT_STATE.yaml"))
        source = read("tools/automation/grm-auto04/pipeline-v01/worker-v03-production/stage2-assets/Program.cs")
        for marker in ("--build-own-world-fixture", "--verify-own-wrp", "--pack-own-fixture", "new WrpCompiler", "new ImageryCompiler", "no stock assets packed"):
            self.assertIn(marker, source)

    def test_binarize_investigation_does_not_promote_incomplete_build(self):
        import json
        import hashlib
        path = ROOT / "configs/grm/zone80-v04-owned-ice.binarize-investigation.review.json"
        m = json.loads(path.read_text(encoding="utf-8"))
        self.assertFalse(m["approved_for_generation"])
        self.assertEqual(m["baseline"]["named_stock_models"], 35)
        self.assertEqual([x["no_entry_lines"] for x in m["passes"]], [933, 416, 77, 73])
        self.assertEqual(m["passes"][-1]["named_stock_models"], 0)
        self.assertEqual(m["passes"][-1]["assert_rls"], 0)
        self.assertEqual(m["final_residual"]["own_rvmat_path_resolution"], 25)
        self.assertFalse(m["p_prefix_exists"])
        self.assertEqual(m["successor_pbo"], "NOT_BUILT")
        self.assertIn("Explicit owner approval", m["remaining_action"])
        self.assertIn(hashlib.sha256(path.read_bytes()).hexdigest(), read("docs/PROJECT_STATE.yaml"))

    def test_staged_fixture_review_only(self):
        import json
        import hashlib
        path = ROOT / "configs/grm/zone80-v04-owned-ice.staged-world-fixture.review.json"
        m = json.loads(path.read_text(encoding="utf-8"))
        self.assertFalse(m["approved_for_generation"])
        self.assertEqual(m["staged_files"], 144)
        self.assertEqual(m["pbo_entries"], 85)
        self.assertEqual(m["unchanged_entries"], 84)
        self.assertEqual(m["wrp_cells"], 16384)
        self.assertEqual([m[k] for k in ("model_errors", "material_errors", "texture_errors", "asserts")], [0, 0, 0, 0])
        self.assertEqual(m["no_entry"], 73)
        self.assertEqual(m["runtime"], "NOT_RUN")
        self.assertIn(hashlib.sha256(path.read_bytes()).hexdigest(), read("docs/PROJECT_STATE.yaml"))

    def test_worker_v04_input_migration_is_not_production(self):
        import json
        import hashlib
        import importlib.util
        path = ROOT / "configs/grm/zone80-v04-owned-ice.worker-migration.review.json"
        m = json.loads(path.read_bytes())
        self.assertFalse(m["approved_for_generation"])
        self.assertFalse(m["native"]["rendered"])
        self.assertFalse(m["native"]["placement"])
        self.assertEqual(m["generation"],"NOT_RUN")
        self.assertEqual(m["authorized_sectors"],1)
        self.assertEqual((m["original_source_files"],m["reused_raster_files"]),(4,9))
        self.assertEqual(m["native"]["roots"],323)
        self.assertTrue(m["legacy_unchanged"])
        self.assertEqual(len(m["identity_inputs"]["legacy"]),10)
        self.assertIn(hashlib.sha256(path.read_bytes()).hexdigest(),read("docs/PROJECT_STATE.yaml"))
        worker = ROOT / "tools/automation/grm-auto04/pipeline-v01/worker-v03-production"
        spec = importlib.util.spec_from_file_location("v04_migration_review",worker/"v04_migration.py")
        gate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gate)
        self.assertEqual(gate.identity(m["identity_inputs"]),m["identity"])
        self.assertNotEqual(gate.identity(dict(m["identity_inputs"],profile="wrong")),m["identity"])
        cfg=ROOT/"configs/grm"
        mission=json.loads((cfg/"zone80-v04-owned-ice.world-mission-runtime.review.json").read_bytes())
        staged=json.loads((cfg/"zone80-v04-owned-ice.staged-world-fixture.review.json").read_bytes())
        patch=json.loads((cfg/"zone80-v04-owned-ice.patch-closure.review.json").read_bytes())
        gate.exact_review(mission,staged,patch)
        with self.assertRaises(ValueError):
            gate.exact_review(dict(mission,approved_for_generation=True),staged,patch)
        with self.assertRaises(ValueError):
            gate.exact_review(dict(mission,surface_samples_pass=0),staged,patch)
        # Historical measured input-only implementation is pinned in the prior commit.
        self.assertEqual(m["identity_inputs"]["gate"],"a6d51c7d77b3a22028cb5cae9de471def5929b493842dd47f582d723efa02a85")
        self.assertEqual(m["identity_inputs"]["entry"],"7e0c08c0265a91ddac42b8cfa9aa19a9890c7fff091c159fad57f8b84927e9c9")

    def test_v04_natural_candidate_is_separate_and_review_only(self):
        import json
        import hashlib
        path = ROOT / "configs/grm/zone80-v04-owned-ice.natural-render.review.json"
        m = json.loads(path.read_bytes())
        self.assertEqual(m["status"],"PASS_V04_NATIVE_NATURAL_CANDIDATE")
        self.assertFalse(m["approved_for_generation"])
        self.assertFalse(m["production_release"])
        self.assertFalse(m["placement"])
        self.assertFalse(m["full_geography"])
        self.assertEqual(m["qc"]["pixels"],1048576)
        self.assertEqual(sum(m["qc"]["colors"].values()),1048576)
        self.assertEqual(len(m["qc"]["colors"]),5)
        self.assertTrue(m["qc"]["opaque"])
        self.assertEqual(m["qc"]["native_builders"],24)
        self.assertEqual(m["differing_v03_pixels"],1)
        self.assertEqual(m["execution"]["job_limit_bytes"],4*1024**3)
        self.assertTrue(m["execution"]["job_absent"])
        self.assertEqual(m["duplicate_attempt"],"REJECTED_BEFORE_OUTPUT")
        self.assertTrue(m["legacy_unchanged"])
        self.assertNotEqual(m["identity"],m["identity_inputs"]["migration_identity"])
        self.assertIn(hashlib.sha256(path.read_bytes()).hexdigest(),read("docs/PROJECT_STATE.yaml"))
        worker=ROOT/"tools/automation/grm-auto04/pipeline-v01/worker-v03-production"
        for file,key in (("modern_run.py","entry"),("v04_migration.py","gate"),("v04_natural_qc.py","qc_source"),("native-render/v04-natural-runtime-pins.json","runtime")):
            if key=="entry":
                self.assertIn(m["identity_inputs"][key],read("docs/PROJECT_STATE.yaml"))
            else:
                self.assertEqual(hashlib.sha256((worker/file).read_bytes()).hexdigest(),m["identity_inputs"][key])

    def test_road_water_review_is_partial_and_preserves_candidate(self):
        import json
        import hashlib
        path = ROOT / "configs/grm/zone80-v04-owned-ice.road-water-admission.review.json"
        m = json.loads(path.read_bytes())
        for key in ("approved_for_generation","coordinates_exported","placement","rendered","heights_modified","full_geography","production_release"):
            self.assertFalse(m[key])
        self.assertEqual(m["road_status"],"BLOCKED_NO_ROOTS_IN_STRICT_PUBLIC_ALLOWLIST")
        self.assertEqual(m["native_roads"],0)
        self.assertEqual(m["hydrography_status"],"PARTIAL_NATIVE_GEOMETRY_ONLY")
        self.assertEqual((m["native_lake_polygons"],m["native_water_paths"],m["native_water_polygons"]),(9,12,12))
        self.assertTrue(m["natural_unchanged"] and m["legacy_unchanged"] and m["job_absent"])
        self.assertEqual(set(m["builder_calls"]),{"RoadsData","RailwaysData","LakesData","WatercoursesData"})
        worker=ROOT/"tools/automation/grm-auto04/pipeline-v01/worker-v03-production/native-render"
        self.assertEqual(hashlib.sha256((worker/"Program.cs").read_bytes()).hexdigest(),m["base_native_source_sha256"])
        self.assertEqual(hashlib.sha256((worker/"road-water-review.patch").read_bytes()).hexdigest(),m["review_patch_sha256"])
        self.assertIn(hashlib.sha256(path.read_bytes()).hexdigest(),read("docs/PROJECT_STATE.yaml"))

    def test_water_geometry_qc_does_not_authorize_combined_render(self):
        import json
        import hashlib
        path = ROOT / "configs/grm/zone80-v04-owned-ice.water-qc.review.json"
        m = json.loads(path.read_bytes())
        q = m["quality"]
        self.assertEqual(q["polygon_total"],21)
        for key in ("invalid_polygons","out_of_bounds_polygons","overlap_pairs","lake_roots_edge_affected","non_simple_paths"):
            self.assertEqual(q[key],0)
        self.assertEqual(q["core_union_area_m2"],q["inset_union_area_m2"])
        self.assertLess(max(q["inset_missing_area_m2"],q["inset_extra_area_m2"]),0.1)
        self.assertEqual(q["watercourse_roots_after_lake_cut"],12)
        self.assertEqual(q["adjacent_sector_seams"],"NOT_RUN")
        self.assertEqual(q["source_completeness"],"NOT_VERIFIED")
        self.assertEqual(m["combined_mask_status"],"BLOCKED_GM_ONLY_ELEVATION_CONTRACT")
        self.assertEqual(m["road_status"],"BLOCKED_NO_INDEPENDENT_CIVILIAN_SOURCE_EVIDENCE")
        for key in ("approved_for_generation","rendered","heights_modified","coordinates_exported","placement","production_release"):
            self.assertFalse(m[key])
        self.assertTrue(m["natural_unchanged"] and m["legacy_unchanged"])
        worker=ROOT/"tools/automation/grm-auto04/pipeline-v01/worker-v03-production/native-render"
        self.assertEqual(hashlib.sha256((worker/"water-qc-review.patch").read_bytes()).hexdigest(),m["review_patch_sha256"])
        self.assertIn(hashlib.sha256(path.read_bytes()).hexdigest(),read("docs/PROJECT_STATE.yaml"))

    def test_game_copy_is_not_geographic_master(self):
        import json
        import hashlib
        path = ROOT / "configs/grm/zone80-v04-owned-ice.game-height.review.json"
        m = json.loads(path.read_bytes())
        a = m["adaptation"]
        self.assertEqual(a["cells"],262144)
        self.assertEqual(a["changed_cells"],226)
        self.assertEqual(a["lowered_cells"],226)
        self.assertEqual(a["raised_cells"],0)
        self.assertTrue(a["master_bytes_unchanged"])
        self.assertNotEqual(a["master_sha256"],a["game_sha256"])
        self.assertEqual(a["native_detected_lakes"],2)
        self.assertEqual(m["boundary_changed_cells"],0)
        self.assertEqual(m["acceptance"],"PARTIAL_HEIGHT_CANDIDATE_ONLY")
        self.assertEqual(m["combined_mask_status"],"NOT_RUN")
        self.assertFalse(m["approved_for_generation"])
        self.assertFalse(m["production_release"])
        self.assertIn(hashlib.sha256(path.read_bytes()).hexdigest(),read("docs/PROJECT_STATE.yaml"))
        self.assertIn("игровую копию высот",read("docs/PROJECT_DECISIONS.md"))

    def test_native_lake_eligibility_and_same_attempt_pair(self):
        import json
        import hashlib
        ep = ROOT / "configs/grm/zone80-v04-owned-ice.lake-eligibility.review.json"
        cp = ROOT / "configs/grm/zone80-v04-owned-ice.natural-water-paired.review.json"
        e = json.loads(ep.read_bytes())
        c = json.loads(cp.read_bytes())
        q=e["lakeEligibility"]
        self.assertEqual((q["total"],q["rejected_area"],q["rejected_inset"],q["eligible"],q["eligible_matched"]),(9,0,7,2,2))
        self.assertEqual(q["eligible_unmatched"],0)
        self.assertFalse(e["rerun_game_hash_equal"])
        self.assertEqual(c["lake_eligibility_receipt_sha256"],e["receipt_sha256"])
        self.assertEqual(c["combined_roots"],364)
        self.assertEqual(len(c["builder_calls"]),24)
        self.assertEqual(sum(c["colors"].values()),1048576)
        self.assertEqual(c["colors"]["173,216,230"],c["water_pixels"])
        self.assertEqual(c["native_lakes"],2)
        self.assertEqual(c["unrepresented_lake_contours"],7)
        self.assertEqual(c["changed_cells"],226)
        self.assertEqual(c["boundary_changed_cells"],0)
        self.assertEqual(c["files"]["game-height.f32"],c["game_sha256"])
        self.assertEqual(c["files"]["idmap.rgba"],c["idmap_sha256"])
        self.assertNotEqual(c["game_sha256"],c["master_sha256"])
        self.assertEqual(c["independent_delta_qc"],"PASS")
        self.assertEqual(c["png_rgba_parity"],"PASS")
        self.assertFalse(c["production_release"])
        self.assertFalse(c["approved_for_generation"])
        self.assertFalse(c["placement"])
        self.assertTrue(c["legacy_unchanged"] and c["natural_unchanged"] and c["existing_game_height_unchanged"])
        for p,m,name in ((ep,e,"lake-eligibility-review.patch"),(cp,c,"natural-water-paired-review.patch")):
            self.assertIn(hashlib.sha256(p.read_bytes()).hexdigest(),read("docs/PROJECT_STATE.yaml"))
            patch=ROOT/"tools/automation/grm-auto04/pipeline-v01/worker-v03-production/native-render"/name
            self.assertEqual(hashlib.sha256(patch.read_bytes()).hexdigest(),m["review_patch_sha256"])
        ident={"master":c["master_sha256"],"game":c["game_sha256"],"mask":c["idmap_sha256"],"satellite":c["satmap_sha256"],"input":c["combined_input_sha256"],"runtime":c["native_dll_sha256"]}
        self.assertEqual(hashlib.sha256(json.dumps(ident,sort_keys=True,separators=(",",":")).encode()).hexdigest(),c["pair_identity"])

    def test_pair_checkpoint_review(self):
        import json
        import hashlib
        p=ROOT/"configs/grm/zone80-v04-owned-ice.pair-checkpoint.review.json"
        m=json.loads(p.read_bytes())
        self.assertFalse(m["approved_for_generation"])
        self.assertFalse(m["production_release"])
        self.assertFalse(m["placement"])
        self.assertEqual(m["actual_process_interruption"]["exit_code"],79)
        self.assertEqual(m["actual_process_interruption"]["recovery"],"RECOVERED_VERIFIED_PAIR")
        self.assertEqual(m["pointer_sha256"],m["journal_sha256"])
        self.assertEqual(m["tests"]["mixed_pair_metadata"],"REJECTED")
        self.assertEqual(len(m["vegetation_contract"]["groups"]),7)
        w=ROOT/"tools/automation/grm-auto04/pipeline-v01/worker-v03-production"
        self.assertEqual(hashlib.sha256((w/"v04_pair_checkpoint.py").read_bytes()).hexdigest(),m["module_sha256"])
        self.assertIn(hashlib.sha256(p.read_bytes()).hexdigest(),read("docs/PROJECT_STATE.yaml"))

    def test_vegetation_geometry_diagnostic_is_not_accepted(self):
        import json
        import hashlib
        p=ROOT/"configs/grm/zone80-v04-owned-ice.vegetation-geometry.review.json"
        m=json.loads(p.read_bytes())
        self.assertEqual(m["geometry_acceptance"],"PARTIAL_INVALID_AND_CONTEXT_MISMATCH")
        self.assertEqual(sum(v["polygons"] for v in m["zones"].values()),467)
        self.assertEqual(sum(v["invalid"] for v in m["zones"].values()),3)
        self.assertEqual(sum(v["outside"] for v in m["zones"].values()),0)
        self.assertEqual(len(m["builder_calls"]),21)
        self.assertEqual(m["strict_attempt"]["exit_code_observed"],2)
        self.assertFalse(m["prior_pair_game_hash_equal"])
        self.assertFalse(m["same_attempt_attachment"])
        for k in ("approved_for_generation","production_release","placement","rendered","geometry_exported","full_geography"):
            self.assertFalse(m[k])
        self.assertTrue(m["pair_unchanged"] and m["legacy_unchanged"])
        w=ROOT/"tools/automation/grm-auto04/pipeline-v01/worker-v03-production/native-render"
        for name,key in (("vegetation-geometry-review.patch","strict_patch_sha256"),("vegetation-diagnostic-review.patch","diagnostic_patch_sha256")):
            self.assertEqual(hashlib.sha256((w/name).read_bytes()).hexdigest(),m[key])
        self.assertIn(hashlib.sha256(p.read_bytes()).hexdigest(),read("docs/PROJECT_STATE.yaml"))

    def test_native_state_restore_and_repair_review(self):
        import json
        import hashlib
        p=ROOT/"configs/grm/zone80-v04-owned-ice.native-state-repair.review.json"
        m=json.loads(p.read_bytes())
        v=m["persisted"]
        self.assertTrue(v["native_writeback_exact"] and v["no_elevation_rebuild"] and v["restored_same_grid_reference"])
        self.assertEqual(v,m["restore_receipt"]["persisted"])
        self.assertEqual(v["final_changed_cells"],3844)
        self.assertEqual(v["boundary_changed_cells"],24)
        self.assertEqual(m["restore_receipt"]["failed_native_read"]["exit_code_observed"],2)
        self.assertEqual(m["restore_receipt"]["total_unresolved"],3)
        self.assertEqual((m["total_invalid"],m["total_repaired"],m["total_unresolved"]),(3,3,0))
        self.assertEqual(sum(z["polygons"] for z in m["zones"].values()),473)
        self.assertEqual(sum(z["invalid"]+z["outside"] for z in m["zones"].values()),0)
        self.assertTrue(all(z["max_area_delta_m2"]==0 for z in m["repairs"].values()))
        self.assertEqual(m["combined_mask_status"],"NOT_RUN_ON_FINAL_GRID")
        self.assertEqual(m["boundary_status"],"BLOCKED_24_CHANGED_EDGE_CELLS_SEAMS_NOT_RUN")
        for k in ("approved_for_generation","production_release","placement","rendered","geometry_exported","geometry_state_persisted","same_attempt_attachment"):
            self.assertFalse(m[k])
        self.assertTrue(m["pair_unchanged"] and m["legacy_unchanged"])
        w=ROOT/"tools/automation/grm-auto04/pipeline-v01/worker-v03-production/native-render"
        for name,h in m["patches"].items():
            self.assertEqual(hashlib.sha256((w/name).read_bytes()).hexdigest(),h)
        self.assertIn(hashlib.sha256(p.read_bytes()).hexdigest(),read("docs/PROJECT_STATE.yaml"))

    def test_first_sector_handoff_is_not_tb_acceptance(self):
        import json
        import hashlib
        p=ROOT/"configs/grm/zone80-v04-owned-ice.sector-handoff.review.json"
        m=json.loads(p.read_bytes())
        self.assertEqual(len(m["files"]),11)
        self.assertEqual(m["measured_repeat"],"SKIP_VERIFIED_HANDOFF")
        self.assertEqual(m["native_tb_import"],"NOT_RUN")
        self.assertEqual(m["native_tb_mapframe"],"NOT_RUN")
        self.assertEqual(len(m["materials"]),6)
        self.assertEqual(len(m["missing_base_rvmat_colors"]),2)
        self.assertEqual(m["files"]["game-height.f32"],m["game_height_sha256"])
        self.assertEqual(m["files"]["gm-master.f32"],m["source_master_sha256"])
        self.assertEqual(m["files"]["idmap.rgba"],m["mask_sha256"])
        for k in ("approved_for_generation","production_release","placement"):
            self.assertFalse(m[k])
        w=ROOT/"tools/automation/grm-auto04/pipeline-v01/worker-v03-production"
        self.assertEqual(hashlib.sha256((w/"v04_sector_handoff.py").read_bytes()).hexdigest(),m["module_sha256"])
        self.assertIn(hashlib.sha256(p.read_bytes()).hexdigest(),read("docs/PROJECT_STATE.yaml"))

    def test_native_tb_inputs_not_editor_acceptance(self):
        import json
        import hashlib
        p=ROOT/"configs/grm/zone80-v04-owned-ice.tb-inputs.review.json"
        m=json.loads(p.read_bytes())
        self.assertEqual(len(m["files"]),19)
        self.assertEqual(m["native_base_rvmat"],11)
        self.assertTrue(m["exact_texture_references"])
        self.assertEqual(m["sector_origin_m"],[240960,30720])
        self.assertLess(m["asc_max_float32_delta_m"],0.01)
        self.assertEqual(m["native_tb_import"],"NOT_RUN")
        self.assertEqual(m["native_tb_mapframe"],"NOT_RUN")
        self.assertFalse(m["p_write_authorized"] or m["approved_for_generation"] or m["production_release"])
        w=ROOT/"tools/automation/grm-auto04/pipeline-v01/worker-v03-production"
        self.assertEqual(hashlib.sha256((w/"v04_tb_checkpoint.py").read_bytes()).hexdigest(),m["worker_checkpoint_sha256"])
        self.assertEqual(hashlib.sha256((w/"tb-native-handoff/Program.cs").read_bytes()).hexdigest(),m["native_source_sha256"])
        self.assertEqual(hashlib.sha256((w/"tb-native-handoff/NativeAssets.csproj").read_bytes()).hexdigest(),m["native_project_sha256"])
        self.assertEqual(hashlib.sha256((w/"tb-native-handoff/NuGet.Config").read_bytes()).hexdigest(),m["native_nuget_sha256"])
        self.assertIn(hashlib.sha256(p.read_bytes()).hexdigest(),read("docs/PROJECT_STATE.yaml"))

    def test_tb_material_install_not_native_import(self):
        import json
        import hashlib
        p=ROOT/"configs/grm/zone80-v04-owned-ice.tb-material-install.review.json"
        m=json.loads(p.read_bytes())
        self.assertEqual(m["file_count"],14)
        self.assertEqual(len(m["files"]),14)
        self.assertTrue(all(n.startswith("zone80/data/gdt/") for n in m["files"]))
        self.assertEqual(m["stock_references_unchanged"],20)
        self.assertEqual(m["common_files_unchanged"],2)
        self.assertTrue(m["source_pair_unchanged"] and m["p_root_only_new_zone80"])
        self.assertTrue(m["launch_observation"]["ready"])
        self.assertFalse(m["launch_observation"]["own_foreground"])
        self.assertFalse(m["production_release"] or m["approved_for_generation"] or m["placement"] or m["wrp"])
        self.assertEqual(m["native_tb_import"],"NOT_RUN")
        self.assertEqual(m["native_tb_save"],"NOT_RUN")
        self.assertIn(hashlib.sha256(p.read_bytes()).hexdigest(),read("docs/PROJECT_STATE.yaml"))

    def test_history_not_silently_rewritten(self):
        # Old FAIL and later PASS must both remain visible.
        progress = read("docs/map/MAP_001_PROGRESS.md")
        self.assertIn("операция была отменена", progress.lower())
        self.assertIn("exit 0", progress)
        self.assertIn("253 NoData", progress)
        self.assertIn("Issue #42", progress)


if __name__ == "__main__":
    unittest.main()
