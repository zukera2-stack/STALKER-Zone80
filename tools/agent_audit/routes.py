"""Resolve role-specific methods without dispatching work."""

import argparse
import hashlib
import json
import re
from pathlib import Path

import yaml


def validate(config):
    roles = config["roles"]
    if set(roles) != {config["administrator"], *config["workers"]}:
        raise ValueError("Role coverage")
    allowed = set(config["skills"] + config["local_skills"])
    if type(config["release"]) is not int or config["release"] < 1:
        raise ValueError("Release")
    if any(not re.fullmatch("[a-z0-9-]+", name) for name in allowed):
        raise ValueError("Invalid skill path")
    pins = config["digests"]
    if set(pins) != allowed or any(
        len(value) != 64 or any(c not in "0123456789abcdef" for c in value)
        for value in pins.values()
    ):
        raise ValueError("Skill digest coverage")
    for role, card in roles.items():
        names = card["skills"]
        if (
            not isinstance(names, list)
            or len(names) != len(set(names))
            or set(names) - allowed
        ):
            raise ValueError(role)
        for key in ("focus", "scenario"):
            if not isinstance(card[key], str) or not card[key].strip():
                raise ValueError(role)


def route(config, role, task, native=False, previous=None):
    validate(config)
    card = config["roles"][role]
    if not task.strip():
        raise ValueError("Missing task")
    selected = ["zone80-luna-autonomous", "zone80-tool-workflow", *card["skills"]]
    if native:
        selected.append("arma3-parallel-launch")
    packet = {
        "role": role,
        "task": task,
        "release": config["release"],
        "focus": card["focus"],
        "methods": selected,
        "digests": {name: config["digests"][name] for name in selected},
        "review": config["administrator"],
    }
    digest = hashlib.sha256(json.dumps(packet, sort_keys=True).encode()).hexdigest()
    packet["digest"] = digest
    if previous is not None and previous != packet:
        raise ValueError(
            "Routing changed. Reconcile role, task and release before resuming."
        )
    return packet


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role")
    parser.add_argument("task")
    parser.add_argument("--native", action="store_true")
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    manifest = Path(__file__).resolve().parents[2] / "agent-manifest.yaml"
    data = yaml.safe_load(manifest.read_text(encoding="utf8"))
    saved = (
        json.loads(args.previous.read_text(encoding="utf8")) if args.previous else None
    )
    print(json.dumps(route(data, args.role, args.task, args.native, saved), indent=2))
