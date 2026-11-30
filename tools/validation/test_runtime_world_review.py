from runtime_world_review import ready_probe, prepare_autotest
"""Offline synthetic record tests, never engine evidence."""
import unittest
from runtime_world_review import probe, read_log
TOKEN = "0123456789abcdef0123456789abcdef"
ROWS = [("00:0",93,512,"a3\\texture",False),("03:0",652,512,"zone80_qa_surface\\data\\gdt\\zone80_ice_co",True)]
BINDINGS = [("c_grass","A3\\vegetation\\grass.p3d")]


def fixture():
    _,keys=probe(TOKEN,ROWS,BINDINGS)
    records=["BEGIN",*["CHECK|"+k+"|1" for k in keys],"SAMPLE|00:0|GdtGrass|A3\\texture.paa|50","SAMPLE|03:0|Zone80Ice|zone80_qa_surface\\data\\gdt\\zone80_ice_co.paa|50","END"]
    return "\n".join('16:00:00 "ZONE80_WORLDQA|'+TOKEN+"|"+v+'"' for v in records).encode()


class RuntimeWorldReviewTests(unittest.TestCase):
    def test_pass_is_not_production(self):
        r=read_log(fixture(),TOKEN,ROWS,BINDINGS)
        self.assertEqual(r["status"],"OWN_WORLD_PROBE_RECORDS_PASS")
        self.assertFalse(r["approved_for_generation"])

    def test_wrong_ice_and_texture_fail(self):
        raw=fixture().replace(b"|Zone80Ice|",b"|Default|").replace(b"A3\\texture.paa",b"bad.paa")
        r=read_log(raw,TOKEN,ROWS,BINDINGS)
        self.assertEqual(r["status"],"OWN_WORLD_PROBE_RECORDS_FAIL")

    def test_wrong_height_and_clutter_fail(self):
        raw=fixture().replace(b"|50",b"|0").replace(b"CLUTTER:c_grass|1",b"CLUTTER:c_grass|0")
        self.assertEqual(read_log(raw,TOKEN,ROWS,BINDINGS)["status"],"OWN_WORLD_PROBE_RECORDS_FAIL")

    def test_incomplete_duplicate_stale_rejected(self):
        raw=fixture()
        for bad in (raw.rsplit(b"\n",1)[0],raw+b"\n"+raw,raw.replace(TOKEN.encode(),b"f"*32)):
            with self.assertRaises(ValueError):read_log(bad,TOKEN,ROWS,BINDINGS)

    def test_nonfinite_rejected(self):
        with self.assertRaises(ValueError):read_log(fixture().replace(b"|50",b"|nan"),TOKEN,ROWS,BINDINGS)

    def test_only_own_config_scope(self):
        code,_=probe(TOKEN,ROWS,BINDINGS)
        self.assertNotIn("CfgSurfaceCharacters",code)
        self.assertNotIn("createVehicle",code)
        self.assertIn("surfaceTexture",code)
        self.assertIn("surfaceType",code)

    def test_invalid_token_rejected(self):
        with self.assertRaises(ValueError):probe("bad",ROWS,BINDINGS)

    def test_autotest_bundle_is_fresh_and_uses_actual_mission(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "fresh"
            result = prepare_autotest(root,TOKEN,ROWS,BINDINGS)
            self.assertEqual(result["status"],"PREPARED_NOT_RUN")
            mission = root / "WorldQA.zone80_qa_surface"
            self.assertEqual(result["mission_files"]["mission.sqm"],"c9651fab3dcb176bb6bb4b4a3722048e18b3e75d97dd2a31a90553ceb56d57fb")
            code = (mission / "init.sqf").read_text()
            self.assertIn("!isNull player",code)
            self.assertIn('endMission "END1"',code)
            self.assertLess(code.index("waitUntil"),code.index("surfaceTexture"))
            with self.assertRaises(FileExistsError):
                prepare_autotest(root,TOKEN,ROWS,BINDINGS)

    def test_readiness_wait_is_bounded_and_gates_samples(self):
        code, keys = ready_probe(TOKEN, ROWS, BINDINGS)
        self.assertIn("diag_tickTime + 40", code)
        self.assertIn("worldSize > 0", code)
        self.assertIn("READINESS_TIMEOUT", code)
        self.assertLess(code.index("waitUntil"), code.index("surfaceTexture"))
        self.assertEqual(keys, probe(TOKEN, ROWS, BINDINGS)[1])

    def test_readiness_timeout_not_pass(self):
        raw = ('16:00:00 "ZONE80_WORLDQA|'+TOKEN+'|READINESS_TIMEOUT|zone80_qa_surface|0"').encode()
        with self.assertRaisesRegex(ValueError, "active terrain readiness timeout"):
            read_log(raw,TOKEN,ROWS,BINDINGS)
