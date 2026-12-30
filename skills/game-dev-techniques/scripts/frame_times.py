#!/usr/bin/env python3
"""Summarize explicitly selected CSV timing columns (Python 3.9+, stdlib only)."""

import argparse
import csv
import json
import math
import re
import statistics
import sys
from contextlib import nullcontext
from decimal import Decimal, InvalidOperation


NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z")
QUANTILES = (
    "Nearest rank: sort n samples ascending; p95/p99 select the 1-based "
    "rank ceil(0.95*n)/ceil(0.99*n), without interpolation. "
    "Median averages the two middle samples when n is even."
)
CAVEATS = [
    "Summaries describe the retained capture only; they do not establish "
    "a causal bottleneck or performance on other workloads/devices.",
    "Use frame_ms for elapsed frame intervals. Throughput is 1000/mean_ms, "
    "not an average of per-frame FPS. Total observed ms sums those intervals; "
    "it does not independently verify capture wall-clock duration.",
    "CPU/GPU/custom timings are reported separately. CPU and GPU work may "
    "overlap; never add their timings to infer frame time.",
    "Preserve capture order for consecutive-run metrics. Skipped rows are "
    "validated, then excluded from every statistic.",
    "Sample count alone does not establish adequate duration or "
    "representativeness; examine workload coverage and repeated captures.",
]


class InputError(ValueError):
    """An input or numeric-range error suitable for a CLI diagnostic."""


def positive_fps(raw):
    try:
        value = float(raw)
    except ValueError:
        raise argparse.ArgumentTypeError("must be a finite number > 0") from None
    if not math.isfinite(value) or value <= 0:
        raise argparse.ArgumentTypeError("must be a finite number > 0")
    if not math.isfinite(1000.0 / value):
        raise argparse.ArgumentTypeError("is too small for a finite millisecond budget")
    return value


def nonnegative_int(raw):
    try:
        value = int(raw)
    except ValueError:
        raise argparse.ArgumentTypeError("must be an integer >= 0") from None
    if value < 0:
        raise argparse.ArgumentTypeError("must be an integer >= 0")
    return value


def column_names(raw):
    names = [part.strip() for part in raw.split(",")]
    seen = set()
    for index, name in enumerate(names, 1):
        if not name:
            raise argparse.ArgumentTypeError("column {} has an empty name".format(index))
        if name in seen:
            raise argparse.ArgumentTypeError("duplicate selected column {!r}".format(name))
        seen.add(name)
    return names


def csv_records(stream):
    """Keep record start lines and enough context to locate CSV syntax errors."""
    # Avoid rejecting valid, unselected metadata at csv's small default limit.
    try:
        csv.field_size_limit(sys.maxsize)
    except OverflowError:  # Platforms whose C long is narrower than sys.maxsize.
        csv.field_size_limit(2**31 - 1)
    captured = []

    def lines():
        for line in stream:
            captured.append(line)
            yield line

    reader = csv.reader(lines(), strict=True)
    while True:
        start = reader.line_num + 1
        captured.clear()
        try:
            row = next(reader)
        except StopIteration:
            return
        except csv.Error as exc:
            # Count fields up to a broken closing quote or an unfinished field.
            column, state, size = 1, "start", 0
            for char in "".join(captured):
                if state == "quoted":
                    if char == '"':
                        state = "closed"
                    else:
                        size += 1
                elif state == "closed" and char == '"':
                    state = "quoted"
                    size += 1
                elif char == ",":
                    column, state, size = column + 1, "start", 0
                elif char in "\r\n":
                    continue
                elif state == "closed":
                    break
                elif state == "start" and char == '"':
                    state = "quoted"
                else:
                    state = "unquoted"
                    size += 1
                if size > csv.field_size_limit():
                    break
            raise InputError(
                "line {}, column {}: malformed CSV ({})".format(start, column, exc)
            ) from None
        yield start, reader.line_num, row


def timing_value(raw, line, index, name):
    where = "line {}, column {} ({!r})".format(line, index + 1, name)
    raw = raw.strip()
    if not raw:
        raise InputError(where + ": blank timing; expected milliseconds")
    try:
        exact = Decimal(raw)
    except InvalidOperation:
        raise InputError(where + ": non-numeric timing {!r}".format(raw[:80])) from None
    if not exact.is_finite():
        raise InputError(where + ": timing must be finite")
    if not NUMBER.fullmatch(raw):
        raise InputError(where + ": malformed numeric timing {!r}".format(raw[:80]))
    if exact < 0 or (name == "frame_ms" and exact == 0):
        limit = "strictly positive" if name == "frame_ms" else "nonnegative"
        raise InputError(where + ": timing must be " + limit + " milliseconds")
    value = float(exact)
    if not math.isfinite(value) or (exact != 0 and value == 0):
        raise InputError(where + ": timing is outside the supported floating-point range")
    return value


