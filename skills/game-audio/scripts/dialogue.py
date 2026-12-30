"""Check dialogue routing, spoken intent and timing. Optional stock Kokoro G2P only."""
import argparse
import json
from pathlib import Path
import sys

# Explicit locale map avoids turning fa into French (Kokoro language code f).
CODES = {"en-us": "a", "en-gb": "b", "es": "e", "fr": "f", "fr-fr": "f",
         "hi": "h", "it": "i", "ja": "j", "pt-br": "p", "zh": "z", "zh-cn": "z"}


def check_lines(rows, phonemes=False, factory=None):
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a nonempty list of lines")
    result, ids, pipelines = [], set(), {}
    for row in rows:
        fields = ["id", "locale", "text", "delivery", "pronunciation", "caption", "route"]
        if not isinstance(row, dict) or not all(isinstance(row.get(k), str) and row[k].strip() for k in fields):
            raise ValueError("required fields are " + ", ".join(fields))
        line_id = row["id"]
        if line_id in ids:
            raise ValueError("duplicate ID " + line_id)
        ids.add(line_id)
        route = row["route"]
        if route not in {"existing", "kokoro"}:
            raise ValueError("choose existing or kokoro")
        locale = row["locale"].lower().replace("_", "-")
        code = CODES.get(locale)
        item = {"id": line_id, "route": route, "locale": locale, "stock_code": code,
                "issues": [], "listening": "pending", "phonemes": None}
        result.append(item)
        issues = item["issues"]
        timing = ["captionStartMs", "actionableMs", "captionEndMs", "deadlineMs"]
        if not all(type(row.get(k)) is int and row[k] >= 0 for k in timing):
            raise ValueError(line_id + " needs nonnegative integer " + ", ".join(timing))
        start, word, end, deadline = (row[k] for k in timing)
        if not start <= word < end:
            issues.append("actionable word outside caption window")
        if word >= deadline:
            issues.append("actionable word too late")
        if route == "existing":
            item["next"] = "keep the established performance path and review timing and delivery with a fluent listener"
            continue
        if not code:
            issues.append("unsupported or ambiguous stock locale, select an established language-specific path")
        if code and row.get("voice") and not str(row["voice"]).startswith(code):
            issues.append("voice prefix differs from locale")
        if code in {"a", "b"} and any("\u0600" <= c <= "\u06ff" for c in row["text"]):
            issues.append("inspect mixed script before English G2P")
        if phonemes and not issues:
            if factory is None:
                from kokoro import KPipeline
                factory = KPipeline
            if code not in pipelines:
                pipelines[code] = factory(lang_code=code, model=False)
            chunks = [{"text": part.graphemes, "phonemes": part.phonemes}
                      for part in pipelines[code](row["text"])]
            item["phonemes"] = chunks
            if not chunks or any(not part["phonemes"] or len(part["phonemes"]) >= 510 for part in chunks):
                issues.append("missing or possibly truncated pronunciation")
        item["next"] = "check pronunciation, stress and first actionable word in the target mix"
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("lines", type=Path)
    p.add_argument("--phonemes", action="store_true", help="use installed Kokoro in model=False mode")
    args = p.parse_args()
    try:
        rows = check_lines(json.loads(args.lines.read_text(encoding="utf-8")), args.phonemes)
    except Exception as exc:
        print(f"Dialogue check incomplete. {exc}", file=sys.stderr)
        return 2
    print(json.dumps(rows, ensure_ascii=False, indent=2))
    return int(any(r["issues"] for r in rows))


if __name__ == "__main__":
    sys.exit(main())
