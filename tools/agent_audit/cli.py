"""Read-only Zone80 policy and inventory audit."""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

import yaml

if __package__:
    from .routes import validate
else:
    from routes import validate


def inventory(directory):
    return {
        p.parent.name: hashlib.sha256(
            p.read_text(encoding="utf-8-sig").encode()
        ).hexdigest()
        for p in sorted(directory.glob("*/SKILL.md"))
        if not p.is_symlink() and not p.parent.is_symlink()
    }


def audit(root, snapshot):
    root = root.resolve()
    findings = []

    def check(ok, category, detail, level="CRITICAL"):
        if not ok:
            findings.append({"level": level, "check": category, "detail": detail})

    def read(name):
        p = root / name
        if not p.resolve().is_relative_to(root) or not p.is_file():
            check(False, "links", name)
            return ""
        return p.read_text(encoding="utf-8-sig")

    def mapping(text, label):
        try:
            obj = yaml.safe_load(text)
            if isinstance(obj, dict):
                return obj
        except yaml.YAMLError:
            pass
        check(False, "schema", label)
        return {}

    config = mapping(read("agent-manifest.yaml"), "manifest")
    for key in ("workers", "skills", "local_skills"):
        names = config.get(key)
        if (
            not isinstance(names, list)
            or not names
            or not all(
                isinstance(n, str) and re.fullmatch("[a-z0-9-]+", n) for n in names
            )
        ):
            raise ValueError(key)
        check(len(names) == len(set(names)), "schema", key)
    validate(config)
    admin = config["administrator"]
    ids = [admin, *config["workers"]]
    check(
        len(ids) == len(set(ids))
        and admin == "zone80-admin-supervisor"
        and "zone80-admin" not in ids,
        "agents",
        "Invalid role assignment",
    )
    for key, field in (("live", "agent_id"), ("roster", "id")):
        if key not in snapshot:
            check(False, "agents", key + " not supplied", "INFO")
            continue
        data = snapshot[key]
        if key == "roster":
            check(
                data["administrator"]["id"] == admin and not data.get("supervisors"),
                "agents",
                "Administrator mismatch",
            )
            data = [data["administrator"], *data["workers"]]
        counts = Counter(row[field] for row in data)
        for name in sorted(set(ids) | set(counts)):
            check(
                counts[name] == int(name in ids),
                "agents",
                f"{key}: {name} count={counts[name]}",
            )
        for row in data:
            if re.search(r"\bzone80-admin\b(?!-)", row.get("summary", "")):
                check(
                    False, "agents", row[field] + " references retired admin", "WARNING"
                )

    docs = {
        name: read(name)
        for name in (
            "AGENTS.md",
            "AGENT_START.md",
            "docs/HANDOFF.md",
            "docs/PROJECT_DECISIONS.md",
            "docs/GO_NOGO.md",
        )
    }
    for name, refs in {
        "AGENTS.md": ["AGENT_START.md", "PROJECT_DECISIONS.md"],
        "AGENT_START.md": [
            "AGENTS.md",
            "PROJECT_STATE.yaml",
            "GO_NOGO.md",
            "zone80-luna-autonomous/SKILL.md",
        ],
        "docs/HANDOFF.md": [
            "AGENT_START.md",
            "current_package",
            "active_assignment_url",
            "GO_NOGO.md",
        ],
    }.items():
        for ref in refs:
            check(
                ref in docs[name],
                "handoff" if "HANDOFF" in name else "inheritance",
                name + " missing " + ref,
            )
    state = mapping(read("docs/PROJECT_STATE.yaml"), "state").get("current_package", {})
    for field in ("id", "date", "next", "channel", "last_good", "gates", "issue"):
        check(state.get(field), "state", "Missing " + field)
    url = state.get("active_assignment_url", "")
    check(
        state.get("issue")
        == "https://github.com/zukera2-stack/STALKER-Zone80/issues/42"
        and re.fullmatch(re.escape(state["issue"]) + r"#issuecomment-\d+", url),
        "state",
        "Invalid assignment URL",
    )
    channel = state.get("channel", "")
    cursor = bool(
        re.search("Cursor(?: local terminal)?[ -]only", channel, re.IGNORECASE)
    )
    remote = bool(
        re.search(
            r"(?:via |^)(?:authorized )?(?:Zukera )?Desktop Commander",
            channel,
            re.IGNORECASE,
        )
    )
    check(not (cursor and remote), "permissions", "Conflicting channel values")
    if state.get("id", "").startswith("D12"):
        check(cursor or remote, "permissions", "Unknown D12 channel", "WARNING")
        for name, body in docs.items():
            for line in body.splitlines():
                if "D12" in line:
                    conflict = (remote and "Cursor-only" in line) or (
                        cursor and "D12 — Zukera Desktop Commander" in line
                    )
                    check(
                        not conflict,
                        "permissions",
                        name + " disagrees with D12 channel",
                    )

    folder = root / ".cursor/skills"
    baseline = inventory(folder)
    for skill in sorted(set(config["skills"]) | set(baseline)):
        name = f".cursor/skills/{skill}/SKILL.md"
        body = docs[name] = read(name)
        parts = re.split(r"^---[ \t]*$", body, 2, flags=re.MULTILINE)
        meta = (
            mapping(parts[1], name) if len(parts) == 3 and not parts[0].strip() else {}
        )
        check(
            meta.get("name") == skill
            and isinstance(meta.get("description"), str)
            and meta["description"].strip()
            and parts[2].strip(),
            "skills",
            name,
        )
        check(skill in config["skills"], "skills", "Unlisted " + skill, "WARNING")
    for name, body in docs.items():
        for target in re.findall(r"\]\(([^\s)#]+)", body):
            if re.match(r"[a-zA-Z]+:|/", target):
                continue
            path = (root / name).parent / unquote(target)
            check(
                path.resolve().is_relative_to(root) and path.exists(),
                "links",
                name + " -> " + target,
                "WARNING",
            )

    sources = snapshot.get("hashes", {})
    if not sources:
        check(False, "versions", "No local inventories supplied", "INFO")
    for source, hashes in sources.items():
        for skill, digest in baseline.items():
            if source == "global" and skill not in hashes:
                continue
            reason = "missing" if skill not in hashes else "different text"
            check(
                hashes.get(skill) == digest,
                "versions",
                f"{source}: {skill} {reason}",
                "WARNING",
            )
    for skill in config["skills"]:
        check(
            baseline.get(skill) == config["digests"][skill],
            "versions",
            skill + " release digest mismatch",
        )
    for skill in config["local_skills"]:
        check(
            skill in baseline,
            "skills",
            skill + " outside repository catalog",
            "WARNING",
        )
        if sources:
            check(
                any(h.get(skill) == config["digests"][skill] for h in sources.values()),
                "versions",
                skill + " pinned version absent from supplied inventories",
                "WARNING",
            )
            check(
                len({h[skill] for h in sources.values() if skill in h}) <= 1,
                "versions",
                skill + " differs across sources",
                "WARNING",
            )
    return {
        "agents": ids,
        "package": state.get("id"),
        "skills": baseline,
        "sources": list(sources),
        "findings": findings,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[2]
    )
    for key in ("snapshot", "roster", "live", "global-skills"):
        parser.add_argument("--" + key, type=Path)
    parser.add_argument("--checkout", type=Path, action="append", default=[])
    args = parser.parse_args()

    def load(path):
        return json.loads(path.read_text(encoding="utf-8-sig"))

    try:
        snapshot = load(args.snapshot) if args.snapshot else {}
        for key in ("roster", "live"):
            path = getattr(args, key)
            if path:
                snapshot[key] = load(path)
        sources = snapshot.setdefault("hashes", {})
        if args.global_skills:
            if not args.global_skills.is_dir():
                raise ValueError("global skills")
            sources["global"] = inventory(args.global_skills)
        for index, path in enumerate(args.checkout):
            sources[f"checkout-{index}"] = inventory(path / ".cursor/skills")
        result = audit(args.root, snapshot)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        result = {
            "findings": [
                {"level": "CRITICAL", "check": "input", "detail": type(error).__name__}
            ]
        }
    print(json.dumps(result, indent=2))
    return int(any(item["level"] == "CRITICAL" for item in result["findings"]))


if __name__ == "__main__":
    raise SystemExit(main())