def read_timings(stream, selected, skip_first):
    records = csv_records(stream)
    try:
        line, last_line, header = next(records)
    except StopIteration:
        raise InputError("line 1, column 1: missing CSV header") from None
    if not header:
        raise InputError("line 1, column 1: missing CSV header")
    header[0] = header[0].lstrip("\ufeff")
    header = [name.strip() for name in header]
    indices = {}
    for index, name in enumerate(header):
        where = "line {}, column {}".format(line, index + 1)
        if not name:
            raise InputError(where + ": empty header name")
        if name in indices:
            raise InputError(where + ": duplicate header {!r}".format(name))
        indices[name] = index
    for name in selected:
        if name not in indices:
            raise InputError("line {}, column {!r}: missing selected header".format(line, name))
    values = {name: [] for name in selected}
    rows = 0
    for line, last_line, row in records:
        rows += 1
        if len(row) != len(header):
            column = min(len(row), len(header)) + 1
            raise InputError(
                "line {}, column {}: expected {} fields, got {}".format(
                    line, column, len(header), len(row)
                )
            )
        for name in selected:
            index = indices[name]
            value = timing_value(row[index], line, index, name)
            if rows > skip_first:
                values[name].append(value)
    if not rows:
        raise InputError("line {}, column 1: no data rows".format(last_line + 1))
    if rows <= skip_first:
        raise InputError("no samples remain: --skip-first {} excludes all {} data rows".format(skip_first, rows))
    return values, rows


def summarize(values, name, budget):
    ordered = sorted(values)
    count = len(ordered)
    lower, upper = ordered[(count - 1) // 2], ordered[count // 2]
    mean = statistics.mean(values)
    result = {
        "count": count,
        "mean_ms": mean,
        "median_ms": statistics.mean((lower, upper)),
        "p95_ms": ordered[(95 * count + 99) // 100 - 1],
        "p99_ms": ordered[(99 * count + 99) // 100 - 1],
        "max_ms": ordered[-1],
    }
    if name == "frame_ms":
        try:
            total = math.fsum(values)
        except OverflowError:
            raise InputError("column 'frame_ms': total exceeds the supported floating-point range") from None
        throughput = 1000.0 / mean
        if not math.isfinite(total) or not math.isfinite(throughput):
            raise InputError("column 'frame_ms': total or throughput exceeds the supported floating-point range")
        run = longest = over = 0
        for value in values:
            run = run + 1 if value > budget else 0
            over += int(value > budget)
            longest = max(longest, run)
        result.update(
            total_observed_ms=total,
            throughput_fps=throughput,
            over_budget_count=over,
            over_budget_fraction=over / count,
            over_budget_percent=100.0 * over / count,
            longest_over_budget_run=longest,
        )
    return result


def print_text(report):
    print("Timing summary: {} retained samples; {} rows read; {} skipped.".format(
        next(iter(report["columns"].values()))["count"], report["rows_read"], report["skipped_rows"]
    ))
    print("Target: {:g} fps; interval budget: {:.9g} ms (over budget means strictly >).".format(
        report["target_fps"], report["interval_budget_ms"]
    ))
    print("All timing statistics below are milliseconds (ms).")
    for name, stats in report["columns"].items():
        print("\n{!r}: n={count}; mean={mean_ms:.9g}; median={median_ms:.9g}; "
              "p95={p95_ms:.9g}; p99={p99_ms:.9g}; max={max_ms:.9g}".format(name, **stats))
        if name == "frame_ms":
            print("  Total observed: {total_observed_ms:.9g} ms; throughput: {throughput_fps:.9g} fps".format(**stats))
            print("  Over budget: {over_budget_count}/{count} ({over_budget_percent:.6g}%); "
                  "longest consecutive run: {longest_over_budget_run} frames".format(**stats))
    print("\nQuantiles: " + report["quantile_method"])
    for warning in report["warnings"]:
        print("Warning: " + warning)
    for caveat in report["caveats"]:
        print("Caveat: " + caveat)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", help="UTF-8 CSV path, or - for stdin; one ordered sample per row")
    parser.add_argument("--target-fps", required=True, type=positive_fps, help="finite target FPS > 0")
    parser.add_argument("--columns", type=column_names, default=["frame_ms"],
                        help="comma-separated timing columns in ms (default: frame_ms); names are trimmed")
    parser.add_argument("--skip-first", type=nonnegative_int, default=0,
                        help="exclude this many initial data rows after validation (default: 0)")
    parser.add_argument("--json", action="store_true", help="emit a JSON report, including warnings and caveats")
    args = parser.parse_args(argv)
    try:
        if args.csv == "-" and hasattr(sys.stdin, "reconfigure"):
            sys.stdin.reconfigure(newline="")
        source = nullcontext(sys.stdin) if args.csv == "-" else open(args.csv, encoding="utf-8-sig", newline="")
        with source as stream:
            values, rows = read_timings(stream, args.columns, args.skip_first)
        budget = 1000.0 / args.target_fps
        summaries = {name: summarize(data, name, budget) for name, data in values.items()}
        count = rows - args.skip_first
        report = {
            "source": args.csv,
            "units": {"timings": "ms", "throughput": "frames/s", "over_budget_percent": "%"},
            "target_fps": args.target_fps,
            "interval_budget_ms": budget,
            "over_budget_definition": "frame_ms strictly greater than 1000 / target_fps",
            "quantile_method": QUANTILES,
            "rows_read": rows,
            "skipped_rows": args.skip_first,
            "columns": summaries,
            "warnings": (["Only {} retained samples (<100): tail percentiles are coarse and may be unstable.".format(count)]
                         if count < 100 else []),
            "caveats": CAVEATS,
        }
        if args.json:
            print(json.dumps(report, indent=2, allow_nan=False))
        else:
            print_text(report)
    except (InputError, OSError, UnicodeError, OverflowError) as exc:
        print("error: {}".format(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
