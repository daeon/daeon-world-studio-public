"""Compare Simulation Lab v2 fixture records using only the Python standard library."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import sys


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _text(x):
    return isinstance(x, str) and x.strip()


def _hex(x, length):
    return isinstance(x, str) and len(x) == length and re.fullmatch('[0-9a-f]+', x)


def _number(x):
    return type(x) in (int, float) and math.isfinite(x)


def _integer(x):
    return _number(x) and int(x) == x and abs(x) <= 2**53 - 1


def _wire(x):
    """Same type tags, UTF-16 key order and IEEE-754 big-endian values as simulation-lab.mjs."""
    if type(x) in (int, float):
        _require(_number(x), 'nonfinite replay value')
        return ['number', struct.pack('>d', x or 0).hex()]
    if isinstance(x, list):
        return ['array', [_wire(item) for item in x]]
    if isinstance(x, dict):
        keys = sorted(x, key=lambda key: key.encode('utf-16-be'))
        return ['object', [[key, _wire(x[key])] for key in keys]]
    return x


def _input_hash(row):
    inputs = [row[name] for name in ('c', 'hz', 'tickHz', 'ticks', 'interval')]
    encoded = json.dumps(_wire(inputs), ensure_ascii=False, separators=(',', ':'))
    return hashlib.sha256(encoded.encode('utf-8')).hexdigest()


def validate(row):
    _require(isinstance(row, dict) and row.get('schema') == 2 and
             isinstance(row.get('c'), dict) and row['c'], 'expected v2 replay with case identity')
    limits = row.get('limits')
    _require(row.get('level') == 'fixture' and _text(row.get('run_id')) and
             isinstance(limits, list) and limits and all(map(_text, limits)),
             'missing run identity, fixture level or limits')
    _require(all(_integer(row.get(k)) and row[k] > 0 for k in ('hz', 'tickHz', 'ticks', 'interval')),
             'invalid replay clock')
    _require(_hex(row.get('harness_sha256'), 64) and _hex(row.get('adapter_sha256'), 64)
             and row.get('input_sha256') == _input_hash(row), 'invalid replay fingerprint')
    trace = row.get('trace')
    ticks, interval = int(row['ticks']), int(row['interval'])
    _require(isinstance(trace, list) and len(trace) == 1 + (ticks + interval - 1) // interval
             and _hex(row.get('final'), 24), 'missing checkpoints or final host')
    for i, pair in enumerate(trace):
        _require(isinstance(pair, list) and len(pair) == 2 and _integer(pair[0])
                 and pair[0] == min(i * interval, ticks) and _hex(pair[1], 24),
                 f'invalid checkpoint {i}')
    metrics = row.get('metrics')
    _require(isinstance(metrics, dict) and any(map(_number, metrics.values())), 'missing numeric metrics')
    _wire(metrics)


def read(path):
    rows = json.loads(Path(path).read_text(encoding='utf-8'))
    _require(isinstance(rows, list) and rows, 'no replay cases')
    index, runs = {}, set()
    for row in rows:
        validate(row)
        key = row['input_sha256']
        _require(row['run_id'] not in runs, 'duplicate run ID')
        _require(key not in index, 'duplicate replay case')
        runs.add(row['run_id'])
        index[key] = row
    return index


def compare(base, current):
    """Compare validated indexes. Distinct run IDs and batch timing never change host identity."""
    _require(base and base.keys() == current.keys(), 'unmatched replay cases')
    changes = []
    for key, row in current.items():
        prior = base[key]
        _require(all(row[k] == prior[k] for k in ('adapter_sha256', 'harness_sha256')),
                 'incompatible replay sources')
        first = next((t for (t, a), (_, b) in zip(prior['trace'], row['trace']) if a != b), None)
        if first is None and prior['final'] != row['final']:
            first = row['ticks']
        before, after = prior['metrics'], row['metrics']
        metrics = sorted(k for k in before.keys() | after.keys()
                         if k not in before or k not in after or _wire(before[k]) != _wire(after[k]))
        if first is not None or metrics:
            changes.append(dict(key=key, c=row['c'], hz=row['hz'], firstHostCheckpoint=first, metrics=metrics))
    return changes


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('baseline', type=Path)
    cli.add_argument('candidate', type=Path)
    args = cli.parse_args()
    try:
        base = read(args.baseline)
        changes = compare(base, read(args.candidate))
    except (OSError, ValueError, TypeError, OverflowError, RecursionError) as error:
        cli.error(str(error))
    for change in changes[:10]:
        print(json.dumps(change, separators=(',', ':')))
    print(len(changes), 'of', len(base), 'changed')
    return int(bool(changes))


if __name__ == '__main__':
    sys.exit(main())
