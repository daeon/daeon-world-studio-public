"""Offline synthetic comparisons. All distances, costs and scores are fixture choices."""
from collections import deque
from itertools import combinations


def _report(a, b, fault, decision, **checks):
    return dict(baseline=a, variant=b, fault=fault, decision=decision, checks=checks)


def storm(receivers, *, snapshot=True):
    """Two hailstones hit in one tick. The first breaks a pane sheltering a lamp."""
    pane, lamp = True, 3
    arrivals = [(1, None), (2, None)]
    receipts = []
    tick = 0
    while arrivals:
        wave, arrivals = arrivals, []
        for serial, parent in wave:
            protected = pane
            for receiver in receivers:
                if receiver == 'pane' and pane:
                    pane = False
                    arrivals.append((3, serial))  # A falling fragment, next tick.
                if receiver == 'lamp' and not (protected if snapshot else pane):
                    lamp -= 1
            receipts.append(dict(tick=tick, event=serial, parent=parent, cover=protected, lamp=lamp))
        tick += 1
    return receipts


def sequencing():
    order = ('pane', 'lamp')
    a, b = storm(order), storm(order[::-1])
    fault = storm(order, snapshot=False)
    return _report(a, b, fault,
        'Use a per-event snapshot if later hits should exploit a breach. For a truly simultaneous '
        'volley, freeze the whole group instead. Omit secondary events that change no decision.',
        receiver_order=a == b, protected_once=[r['lamp'] for r in a] == [3, 2, 1],
        child_deferred=a[-1]['parent'] == 1 and [r['tick'] for r in a] == [0, 0, 1],
        fault_detected=fault[0]['lamp'] != b[0]['lamp'])


# Recorded tick, position along the course, clearance and collectible points.
# The lowest pass earns nothing. The highest score occurs elsewhere.
FLIGHT = tuple((tick, tick * 3, height, 10 if tick == 5 else 0)
               for tick, height in enumerate([9, 8, 7, 6, 4, 5, 7, 3, 1, 2, 6, 7]))


def replay(samples, capacity, skip_after=None):
    """Keep only complete dips with a two-sample approach and recovery."""
    history = list(deque(samples, maxlen=capacity))
    candidates = []
    for i in range(2, len(history) - 2):
        window = history[i - 2:i + 3]
        t, _, h, _ = window[2]
        if [row[0] for row in window] != list(range(t - 2, t + 3)):
            continue
        left, right = window[0][2], window[-1][2]
        if 0 < h < min(window[1][2], window[3][2], left, right):
            candidates.append((min(left, right) - h, t, window))
    clip = max(candidates)[2] if candidates else []
    return dict(retained=len(history), peak=clip[2][0] if clip else None,
                shown=[list(row) for row in clip[:skip_after]],
                resume=list(history[-1]) if history else None)


def cinematic():
    a, b = replay(FLIGHT, 12), replay(FLIGHT, 6)
    # Reverse the terrain profile while time and distance still advance.
    # The strongest dip now precedes the smaller one.
    profile = [(t, x, other[2], points)
               for (t, x, _, points), other in zip(FLIGHT, reversed(FLIGHT))]
    reverse = replay(profile, 12)
    # Lose the approach frame while the low point itself is still available.
    fault = replay([s for s in FLIGHT if s[0] != 7], 6)
    skip = replay(FLIGHT, 6, 2)
    return _report(a, dict(b, skipped=skip, reversed_profile=reverse), fault,
        'Keep the shorter history if it preserves the cause and recovery. If either is missing, '
        'stay in live play. Offer a replay only when the new view reveals something useful.',
        meaning=a['peak'] == b['peak'] == 8, bounded=b['retained'] < a['retained'],
        strength_over_recency=reverse['peak'] == 3,
        faithful=a['shown'] == b['shown'] == [list(s) for s in FLIGHT[6:11]],
        skip=skip['shown'] == b['shown'][:2] and skip['resume'] == b['resume'] == list(FLIGHT[-1]),
        fault_detected=fault['peak'] is None and not fault['shown'])


# Exposure ID, horizontal eye, aim at the subject plane, half-width, editorial score.
ROLL = (('arcade', 0, 0, 4, 99), ('tight', 7, 0, 1, 98), ('terrace', 6, 0, 4, 94),
        ('balcony', 7, 0, 4, 93), ('bank', -8, 0, 4, 89))


def sight(photo):
    """The rider spans [-2, 2]. A post at half depth covers [-0.5, 0.5]."""
    _, eye, aim, half_width, _ = photo
    if aim - half_width > -2 or aim + half_width < 2:
        return 'cropped'
    if (eye - 2) / 2 <= .5 and (eye + 2) / 2 >= -.5:
        return 'blocked'
    return 'clear'


