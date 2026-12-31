"""Compare independently scored decisions after blind review. No model calls or storage."""
import argparse
import json
from pathlib import Path


def label(x):
    return isinstance(x, str) and x.strip() and x == x.strip()


def check(pair):
    if not isinstance(pair, dict) or not all(label(pair.get(k)) for k in ('case', 'reviewer', 'rubric')):
        raise ValueError('missing case, reviewer or rubric')
    if pair.get('blind') is not True or pair.get('holdout') is not True:
        raise ValueError('unblinded or training case')
    rows = [pair.get(k) for k in ('baseline', 'adaptive')]
    for row in rows:
        if not isinstance(row, dict) or not all(label(row.get(k)) for k in ('author', 'evidence', 'decision', 'control')):
            raise ValueError('missing matched context or decision')
        if row['author'].casefold() == pair['reviewer'].casefold():
            raise ValueError('self-review')
        if type(row.get('preserved')) is not bool:
            raise ValueError('unobserved control')
        if type(row.get('useful')) is not int or row['useful'] not in range(5):
            raise ValueError('expected an integer usefulness grade from 0 to 4')
        if any(type(row.get(k)) is not int or row[k] < 0 for k in ('guide_bytes', 'budget')):
            raise ValueError('missing observed guide cost or budget')
        if row['guide_bytes'] > row['budget']:
            raise ValueError('over budget')
    a, b = rows
    if any(a[k] != b[k] for k in ('evidence', 'control', 'budget')):
        raise ValueError('different evidence, control or budget')
    if not (a['preserved'] or b['preserved']):
        raise ValueError('both controls failed')
    delta = b['useful'] - a['useful']
    if a['preserved'] != b['preserved']:
        outcome = 'win' if b['preserved'] else 'loss'
    else:
        outcome = 'win' if delta > 0 else 'loss' if delta < 0 else 'tie'
    return dict(case=pair['case'], outcome=outcome, grade_delta=delta,
                control_changed=a['preserved'] != b['preserved'],
                bytes_delta=b['guide_bytes'] - a['guide_bytes'])


def review(pairs):
    if not isinstance(pairs, list) or not pairs:
        raise ValueError('supply a nonempty list of matched cases')
    compared, excluded, ids = [], [], set()
    for i, pair in enumerate(pairs):
        key = pair.get('case') if isinstance(pair, dict) else None
        if label(key):
            if key in ids:
                raise ValueError('duplicate case ' + key)
            ids.add(key)
        try:
            compared.append(check(pair))
        except ValueError as err:
            excluded.append(dict(index=i, case=key, reason=str(err)))
    counts = {k: sum(x['outcome'] == k for x in compared) for k in ('win', 'loss', 'tie')}
    return dict(paired=len(compared), excluded=excluded, outcomes=counts, comparisons=compared,
                guide_bytes_delta=sum(x['bytes_delta'] for x in compared),
                limits='Descriptive only. Provenance, independence and blindness are supplied declarations. No automatic promotion.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('reviews', type=Path)
    args = p.parse_args()
    try:
        result = review(json.loads(args.reviews.read_text(encoding='utf8')))
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    print(json.dumps(result, indent=2))
    return int(bool(result['excluded']))


if __name__ == '__main__':
    raise SystemExit(main())
