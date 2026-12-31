"""Compare two creative treatments against a baseline and a deliberately broken control."""
import argparse
from collections import Counter
import json
from math import atan2, ceil, degrees, log10
from pathlib import Path
from statistics import mean

# A camera advances 20 m toward a wind tower, starting 80 m away.
# A parapet halfway along the street can occlude the lower part of the tower.
def visual(height, wall):
    frames = []
    for x in range(21):
        upper = degrees(atan2(height - 2, 80 - x))
        lower = degrees(atan2(wall - 2, 40 - x))
        frames.append(max(0, upper - lower))
    return dict(first_deg=round(frames[0], 2), last_deg=round(frames[-1], 2),
                visible_frames=sum(f > 0 for f in frames),
                mean_deg=round(mean(frames), 2))


def world(extra_edges, broken=False):
    # An undirected district. Count trips still possible after losing one link.
    edges = ([] if broken else ['AB']) + ['BC', 'CD', 'DE', 'EF'] + list(extra_edges)
    def connected(skip):
        reached = {'A'}
        for _ in range(5):
            for edge in edges:
                if edge != skip and reached.intersection(edge):
                    reached.update(edge)
        return len(reached)
    reach = [connected(e) for e in edges]
    return dict(open_sites=connected(None), worst_sites=min(reach),
                closures_cutting_access=sum(n < 6 for n in reach))


def motion(deceleration, delay):
    # Half-second of ground braking at a fixed 120 Hz host tick.
    speed, distance = 12., 0.
    for tick in range(60):
        if tick >= delay:
            speed = max(0., speed - deceleration / 120)
        distance += speed / 120
    return dict(stop_segment_m=round(distance, 3), end_speed_mps=round(speed, 3),
                overshoot_m=round(max(0, distance - 4), 3))


def gameplay(sprint, penalty):
    # Failure costs an additional reset and recovery, then the courier finishes.
    safe = 30
    times = [sprint + p * penalty for p in (.1, .5)]
    return dict(practiced_s=times[0], novice_s=times[1], safe_s=safe,
                viable_routes=len({t < safe for t in times}) if safe not in times else 1)


def acoustic(wall_loss, duck):
    # Two equal sources at 10 m. Simplified free-field pressure decrease.
    direct = 83 - 20 * log10(10)
    bed = 66 - duck
    return dict(street_margin_db=direct - bed, courtyard_margin_db=direct - wall_loss - bed,
                level_difference_db=wall_loss)


def perception(lead, blackout):
    # A 20 m/s flight. The pilot commits at t=0. Only contiguous warning counts.
    n = longest = 0
    for tick in range(-120, 0):
        available = tick >= -lead and tick not in range(*blackout)
        n = n + 1 if available else 0
        longest = max(n, longest)
    return dict(longest_ms=round(longest * 1000 / 60), travel_m=round(longest * 20 / 60, 2))


def performance(far_ms, cadence):
    # Synthetic time series, including a burst when a district enters residency.
    samples = [9 + far_ms + (5 if i % cadence == 0 else 0) for i in range(240)]
    return dict(p95_ms=sorted(samples)[ceil(.95 * len(samples)) - 1],
                late_frames=sum(t > 1000 / 60 for t in samples),
                longest_ms=max(samples), mean_ms=round(mean(samples), 2))


def experimental(distance, thickness):
    # Move a curtain of sand. Increasing contrast alone can also hide the landmark.
    def signal(moved, thickened):
        center = distance if moved else 0
        radius = thickness if thickened else 4
        return sum(abs(x - center) > radius for x in range(-10, 11))
    base, move, thicken, both = [signal(i, j) for i, j in ((0,0),(1,0),(0,1),(1,1))]
    return dict(base=base, shifted=move, widened=thicken, combined=both,
                interaction_columns=both - move - thicken + base)