def spread(roll, diversity, locked=(), *, check_sight=True):
    """Prefer a change of angle within a fixed quality allowance. Keep valid author picks."""
    eligible = [p for p in roll if not check_sight or sight(p) == 'clear']
    pairs = [(a, b) for a, b in combinations(eligible, 2)
             if set(locked) <= {a[0], b[0]}]

    def merit(pair):
        a, b = pair
        return a[4] + b[4] + diversity * min(1, abs(a[1] - b[1]) / 10)

    pair = max(pairs, key=merit, default=())
    return dict(picks=[p[0] for p in pair], visibility=[sight(p) for p in pair],
                raw_score=sum(p[4] for p in pair))


def witness():
    a, b = spread(ROLL, 0), spread(ROLL, 6)
    locked = spread(ROLL, 6, a['picks'])
    fault = spread(ROLL, 6, check_sight=False)
    return _report(a, dict(b, author_override=locked), fault,
        'Prefer a second vantage if it reveals a different relationship. For a before-and-after '
        'comparison use the same locked view. Leave a gap if no honest pair exists.',
        visible=a['visibility'] == b['visibility'] == ['clear', 'clear'],
        variety=b['picks'] == ['terrace', 'bank'] and 0 < a['raw_score'] - b['raw_score'] <= 6,
        author=locked == a, fault_detected='blocked' in fault['visibility'])


# One busy presentation. Multiple shards contend with a turn warning and a landing.
BURST = tuple((f'shard-{i}', 'debris', 100 - i) for i in range(10)) + (
    ('bank', 'warning', 30), ('tap', 'contact', 10), ('touchdown', 'contact', 20))


def allocate(cues, slots, reserve=True):
    if slots < 0:
        raise ValueError('Negative capacity')
    ranked = sorted(cues, key=lambda c: (-c[2], c[0]))
    picks = []
    if reserve:
        for kind in ('warning', 'contact'):
            best = next((c for c in ranked if c[1] == kind), None)
            if best:
                picks.append(best)
    # Unused capacity is available to any remaining cue.
    rest = [c for c in ranked if c not in picks]
    return dict(slots=slots, shown=[c[0] for c in (picks + rest)[:slots]])


def priorities():
    a, b, fault = allocate(BURST, 6), allocate(BURST, 2), allocate(BURST, 2, False)
    return _report(a, b, fault,
        'Reserve the warning and contact while they explain a choice. If a permanent landmark '
        'already carries the warning, compare a simpler queue in that same busy frame.',
        protected=a['shown'][:2] == b['shown'] == ['bank', 'touchdown'],
        bounded=all(len(row['shown']) <= row['slots'] for row in (a, b, fault)),
        order=allocate(reversed(BURST), 2) == b,
        fault_detected='bank' not in fault['shown'] and 'touchdown' not in fault['shown'])


def ride(adaptive, drop_ticks=False):
    """Simulated 60 Hz rail trip. Only the presentation may coalesce two ticks."""
    position, stride, late, cool = 0, 1, 0, 0
    trace, draws, pending = [], [], []
    for tick in range(16):
        present = (tick + 1) % stride == 0
        if present or not drop_ticks:
            position += 2 if tick == 6 else 1
            if position == 8:
                pending.append(tick)
        trace.append(position)
        if not present:
            continue
        # Synthetic costs, with one isolated stall and one sustained overload.
        ms = 22 if tick in (1, 4, 5, 6, 7) else 10
        draws.append(dict(tick=tick, cost_ms=ms, crossings=pending))
        pending = []
        late = late + 1 if ms > 1000 / 60 else 0
        cool = cool + 1 if ms < 12 else 0
        if adaptive and late >= 2:
            stride = 2
        if adaptive and cool >= 3:
            stride = 1
    return dict(positions=trace, draws=draws)


def fidelity():
    a, b, fault = ride(False), ride(True), ride(True, drop_ticks=True)

    def crossings(row):
        return [t for frame in row['draws'] for t in frame['crossings']]

    return _report(a, b, fault,
        'Reduce view cadence only if a warm-device trace confirms sustained rendering pressure '
        'and the warning remains timely. Keep normal cadence after an isolated hitch.',
        same_path=a['positions'] == b['positions'], fewer_draws=len(b['draws']) < len(a['draws']),
        preserved=crossings(a) == crossings(b) == [6],
        recovered=[row['tick'] for row in b['draws'][-3:]] == [13, 14, 15],
        fault_detected=fault['positions'] != a['positions'] and crossings(fault) != [6])


CASES = dict(sequencing=sequencing, cinematic=cinematic, witness=witness,
             priorities=priorities, fidelity=fidelity)
