"""Own synthetic-world SQF preparation and RPT review; never launches Arma."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CFG = ROOT / "configs/grm"
STAGED = "54fcc8f6daafdd3136137ab5237b769e3d4e4c2f12316e8092248d0c2c43a370"
FIXTURE = "d3caf950e20fb3553c517d5a115b48e603cc2c8c3fc8903c055efda5be2ece16"
PROFILE = "227bc137747c6bd233e2e70b37d11f2c01e4a9ba93364bce7978fee3b5b0a179"
CLUTTER = "ff8720b91960ee7058c1a6a99a9f9eee7c816c9cf46d5b2babc9b2e84f69dd46"
PBO = "462cc8f4fe6e16ca772b38a1167a03516851fbf7e759da020648343beaad1fa2"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pinned(path, expected):
    raw = Path(path).read_bytes()
    if sha(raw) != expected:
        raise ValueError("input hash mismatch: " + Path(path).name)
    return raw


def texture(value):
    return value.replace("/", "\\").lstrip("\\").lower().removesuffix(".paa")


def contract(profile, clutter):
    staged = json.loads(pinned(CFG / "zone80-v04-owned-ice.staged-world-fixture.review.json", STAGED))
    fixture = json.loads(pinned(CFG / "zone80-v04-owned-ice.world-fixture.review.json", FIXTURE))
    if staged["pbo_sha256"] != PBO or staged["approved_for_generation"] or fixture["approved_for_generation"] or staged["profile_sha256"] != PROFILE:
        raise ValueError("wrong fixture identity or status")
    defs = json.loads(pinned(profile, PROFILE))["Materials"]["Definitions"]
    strips = fixture["material_strips"]
    if len(defs) != 11 or len(strips) != 11 or strips[3]["usages"] != ["IceSurface"]:
        raise ValueError("incorrect material count")
    rows = []
    for i, (d, s) in enumerate(zip(defs, strips)):
        if s["index"] != i or d["Usages"] != s["usages"]:
            raise ValueError("strip identity mismatch")
        x = round((s["x0"] + s["x1"]) / 2)
        expected = texture(d["Material"]["ColorTexture"].replace("{PboPrefix}", "zone80_qa_surface"))
        for j, y in enumerate((512, 1024, 1536)):
            rows.append((f"{i:02d}:{j}", x, y, expected, i == 3))
    raw = pinned(clutter, CLUTTER).decode("utf-8-sig")
    bindings = re.findall(r'class\s+(\w+)\s*:\s*DefaultClutter\s*\{\s*model\s*=\s*"([^"]+)"', raw)
    if len(bindings) != 35 or len({n.lower() for n, _ in bindings}) != 35:
        raise ValueError("invalid own clutter contract")
    for n, model in bindings:
        if not re.fullmatch(r"A3\\[A-Za-z0-9_\\]+\.p3d", model, re.I):
            raise ValueError("unexpected model path")
    return rows, bindings


def probe(token, rows, bindings):
    if not re.fullmatch(r"[a-f0-9]{32}", token):
        raise ValueError("invalid token")
    prefix = "ZONE80_WORLDQA|" + token + "|"
    keys = ["WORLD", "SIZE", "PARENT", "ICE_CONFIG", *["CLUTTER:"+n for n, _ in bindings]]
    lines = [
        f'diag_log "{prefix}BEGIN";',
        f'private _emit = {{params ["_k","_ok"]; diag_log format ["{prefix}CHECK|%1|%2",_k,if (_ok) then {{1}} else {{0}}];}};',
        'private _w = configFile >> "CfgWorlds" >> "zone80_qa_surface";',
        '["WORLD", (toLower worldName) isEqualTo "zone80_qa_surface"] call _emit;',
        '["SIZE", worldSize isEqualTo 2048] call _emit;',
        '["PARENT", (toLower (configName (inheritsFrom _w))) isEqualTo "caworld"] call _emit;',
        'private _ice = configFile >> "CfgSurfaces" >> "Zone80Ice";',
        '["ICE_CONFIG", (isClass _ice) && {(getText (_ice >> "files")) isEqualTo "zone80_ice_*"} && {(getText (_ice >> "character")) isEqualTo "empty"} && {(getNumber (_ice >> "surfaceFriction")) isEqualTo 3}] call _emit;',
        'private _clutter = _w >> "clutter";'
    ]
    for n, model in bindings:
        lines.append(f'["CLUTTER:{n}", (isClass (_clutter >> "{n}")) && {{(toLower (getText (_clutter >> "{n}" >> "model"))) isEqualTo "{model.lower()}"}}] call _emit;')
    # No stock surface/character config comparison; sample the own loaded world.
    lines.append('if ((toLower worldName) isEqualTo "zone80_qa_surface") then {')
    for key, x, y, _, _ in rows:
        lines.append(f'diag_log format ["{prefix}SAMPLE|{key}|%1|%2|%3",surfaceType [{x},{y},true],surfaceTexture [{x},{y},true],getTerrainHeightASL [{x},{y}]];')
    lines += ['};', f'diag_log "{prefix}END";']
    return "\n".join(lines)+"\n", keys


def ready_probe(token, rows, bindings):
    """Retry only after active landscape readiness; bounded scheduled wait."""
    code, keys = probe(token, rows, bindings)
    # A positive (but wrong) size still runs the original assertions, never
    # accepts a wrong world size. This is not a substitute for in-mission QA.
    return (
        '[] spawn {\n'
        'private _deadline = diag_tickTime + 40;\n'
        'waitUntil {uiSleep 0.25; ((toLower worldName) isEqualTo "zone80_qa_surface" && {worldSize > 0}) || {diag_tickTime >= _deadline}};\n'
        'if ((toLower worldName) isEqualTo "zone80_qa_surface" && {worldSize > 0}) then {\n'
        + code +
        '} else {\n'
        + f'diag_log format ["ZONE80_WORLDQA|{token}|READINESS_TIMEOUT|%1|%2",worldName,worldSize];\n'
        '};\n};\n'
    ), keys


# Exact mission source from the measured native autotest.
MISSION_SQM = 'version=53;\nbinarizationWanted=0;\naddons[]={"arm_zone80_qa_surface","A3_Characters_F"};\nrandomSeed=10928;\nclass EditorData { moveGridStep=1; angleGridStep=0.2617994; scaleGridStep=1; autoGroupingDist=10; toggles=1; class ItemIDProvider {nextID=2;};};\nclass ScenarioData {author="Zone80 QA";};\nclass Mission {\n class Intel {timeOfChanges=1800;startWeather=0;forecastWeather=0;year=2035;month=6;day=24;hour=12;minute=0;};\n class Entities {\n  items=1;\n  class Item0 {\n   dataType="Group";side="West";id=0;\n   class Entities {\n    items=1;\n    class Item0 {dataType="Object";class PositionInfo {position[]={93,50,512};angles[]={0,0,0};};side="West";flags=6;class Attributes {isPlayer=1;};id=1;type="B_Soldier_F";atlOffset=0;};\n   };\n   class Attributes {};\n  };\n };\n};\n'
MISSION_EXT = 'briefing=0;\ndebriefing=0;\nrespawn=0;\n'
MISSION_PREFIX = '[] spawn {\nprivate _deadline = diag_tickTime + 40;\nwaitUntil {uiSleep 0.25; (!isNull player && {worldSize > 0}) || {diag_tickTime >= _deadline}};\nif (!isNull player && {worldSize > 0}) then {\n'
MISSION_SUFFIX = 'uiSleep 1;\nendMission "END1";\n} else {\ndiag_log format ["ZONE80_WORLDQA|__RUN_TOKEN__|READINESS_TIMEOUT|%1|%2",worldName,worldSize];\nendMission "LOSER";\n};\n};\n'


def mission_init(token, rows, bindings):
    code, _ = probe(token, rows, bindings)
    return MISSION_PREFIX + code + MISSION_SUFFIX.replace("__RUN_TOKEN__",token)


def prepare_autotest(root, token, rows, bindings):
    """Prepare a fresh own mission directory; no game launch or shared writes."""
    root = Path(root).resolve()
    mission = root / "WorldQA.zone80_qa_surface"
    if any(c in str(mission) for c in ('"', '\n', '\r')):
        raise ValueError("invalid mission path")
    source = {"mission.sqm":MISSION_SQM.encode(), "description.ext":MISSION_EXT.encode(),
              "init.sqf":mission_init(token,rows,bindings).encode()}
    root.mkdir(exist_ok=False)
    mission.mkdir()
    for name,data in source.items():
        with (mission/name).open("xb") as f:f.write(data)
    cfg = root / "autotest.cfg"
    with cfg.open("x", encoding="utf-8", newline="\n") as f:
        f.write('class TestMissions {class WorldQA {campaign=""; mission="'+str(mission)+'";};};\n')
    return {"status":"PREPARED_NOT_RUN","mission_files":{name:sha(data) for name,data in source.items()},
            "autotest_sha256":sha(cfg.read_bytes()),"checks":len(probe(token,rows,bindings)[1]),"samples":len(rows)}


def read_log(raw, token, rows, bindings):
    _, keys = probe(token, rows, bindings)
    pattern = r'\s*(?:\d{1,2}:\d{2}:\d{2}(?:\.\d+)?\s+)?' + re.escape('"ZONE80_WORLDQA|'+token+'|') + r'([^"\r\n]+)"\s*'
    records = [m[1] for l in raw.decode("utf-8-sig", errors="replace").splitlines() if (m := re.fullmatch(pattern, l))]
    if len(records) == 1 and records[0].startswith("READINESS_TIMEOUT|"):
        raise ValueError("active terrain readiness timeout: " + records[0])
    if len(records) != len(keys)+len(rows)+2 or records[0] != "BEGIN" or records[-1] != "END":
        raise ValueError("incomplete or duplicate records")
    checks = {}
    for key, rec in zip(keys, records[1:1+len(keys)]):
        a = rec.split("|")
        if len(a) != 3 or a[:2] != ["CHECK",key] or a[2] not in ("0","1"):
            raise ValueError("wrong check order/shape")
        checks[key] = a[2] == "1"
    samples = []
    for row, rec in zip(rows, records[1+len(keys):-1]):
        key,x,y,expected,ice = row
        a = rec.split("|")
        if len(a)!=5 or a[:2]!=["SAMPLE",key]:
            raise ValueError("wrong sample order/shape")
        st,tx = a[2:4]
        if not st or not tx:
            raise ValueError("empty surface or texture")
        z = float(a[4])
        if not math.isfinite(z):
            raise ValueError("nonfinite height")
        samples.append({"key":key,"x":x,"y":y,"surface":st,"texture":tx,"height":z,
                        "height_match":abs(z-50)<=0.1,"texture_match":texture(tx)==expected,
                        "ice_class_match":(st.lstrip("#").lower()=="zone80ice")==ice})
    passed = all(checks.values()) and all(s["height_match"] and s["texture_match"] and s["ice_class_match"] for s in samples)
    return {"status":"OWN_WORLD_PROBE_RECORDS_PASS" if passed else "OWN_WORLD_PROBE_RECORDS_FAIL",
            "approved_for_generation":False,"rpt_sha256":sha(raw),"token":token,"pbo_sha256":PBO,
            "checks":checks,"samples":samples,"launch_provenance":"NOT_VERIFIED_BY_PARSER",
            "visual_clutter":"NOT_RUN","slope_sliding":"NOT_RUN","entitlement":"NOT_VERIFIED"}


def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("action",choices=("prepare","prepare-ready","prepare-autotest","verify-log"))
    a.add_argument("--token",required=True)
    a.add_argument("--profile",type=Path,required=True)
    a.add_argument("--clutter",type=Path,required=True)
    a.add_argument("--file",type=Path,required=True)
    v=a.parse_args()
    rows,bindings=contract(v.profile,v.clutter)
    if v.action=="prepare-autotest":
        print(json.dumps(prepare_autotest(v.file,v.token,rows,bindings)))
    elif v.action in ("prepare","prepare-ready"):
        code,keys=(ready_probe if v.action=="prepare-ready" else probe)(v.token,rows,bindings)
        with v.file.open("x",encoding="utf-8",newline="\n") as f:f.write(code)
        print(json.dumps({"status":"PREPARED_NOT_RUN","checks":len(keys),"samples":len(rows),"sha256":sha(v.file.read_bytes())}))
    else:
        print(json.dumps(read_log(v.file.read_bytes(),v.token,rows,bindings)))


if __name__=="__main__":
    main()
