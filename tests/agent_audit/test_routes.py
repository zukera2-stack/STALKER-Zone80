import json
import unittest
from pathlib import Path

import yaml

from tools.agent_audit.routes import route, validate


class RouteTests(unittest.TestCase):
    def setUp(self):
        self.data = yaml.safe_load(
            (Path(__file__).resolve().parents[2] / "agent-manifest.yaml").read_text(
                encoding="utf8"
            )
        )

    def test_roundtrip(self):
        for role in self.data["roles"]:
            with self.subTest(role=role):
                packet = route(self.data, role, "fixture")
                copy = json.loads(json.dumps(packet))
                self.assertEqual(
                    packet, route(self.data, role, "fixture", previous=copy)
                )
                self.assertNotIn("arma3-parallel-launch", packet["methods"])
                self.assertIn(
                    "arma3-parallel-launch",
                    route(self.data, role, "fixture", True)["methods"],
                )
                with self.assertRaises(ValueError):
                    route(self.data, role, "other", previous=copy)

    def test_role_boundaries(self):
        for role, card in self.data["roles"].items():
            self.assertEqual(
                "zone80-paths-lod" in card["skills"], role == "zone80-buildings"
            )
            self.assertEqual("zone80-grm" in card["skills"], role == "zone80-terrain")

    def test_unknown_method(self):
        self.data["roles"]["zone80-alive"]["skills"].append("obsolete")
        with self.assertRaises(ValueError):
            validate(self.data)

    def test_missing_role(self):
        del self.data["roles"]["zone80-props"]
        with self.assertRaises(ValueError):
            validate(self.data)

    def test_tampering(self):
        role = "zone80-alive"
        packet = route(self.data, role, "fixture")
        packet["review"] = "zone80-admin"
        with self.assertRaises(ValueError):
            route(self.data, role, "fixture", previous=packet)

    def test_digest_change_requires_reconciliation(self):
        role = "zone80-props"
        packet = route(self.data, role, "fixture")
        self.data["digests"]["zone80-a3ds-modeling"] = "a" * 64
        with self.assertRaises(ValueError):
            route(self.data, role, "fixture", previous=packet)

    def test_incomplete_pins(self):
        del self.data["digests"]["zone80-tool-workflow"]
        with self.assertRaises(ValueError):
            validate(self.data)

    def test_invalid_path(self):
        self.data["local_skills"].append("../unsafe")
        self.data["digests"]["../unsafe"] = "a" * 64
        with self.assertRaises(ValueError):
            validate(self.data)
