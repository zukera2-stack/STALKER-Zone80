"""Offline documentation routing checks; no network, no task execution."""
import argparse
import re
from datetime import date
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
LINK = re.compile(r'(?<!!)\[[^\]\n]+\]\(([^\n)]+)\)')
ASSIGNMENT = re.compile(
    r'https://github\.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-[1-9]\d*'
)
REQUIRED_SKILLS = {
    "arma3-tools-zone80", "windows-shell", "zone80-desktop-commander",
    "zone80-grm", "zone80-luna-autonomous", "zone80-map003-gm-tb",
    "zone80-sector-pipeline", "zone80-tb-mouseless", "zone80-worker",
}


def current_fields(text):
    """Read the narrowly defined top-level block and scalar fields without YAML deps."""
    matches = list(re.finditer(r"(?m)^current_package:[ \t]*\n", text))
    if len(matches) != 1:
        raise ValueError("expected exactly one current_package")
    tail = text[matches[0].end():]
    end = re.search(r"(?m)^[A-Za-z][A-Za-z0-9_]*:", tail)
    block = tail[:end.start()] if end else tail
    fields = {}
    for key, value in re.findall(r"(?m)^  ([A-Za-z_][A-Za-z0-9_]*):[ \t]*(.*)$", block):
        if key in fields:
            raise ValueError("duplicate current_package." + key)
        fields[key] = value.strip().strip('"')
    return fields


def routing_errors(text):
    try:
        fields = current_fields(text)
    except ValueError as exc:
        return [str(exc)]
    errors = []
    for key in ("id", "date", "next", "channel", "active_assignment_url"):
        if not fields.get(key):
            errors.append("missing current_package." + key)
    for key in ("last_good", "gates"):
        if key not in fields:
            errors.append("missing current_package." + key)
    if not ASSIGNMENT.fullmatch(fields.get("active_assignment_url", "")):
        errors.append("active_assignment_url must pin an Issue #42 comment")
    try:
        date.fromisoformat(fields.get("date", ""))
    except ValueError:
        errors.append("invalid assignment date")
    if fields.get("id") == "D12-DW STATIC-02":
        prefix = "https://github.com/zukera2-stack/STALKER-Zone80/issues/42#issuecomment-"
        original = prefix + "7462556035"
        revision = prefix + "7579174357"
        assignment = fields.get("active_assignment_url")
        channel = fields.get("channel")
        if assignment == revision:
            expected = (
                "ChatGPT via authorized Zukera Desktop Commander; "
                "Cursor not required; terrain role only"
            )
            if fields.get("original_d12_assignment_url") != original:
                errors.append("D12 channel revision must retain the original assignment")
            if channel != expected:
                errors.append("D12 revised channel is restricted to terrain")
        elif assignment == original:
            if channel != "Cursor local terminal only; no Desktop Commander Remote for D12":
                errors.append("Original D12 assignment requires Cursor-only channel")
        else:
            errors.append("Unrecognized D12 assignment. Review the owner decision.")
    return errors


def skill_errors(path, text):
    errors = []
    match = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return ["missing skill frontmatter"]
    header = match.group(1)
    if not re.search(r"(?m)^name:\s*" + re.escape(path.parent.name) + r"\s*$", header):
        errors.append("skill name must equal directory name")
    if not re.search(r"(?m)^description:\s*\S", header):
        errors.append("missing skill description")
    if "AGENT_START" not in text or "active_assignment_url" not in text:
        errors.append("missing canonical assignment inheritance")
    return errors


def link_errors(root, path, text):
    errors = []
    for match in LINK.finditer(text):
        dest = match.group(1).strip().split(" ")[0].strip("<>")
        if not dest or dest.startswith(("#", "mailto:", "data:", "http:", "https:")) or re.match(r"^\w+://", dest):
            continue
        dest = unquote(dest.split("#")[0].split("?")[0])
        if not dest:
            continue
        target = root / dest.lstrip("/") if dest.startswith("/") else path.parent / dest
        if not target.exists():
            errors.append(f"line {text.count(chr(10), 0, match.start()) + 1}: missing link {dest}")
    return errors


def check(root):
    errors = []
    def add(path, problems):
        errors.extend(f"{path.relative_to(root)}: {msg}" for msg in problems)

    state = root / "docs/PROJECT_STATE.yaml"
    try:
        add(state, routing_errors(state.read_text(encoding="utf-8-sig")))
    except (OSError, UnicodeError) as exc:
        add(state, [str(exc)])
    start = root / "AGENT_START.md"
    try:
        text = start.read_text(encoding="utf-8-sig")
        for required in ("current_package", "active_assignment_url", "PROJECT_DECISIONS", "GO_NOGO", "AGENTS", "PROJECT_STATE.yaml"):
            if required not in text:
                add(start, ["missing " + required])
        if re.search(r"(?i)верх(?:ней)?\s+(?:актуальной\s+секции\s+)?Issue|upper Issue", text):
            add(start, ["ambiguous Issue routing"])
    except (OSError, UnicodeError) as exc:
        add(start, [str(exc)])
    skills = sorted(root.glob(".cursor/skills/*/SKILL.md"))
    found = {p.parent.name for p in skills}
    for missing in sorted(REQUIRED_SKILLS - found):
        errors.append("missing skill: " + missing)
    for path in skills:
        try:
            add(path, skill_errors(path, path.read_text(encoding="utf-8-sig")))
        except (OSError, UnicodeError) as exc:
            add(path, [str(exc)])
    count = 0
    for path in root.rglob("*"):
        if not path.is_file() or ".git" in path.parts or path.suffix.lower() not in (".md", ".mdc"):
            continue
        count += 1
        try:
            text = path.read_text(encoding="utf-8-sig")
            if "\ufffd" in text:
                add(path, ["replacement character in text"])
            add(path, link_errors(root, path, text))
        except (OSError, UnicodeError) as exc:
            add(path, [str(exc)])
    return errors, count, len(skills)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    errors, count, skills = check(args.root.resolve())
    for error in errors:
        print(error)
    print(f"docs-lint: {count} Markdown/MDC files, {skills} skills, {len(errors)} errors")
    print("Remote Issue freshness, external links, anchors and agent behavior are not verified offline.")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