def ballots(order=('B', 'tie', 'A'), broken=False):
    return [dict(reviewer=f'observer-{i}', blind=True, independent=True,
                 same_route=not broken, protected=True, choice=c)
            for i, c in enumerate(order)]


def judgment(rows):
    """Score matched observations only. Never infer a vote from an omitted response."""
    if not isinstance(rows, list) or not rows:
        raise ValueError('Supply a nonempty array of ballots')
    seen, counts = set(), Counter()
    flags = ('blind', 'independent', 'same_route', 'protected')
    for r in rows:
        if not isinstance(r, dict) or set(r) != {'reviewer', 'choice', *flags}:
            raise ValueError('Unexpected ballot fields')
        name = r['reviewer']
        if not isinstance(name, str) or not name.strip() or name.strip() in seen:
            raise ValueError('Missing or repeated reviewer')
        seen.add(name.strip())
        if r['choice'] not in ('A', 'B', 'tie') or any(type(r[k]) is not bool for k in flags):
            raise ValueError('Invalid choice or observation flags')
        counts[r['choice'] if all(r[k] for k in flags) else 'excluded'] += 1
    return {k: counts[k] for k in ('A', 'B', 'tie', 'excluded')}


# Every case declares three proposals on one fixed setup and one sensitivity check.
# Values are deliberately varied across alternatives. No prediction is a taste score.
CASES = {
    'visual': (
        'Frame a Yazd wind tower above a roofline on the moving approach.',
        'Can people recall the landmark on a second street with cheap lighting?',
        visual, [('existing roof', (20, 9)), ('taller tower', (30, 9)),
                 ('lower foreground roof', (20, 4)), ('solid obstruction', (20, 23))],
        lambda r: r['visible_frames'] > 0,
        lambda a,b,c: b['mean_deg'] > a['mean_deg'] and c['last_deg'] > a['last_deg']),
    'world': (
        'Keep districts accessible during a single bridge closure.',
        'Do players discover a detour naturally, and does it still feel like Yazd?',
        world, [('linear roofs', ([],)), ('market bypass', (['AD'],)),
                ('return loop', (['AF'],)), ('isolated start', ([], True))],
        lambda r: r['open_sites'] == 6,
        lambda a,b,c: a['closures_cutting_access'] > b['closures_cutting_access'] > c['closures_cutting_access']),
    'motion': (
        'Brake a buggy from 12 m/s before a four-metre ledge.',
        'Compare the feel of a hard stop and a soft stop with identical steering.',
        motion, [('firm', (24, 0)), ('strong', (30, 0)), ('brief coast', (30, 10)), ('late response', (24, 30))],
        lambda r: r['overshoot_m'] == 0,
        lambda a,b,c: b['stop_segment_m'] < a['stop_segment_m'] < c['stop_segment_m']),
    'gameplay': (
        'Give a rooftop shortcut value while preserving a safe street.',
        'Do people voluntarily switch routes after a miss?',
        gameplay, [('roof sprint', (22, 20)), ('faster risky jump', (18, 30)),
                   ('short recovery', (25, 12)), ('free win', (18, 1))],
        lambda r: r['viable_routes'] == 2,
        lambda a,b,c: b['practiced_s'] < a['practiced_s'] and c['novice_s'] < a['novice_s']),
    'acoustic': (
        'Keep an approaching bell above the street bed and below it behind a wall.',
        'Can listeners locate it in a real mix on speakers and headphones?',
        acoustic, [('archway', (8, 5)), ('deep courtyard', (17, 5)),
                   ('duck street noise', (8, 8)), ('wall bypass', (0, 5))],
        lambda r: r['street_margin_db'] > 0 > r['courtyard_margin_db'],
        lambda a,b,c: b['courtyard_margin_db'] < a['courtyard_margin_db'] and c['street_margin_db'] > a['street_margin_db']),
    'perception': (
        'Keep a gust warning on screen before a flight decision at 20 m/s.',
        'Can pilots respond without coaching or motion effects?',
        perception, [('late warning', (30, (0, 0))), ('early shadow', (90, (-60, -45))),
                     ('steady ridge cue', (75, (0, 0))), ('occluded', (60, (-60, 0)))],
        lambda r: r['longest_ms'] > 0,
        lambda a,b,c: c['travel_m'] > b['travel_m'] > a['travel_m']),
    'performance': (
        'Budget a streaming skyline against a 60 Hz target over 240 synthetic frames.',
        'Repeat on a warm target phone. Inspect tail times, missed frames and visual cost.',
        performance, [('full skyline', (5, 16)), ('cache skyline', (5, 60)),
                      ('cheap distant layer', (2, 16)), ('overload', (9, 16))],
        lambda r: r['late_frames'] < 240,
        lambda a,b,c: a['late_frames'] > b['late_frames'] > c['late_frames']),
    'experimental': (
        'Test moving and widening a sand curtain separately and together over 21 landmark columns.',
        'Does the dust frame the basin in motion, or merely leave empty space?',
        experimental, [('centered veil', (0, 6)), ('side curtain', (9, 6)),
                       ('split horizon', (14, 6)), ('whiteout', (0, 12))],
        lambda r: r['combined'] > 0,
        lambda a,b,c: a['combined'] < b['combined'] < c['combined'] and c['interaction_columns'] != 0),
    'judgment': (
        'Test whether an independent comparison preserves disagreements, reversals and exclusions.',
        'Use concealed matched clips. Ask what changed first, then record preference, including a tie.',
        judgment, [('split responses', (ballots(),)), ('second preferred', (ballots(('B','B','tie')),)),
                   ('original preferred', (ballots(('A','A','B')),)), ('unmatched paths', (ballots(broken=True),))],
        lambda r: r['excluded'] == 0,
        lambda a,b,c: a['A'] == a['B'] and b['B'] > b['A'] and c['A'] > c['B']),
}


