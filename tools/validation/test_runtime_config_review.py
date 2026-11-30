"""Synthetic log contract tests, not Arma execution."""
import unittest
from runtime_config_review import probe, read_log

TOKEN = "0123456789abcdef0123456789abcdef"


def fixture(token=TOKEN):
    _, keys = probe(token)
    return "\n".join('15:00:00 "ZONE80_CFGQA|' + token + "|" + v + '"' for v in
                     ["BEGIN", *[k + "|1" for k in keys], "END"]).encode()


class RuntimeReviewTests(unittest.TestCase):
    def test_exact_scope(self):
        code, keys = probe(TOKEN)
        self.assertEqual(len(keys), 46)
        for forbidden in ("CfgSurfaces", "CfgSurfaceCharacters", "createVehicle", "execVM", "loadFile"):
            self.assertNotIn(forbidden, code)

    def test_expected_records_never_grant_production(self):
        result = read_log(fixture(), TOKEN)
        self.assertEqual(result["checks"], 46)
        self.assertFalse(result["approved_for_generation"])
        self.assertEqual(result["launch_provenance"], "NOT_VERIFIED_BY_THIS_PARSER")

    def test_reject_failure(self):
        with self.assertRaises(ValueError):
            read_log(fixture().replace(b"|1", b"|0", 1), TOKEN)

    def test_reject_incomplete_duplicate_and_stale(self):
        raw = fixture()
        for bad in (raw.rsplit(b"\n", 1)[0], raw+b"\n"+raw, fixture("f"*32)):
            with self.subTest(bad=bad[:50]), self.assertRaises(ValueError):
                read_log(bad, TOKEN)

    def test_reject_echo(self):
        with self.assertRaises(ValueError):
            read_log(b'15:00:00 -init="' + fixture().replace(b"\n", b" ") + b'"', TOKEN)

    def test_reject_invalid_token(self):
        with self.assertRaises(ValueError):
            probe('a";')
