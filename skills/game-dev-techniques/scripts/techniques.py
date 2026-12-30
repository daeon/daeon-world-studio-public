#!/usr/bin/env python3
"""Search the bundled game technique routing index without dependencies or network."""

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "references" / "techniques.json"
ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ENTRY_KEYS = {"id", "name", "domain", "summary", "tags", "reference"}


def tokens(value):
    text = unicodedata.normalize("NFKC", value).casefold()
    text = re.sub(r"\ba\s*\*|\ba[- ]star\b", "astar", text)
    return re.findall(r"[^\W_]+", text, re.UNICODE)


def heading_slugs(path):
    """Support plain Markdown headings used by this package, including duplicates."""
    slugs = set()
    counts = {}
    in_fence = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        match = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
        if in_fence or not match:
            continue
        heading = re.sub(r"\[([^]]+)\]\([^)]*\)", r"\1", match.group(1))
        base = re.sub(r"[^\w\- ]", "", heading.casefold()).replace(" ", "-")
        count = counts.get(base, 0)
        counts[base] = count + 1
        slugs.add(base if not count else f"{base}-{count}")
    return slugs


def load_catalog():
    try:
        catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read the bundled catalog: {exc}") from exc
    if not isinstance(catalog, dict) or catalog.get("schema_version") != 1:
        raise ValueError("Expected catalog object with schema_version 1")
    entries = catalog.get("techniques")
    if not isinstance(entries, list) or not entries:
        raise ValueError("Catalog techniques must be a non-empty list")
    ids = set()
    for number, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict) or set(entry) != ENTRY_KEYS:
            raise ValueError(f"Entry {number}: expected keys {sorted(ENTRY_KEYS)}")
        for field in ENTRY_KEYS - {"tags"}:
            if not isinstance(entry[field], str) or not entry[field].strip():
                raise ValueError(f"Entry {number}: {field} must be a non-empty string")
        identity = entry["id"]
        if not ID_PATTERN.fullmatch(identity) or identity in ids:
            raise ValueError(f"Entry {number}: invalid or duplicate id {identity!r}")
        ids.add(identity)
        if not ID_PATTERN.fullmatch(entry["domain"]):
            raise ValueError(f"{identity}: invalid domain")
        tags = entry["tags"]
        if not isinstance(tags, list) or not tags or any(
            not isinstance(tag, str) or not ID_PATTERN.fullmatch(tag) for tag in tags
        ) or len(set(tags)) != len(tags):
            raise ValueError(f"{identity}: tags must be unique lowercase slug strings")
        reference, separator, anchor = entry["reference"].partition("#")
        target = (ROOT / reference).resolve()
        if not target.is_relative_to(ROOT / "references") or not target.is_file():
            raise ValueError(f"{identity}: missing or unsafe local reference {reference!r}")
        if target.suffix != ".md":
            raise ValueError(f"{identity}: reference must point to Markdown guidance")
        if separator and (not anchor or anchor not in heading_slugs(target)):
            raise ValueError(f"{identity}: missing heading {anchor!r} in {reference}")
    return catalog


def positive_int(value):
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be an integer") from exc
    if number < 1:
        raise argparse.ArgumentTypeError("must be positive")
    return number


def select(entries, query="", domain=None, tags=()):
    required = set(tokens(query))
    matches = []
    for entry in entries:
        if domain and entry["domain"] != domain:
            continue
        if any(tag not in entry["tags"] for tag in tags):
            continue
        searchable = set(tokens(" ".join([
            entry["id"], entry["name"], entry["domain"], entry["summary"], *entry["tags"]
        ])))
        if not required.issubset(searchable):
            continue
        matches.append(entry)
    return sorted(matches, key=lambda entry: (entry["domain"], entry["name"].casefold()))


def print_entries(entries):
    for entry in entries:
        print(f"{entry['id']} | {entry['name']} | {entry['domain']}")
        print(f"  {entry['summary']}")
        print(f"  Read: {entry['reference']}")
        print(f"  Tags: {', '.join(entry['tags'])}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    finder = subcommands.add_parser("find", help="Match all query words and all supplied tags")
    finder.add_argument("--query", default="")
    finder.add_argument("--domain")
    finder.add_argument("--tag", action="append", default=[])
    finder.add_argument("--limit", type=positive_int, default=20)
    finder.add_argument("--json", action="store_true")
    show = subcommands.add_parser("show", help="Get one exact technique ID")
    show.add_argument("id")
    show.add_argument("--json", action="store_true")
    subcommands.add_parser("domains", help="List domains and entry counts")
    subcommands.add_parser("validate", help="Check schema, IDs and local reference targets")
    args = parser.parse_args(argv)
    try:
        catalog = load_catalog()
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    entries = catalog["techniques"]
    domains = sorted({entry["domain"] for entry in entries})
    if args.command == "validate":
        print(f"Valid: {len(entries)} techniques, {len(domains)} domains, all local references resolve.")
        print("Structural validation only; algorithms, licenses and runtime behavior require separate evidence.")
        return 0
    if args.command == "domains":
        for domain in domains:
            print(f"{domain}: {sum(entry['domain'] == domain for entry in entries)}")
        return 0
    if args.command == "show":
        found = next((entry for entry in entries if entry["id"] == args.id), None)
        if found is None:
            print(f"Unknown technique ID: {args.id}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(found, ensure_ascii=False, indent=2))
        else:
            print_entries([found])
        return 0
    if args.domain and args.domain not in domains:
        parser.error(f"unknown domain {args.domain!r}; choose from {', '.join(domains)}")
    matches = select(entries, args.query, args.domain, args.tag)
    shown = matches[:args.limit]
    if args.json:
        print(json.dumps({"total": len(matches), "shown": len(shown), "techniques": shown}, ensure_ascii=False, indent=2))
    else:
        print(f"{len(matches)} match(es); showing {len(shown)}. Read each reference before choosing.")
        print_entries(shown)
        if not matches:
            print("Try a shorter query, another tag, or read the relevant domain reference directly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
