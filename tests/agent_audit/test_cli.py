import json
import shutil
import tempfile
import unittest
from pathlib import Path

import yaml

from tools.agent_audit.cli import audit, inventory


class AuditTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        source = Path(__file__).resolve().parents[2]
        for name in (
            "agent-manifest.yaml",
            "AGENTS.md",
            "AGENT_START.md",
            "docs/HANDOFF.md",
            "docs/GO_NOGO.md",
            "docs/PROJECT_DECISIONS.md",
            "docs/PROJECT_STATE.yaml",
        ):
            (self.root / name).parent.mkdir(exist_ok=True)
            shutil.copyfile(source / name, self.root / name)
        shutil.copytree(source / ".cursor/skills", self.root / ".cursor/skills")

    def categories(self, snapshot=None, level="CRITICAL"):
        return {
            x["check"]
            for x in audit(self.root, snapshot or {})["findings"]
            if x["level"] == level
        }

    def test_baseline(self):
        self.assertEqual(self.categories(), set())
        self.assertIn("versions", self.categories(level="INFO"))

    def test_missing_and_duplicate(self):
        row = {"agent_id": "zone80-alive"}
        self.assertIn("agents", self.categories({"live": [row, row]}))

    def test_handoff_and_routing(self):
        (self.root / "docs/HANDOFF.md").write_text("")
        (self.root / "AGENT_START.md").write_text("[dead](missing.md)")
        self.assertTrue({"handoff", "inheritance"} <= self.categories())
        self.assertIn("links", self.categories(level="WARNING"))

    def test_conflict(self):
        path = self.root / "docs/PROJECT_STATE.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf8"))
        data["current_package"].update(
            id="D12",
            channel="Cursor-only via Desktop Commander",
            active_assignment_url="bad",
        )
        path.write_text(json.dumps(data))
        self.assertTrue({"state", "permissions"} <= self.categories())

    def test_metadata(self):
        path = next((self.root / ".cursor/skills").glob("*/SKILL.md"))
        path.write_text("---\nname: wrong\n---\n")
        self.assertIn("skills", self.categories())
        path.unlink()
        self.assertIn("links", self.categories())

    def test_versions(self):
        folder = self.root / ".cursor/skills"
        path = next(folder.glob("*/SKILL.md"))
        before = inventory(folder)
        path.write_bytes(
            path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        )
        self.assertEqual(before, inventory(folder))
        path.write_bytes(path.read_bytes() + b"changed")
        self.assertIn(
            "versions", self.categories({"hashes": {"copy": before}}, "WARNING")
        )
