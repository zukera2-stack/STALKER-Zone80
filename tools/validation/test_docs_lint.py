import tempfile
import unittest
from pathlib import Path

from docs_lint import current_fields, link_errors, routing_errors, skill_errors

VALID = """current_package:
  id: "D12-DW STATIC-02"
  date: "2026-12-06"
  active_assignment_url: "https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7462556035"
  next: "isolated candidate"
  channel: "Cursor local terminal only; no Desktop Commander Remote for D12"
  last_good:
    status: "PARTIAL"
  gates:
    scope: "test only"
historical:
  next: "not a task"
"""


REVISED = VALID.replace(
    '  active_assignment_url:',
    '  active_assignment_url: "https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-7579174357"\n'
    '  original_d12_assignment_url:',
).replace(
    "Cursor local terminal only; no Desktop Commander Remote for D12",
    "ChatGPT via authorized Zukera Desktop Commander; Cursor not required; terrain role only",
)


class DocsLintTest(unittest.TestCase):
    def test_revised_terrain_channel(self):
        self.assertEqual(routing_errors(REVISED), [])

    def test_reject_changed_d12_scope(self):
        for old, new in (
            ("terrain role only", "all roles"),
            ("terrain role only", "terrain role only and workers"),
            ("7579174357", "7579174358"),
            ("7462556035", "7462556036"),
            ("original_d12_assignment_url", "unrelated_url"),
            ("authorized Zukera", "other"),
        ):
            with self.subTest(change=new):
                self.assertTrue(routing_errors(REVISED.replace(old, new)))

    def test_legacy_channel_cannot_be_extended(self):
        self.assertTrue(routing_errors(VALID.replace("for D12", "for D12 except workers")))

    def test_valid(self):
        self.assertEqual(routing_errors(VALID), [])
        self.assertEqual(current_fields(VALID)["next"], "isolated candidate")

    def test_unpinned(self):
        self.assertTrue(routing_errors(VALID.replace("#issuecomment-7462556035", "")))

    def test_duplicate(self):
        self.assertTrue(routing_errors(VALID.replace('  next:', '  next: "old"\n  next:')))

    def test_duplicate_package(self):
        self.assertTrue(routing_errors(VALID + VALID))

    def test_wrong_executor(self):
        self.assertTrue(routing_errors(VALID.replace("Cursor local terminal only; no Desktop Commander Remote for D12", "Desktop Commander")))

    def test_missing_gate(self):
        self.assertTrue(routing_errors(VALID.replace("  gates:", "  old_gates:")))

    def test_invalid_date(self):
        self.assertTrue(routing_errors(VALID.replace("2026-12-06", "not-a-date")))

    def test_skill(self):
        p = Path("profile/SKILL.md")
        self.assertEqual(skill_errors(p, "---\nname: profile\ndescription: test\n---\nAGENT_START active_assignment_url"), [])
        self.assertTrue(skill_errors(p, "---\nname: wrong\ndescription: test\n---\nAGENT_START"))

    def test_links(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "exists.md").touch()
            self.assertEqual(link_errors(root, root / "a.md", "[ok](exists.md#anchor)"), [])
            self.assertTrue(link_errors(root, root / "a.md", "[bad](absent.md)"))


if __name__ == "__main__":
    unittest.main()
