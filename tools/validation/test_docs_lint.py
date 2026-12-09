import tempfile
import unittest
from pathlib import Path
from docs_lint import routing_errors, skill_errors, link_errors, current_fields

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


class DocsLintTest(unittest.TestCase):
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
