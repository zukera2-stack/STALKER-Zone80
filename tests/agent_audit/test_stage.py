import hashlib
import tempfile
import unittest
from pathlib import Path

import yaml

from tools.agent_audit.stage import stage


class StageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.local = self.root / "local"
        self.dest = self.root / "release"
        config = yaml.safe_load(
            (Path(__file__).resolve().parents[2] / "agent-manifest.yaml").read_text(
                encoding="utf8"
            )
        )
        for name in config["digests"]:
            folder = (
                self.local
                if name in config["local_skills"]
                else self.root / ".cursor/skills"
            )
            (folder / name).mkdir(parents=True)
            (folder / name / "SKILL.md").write_bytes(name.encode() + b"\r\n")
            config["digests"][name] = hashlib.sha256(name.encode() + b"\n").hexdigest()
        (self.root / "agent-manifest.yaml").write_text(yaml.safe_dump(config))

    def test_isolated_release(self):
        stage(self.root, [self.local], self.dest)
        self.assertEqual(len(list(self.dest.glob("*/SKILL.md"))), 13)
        with self.assertRaises(FileExistsError):
            stage(self.root, [self.local], self.dest)
        self.assertEqual(
            (self.dest / "zone80-paths-lod/SKILL.md").read_bytes(),
            b"zone80-paths-lod\r\n",
        )

    def test_missing_source(self):
        with self.assertRaises(ValueError):
            stage(self.root, [], self.dest)
        self.assertFalse(self.dest.exists())
