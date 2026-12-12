"""Stage pinned skill instructions in a new private directory."""

import argparse
import hashlib
import shutil
from pathlib import Path

import yaml

if __package__:
    from .routes import validate
else:
    from routes import validate


def stage(root, local, destination):
    manifest = root / "agent-manifest.yaml"
    data = manifest.read_bytes()
    config = yaml.safe_load(data)
    validate(config)
    files = {}
    for name, pin in config["digests"].items():
        sources = [root / ".cursor/skills"] if name in config["skills"] else local
        for source in sources:
            path = source / name / "SKILL.md"
            if not path.is_file() or not path.resolve().is_relative_to(
                source.resolve()
            ):
                continue
            body = path.read_bytes()
            normalized = (
                body.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
            )
            if hashlib.sha256(normalized.encode()).hexdigest() == pin:
                files[name] = body
                break
        else:
            raise ValueError(f"No matching instruction for {name}")
    destination.mkdir()
    try:
        (destination / "agent-manifest.yaml").write_bytes(data)
        for name, body in files.items():
            (destination / name).mkdir()
            (destination / name / "SKILL.md").write_bytes(body)
    except OSError:
        shutil.rmtree(destination)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--local", type=Path, action="append", required=True)
    args = parser.parse_args()
    stage(Path(__file__).resolve().parents[2], args.local, args.destination)
