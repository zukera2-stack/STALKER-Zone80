"""Offline base-game config probe preparation and log validation; no launch."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "configs/grm/zone80-v04-owned-ice.patch-closure.review.json"
PIN = "35465df3aec522bd5184c35a42b31c8e0796cc86816c9ab5b1873d8b72471a4a"
PROFILE = "227bc137747c6bd233e2e70b37d11f2c01e4a9ba93364bce7978fee3b5b0a179"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def probe(token):
    if not re.fullmatch(r"[a-f0-9]{32}", token):
        raise ValueError("invalid run token")
    raw = MANIFEST.read_bytes()
    if sha(raw) != PIN:
        raise ValueError("manifest hash mismatch")
    m = json.loads(raw)
    if m["profile_sha256"] != PROFILE or m["approved_for_generation"] is not False:
        raise ValueError("wrong profile/status")
    names = m["candidate_requiredAddons"]
    rows = m["static_reconciliation"]
    if len(names) != 42 or len(set(n.lower() for n in names)) != 42 or {r["class"] for r in rows} != {"A3_3DEN", "A3_Editor_F", "A3_Ui_F"}:
        raise ValueError("wrong scope")
    for n in names + [x for r in rows for x in [r["class"], *r["requiredAddons"]]]:
        if not re.fullmatch(r"A3_[A-Za-z0-9_]+", n):
            raise ValueError("unsafe name")
    keys = ["PATCH:" + n for n in names] + ["EDGES:" + r["class"] for r in rows] + ["WORLD:CAWorld"]
    prefix = "ZONE80_CFGQA|" + token + "|"
    lines = [
        'private _root = configFile >> "CfgPatches";',
        'private _emit = { params ["_key","_ok"]; diag_log format ["' + prefix + '%1|%2", _key, if (_ok) then {"1"} else {"0"}]; };',
        'diag_log "' + prefix + 'BEGIN";',
    ]
    for n in names:
        lines.append('["PATCH:' + n + '", isClass (_root >> "' + n + '")] call _emit;')
    for r in rows:
        n = r["class"]
        expected = json.dumps(sorted(x.lower() for x in r["requiredAddons"]), separators=(",",":"))
        lines += [
            'private _p = _root >> "' + n + '";',
            'private _a = getArray (_p >> "requiredAddons");',
            '_a = _a apply {toLower _x}; _a sort true;',
            '["EDGES:' + n + '", (isClass _p) && {isArray (_p >> "requiredAddons")} && {_a isEqualTo ' + expected + '}] call _emit;',
        ]
    lines += ['["WORLD:CAWorld", isClass (configFile >> "CfgWorlds" >> "CAWorld")] call _emit;',
              'diag_log "' + prefix + 'END";']
    return "\n".join(lines) + "\n", keys


def read_log(raw, token):
    _, keys = probe(token)
    prefix = "ZONE80_CFGQA|" + token + "|"
    records = []
    for line in raw.decode("utf-8-sig", errors="replace").splitlines():
        # Match only diagnostic payload, not echoed startup command.
        match = re.fullmatch(r'\s*(?:\d{1,2}:\d{2}:\d{2}(?:\.\d+)?\s+)?' + re.escape('"' + prefix) + r'([^"\r\n]+)"\s*', line)
        if match:
            records.append(match[1])
    if records != ["BEGIN", *[k + "|1" for k in keys], "END"]:
        raise ValueError("incomplete, failed, duplicate, stale or out-of-order probe")
    return {"status": "RPT_EXPECTED_RECORDS_MATCH_ONLY", "approved_for_generation": False,
            "profile_sha256": PROFILE, "manifest_sha256": PIN, "token": token,
            "rpt_sha256": sha(raw), "checks": len(keys),
            "launch_provenance": "NOT_VERIFIED_BY_THIS_PARSER",
            "entitlement": "NOT_VERIFIED", "world_surface_inheritance": "NOT_RUN"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--token", required=True)
    p.add_argument("--output", type=Path, required=True)
    v = sub.add_parser("verify-log")
    v.add_argument("--token", required=True)
    v.add_argument("--rpt", type=Path, required=True)
    a = parser.parse_args()
    if a.action == "prepare":
        code, keys = probe(a.token)
        with a.output.open("x", encoding="utf-8", newline="\n") as f:
            f.write(code)
        print(json.dumps({"status":"PREPARED_NOT_RUN","approved_for_generation":False,
                          "checks":len(keys),"sqf_sha256":sha(a.output.read_bytes())}))
    else:
        print(json.dumps(read_log(a.rpt.read_bytes(), a.token)))


if __name__ == "__main__":
    main()
