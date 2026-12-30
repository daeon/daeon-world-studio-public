"""Read-only release inventory for exact plugin/Git tree comparisons.

This checks bytes and declared versions; it does not contact or modify a
registry, repository, installed plugin, or live game. Obtain the remote
inventory from an authorized read and pin its actual revision separately.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[3]


def inventory(root: Path) -> dict:
    root = root.resolve(strict=True)
    manifests = [root / "plugin.json", root / ".codex-plugin/plugin.json"]
    a, b = (json.loads(p.read_text(encoding="utf8")) for p in manifests)
    if not a.get("version") or a["version"] != b.get("version") or a.get("name") != b.get("name"):
        raise ValueError("manifest identity/version mismatch")
    a_ui = a.get("extensions", {}).get("com.openai", {}).get("interface")
    if a_ui != b.get("interface"):
        raise ValueError("manifest interface metadata mismatch")
    result = {}
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            raise ValueError(f"symlink is outside release contract: {p.relative_to(root)}")
        if not p.is_file():
            continue
        rel = p.relative_to(root)
        if "__pycache__" in rel.parts or ".git" in rel.parts or p.suffix == ".pyc":
            raise ValueError(f"generated or repository metadata in release: {rel}")
        data = p.read_bytes()
        blob = b"blob " + str(len(data)).encode("ascii") + b"\0" + data
        result[rel.as_posix()] = hashlib.sha1(blob).hexdigest()  # Git blob ID, not a cryptographic attestation.
    return {"name": a["name"], "version": a["version"], "files": result}


def compare(local: dict, remote: dict) -> dict:
    if "files" not in remote or "version" not in remote or "name" not in remote:
        raise ValueError("remote package inventory requires name, version and files")
    a, b = local["files"], remote["files"]
    missing = sorted(set(a) - set(b))
    extra = sorted(set(b) - set(a))
    changed = sorted(k for k in a.keys() & b.keys() if a[k] != b[k])
    identity_match = local["name"] == remote["name"] and local["version"] == remote["version"]
    return {"identity_match": identity_match, "missing": missing, "extra": extra,
            "changed": changed, "exact": identity_match and not (missing or extra or changed)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=PACKAGE)
    p.add_argument("--compare", type=Path)
    args = p.parse_args()
    try:
        report = inventory(args.root)
        if args.compare:
            report = compare(report, json.loads(args.compare.read_text(encoding="utf8")))
        print(json.dumps(report, indent=2))
        if args.compare and not report["exact"]:
            raise SystemExit(1)
    except (OSError, ValueError, KeyError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