def run(names=None):
    results, failures = {}, []
    for name in names or CASES:
        purpose, next_test, metric, variants, gate, contrast = CASES[name]
        outcomes = [metric(*args) for _, args in variants]
        a, b, c, fault = outcomes
        checks = dict(repeat=metric(*variants[0][1]) == a,
                      baseline=gate(a), alternatives=gate(b) and gate(c),
                      contrast=contrast(a, b, c), fault_detected=not gate(fault))
        results[name] = dict(question=purpose, next_test=next_test, checks=checks,
                             trials={key: dict(treatment=t, metrics=m) for key, (t, _), m in
                                     zip(('baseline', 'first', 'second', 'fault'), variants, outcomes)})
        failures.extend(f'{name}.{key}' for key, ok in checks.items() if not ok)
    return dict(labs=results, pairs=len(results)*2, failures=failures,
                scope='Deterministic synthetic comparisons only. No live game, device or participant measurements.',
                review='Independent review pending. Checks establish fixture sensitivity only.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('labs', nargs='*', metavar='LAB')
    parser.add_argument('--list', action='store_true')
    parser.add_argument('--reviews', type=Path, help='Score declared matched ballots separately from the fixtures')
    args = parser.parse_args()
    if args.list:
        print(json.dumps(list(CASES)))
        return 0
    if set(args.labs) - CASES.keys() or len(set(args.labs)) != len(args.labs):
        parser.error('Choose distinct labs from --list')
    out = run(args.labs)
    if args.reviews:
        try:
            rows = json.loads(args.reviews.read_text(encoding='utf8'))
            out['reported_ballots'] = dict(counts=judgment(rows), provenance='Self-reported, unauthenticated')
        except (ValueError, OSError) as error:
            parser.error(str(error))
    print(json.dumps(out, indent=2, allow_nan=False))
    return int(bool(out['failures'] or out.get('reported_ballots', {}).get('counts', {}).get('excluded')))


if __name__ == '__main__':
    raise SystemExit(main())
