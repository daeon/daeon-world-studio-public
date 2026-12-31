"""Original game fixtures. Units, timings and rules are illustrative design choices."""
from heapq import heappop, heappush
from math import exp


def canopy(missing, grace=2, repair=None):
    """A festival canopy hangs from hooks. Share beads evenly over each strip's live hooks."""
    strips = {'silk': ('LC', 6), 'linen': ('CR', 6), 'flag': ('F', 2)}
    if missing not in set('LCRF') or grace < 0:
        raise ValueError('Choose a canopy hook and a nonnegative grace period.')
    live = set('LCRF') - {missing}
    strain = dict.fromkeys('LCRF', 0)
    trace = []
    for tick in range(4):
        if tick == repair:
            live.add(missing)
        loads = {key: 0 for key in sorted(live)}
        loose = []
        for name, (links, beads) in strips.items():
            attached = live.intersection(links)
            if not attached:
                loose.append(name)
            for key in attached:
                loads[key] += beads / len(attached)
        warn, release = [], []
        for key, load in loads.items():
            strain[key] = strain[key] + 1 if load > 7 else 0
            if strain[key] > grace:
                release.append(key)
            elif strain[key] == 1:
                warn.append(key)
        # Commit together. No strip can lose support halfway through this tally.
        trace.append(dict(tick=tick, loads=loads, warning=warn, release=release, loose=loose))
        live.difference_update(release)
    return trace


def structure():
    a, b, f = canopy('C'), canopy('L'), canopy('L', grace=0)

    def announced(rows):
        warnings = {}
        for row in rows:
            for hook in row['warning']:
                warnings[hook] = row['tick']
            for hook in row['release']:
                if warnings.get(hook, row['tick']) >= row['tick']:
                    return False
        return True

    return dict(baseline=a, variant=b, fault=f,
                checks=dict(same_load=sum(a[0]['loads'].values()) == sum(b[0]['loads'].values()) == 14,
                            topology=not a[-1]['loose'] and b[-1]['loose'] == ['silk'],
                            lead=announced(b) and b[2]['release'] == ['C'],
                            protected=all(r['loads']['F'] == 2 for r in a + b),
                            fault_detected=not announced(f)),
                decision='Keep one authored sag if every route has the same outcome. Use shared supports when a warning lets the courier change course.')


def irrigation(budget=5, isolated=(), stale=False):
    """Pause and restart a water clock. Relays have delays, a loop and a redundant path."""
    links = {'gate': [('lane', 1), ('court', 3)], 'lane': [('court', 1), ('mill', 7)],
             'court': [('lane', 1), ('mill', 2)], 'mill': [], 'well': []}
    if budget < 0 or set(isolated).difference(links):
        raise ValueError('Choose a nonnegative budget and known relays.')
    sent = [0, 3]
    queue = [(start, epoch, 'gate') for epoch, start in enumerate(sent)]
    seen, latest, transitions = set(), {}, []
    while queue:
        tick, epoch, site = heappop(queue)
        if site in isolated or (epoch, site) in seen:
            continue
        seen.add((epoch, site))
        if epoch < latest.get(site, -1):
            continue
        latest[site] = epoch
        transitions.append([tick, site, 'on' if epoch else 'off'])
        for neighbor, delay in links[site]:
            if tick + delay - sent[epoch] <= budget:
                heappush(queue, (tick + delay, epoch, neighbor))
    state = {site: site not in isolated for site in links}
    # A broken consumer confuses a returning signal with a repair to a cut line.
    for _, site, action in transitions:
        state[site] = action == 'on'
        if stale and action == 'on':
            for neighbor, _ in links[site]:
                state[neighbor] = True
    return dict(events=transitions, final=state)


def cascade():
    a = irrigation()
    b = irrigation(isolated=('lane',))
    f = irrigation(isolated=('lane',), stale=True)
    # The well is disconnected. The mill is connected but one tick out of range.
    short = irrigation(budget=3)

    def arrivals(run, target='mill'):
        return [t for t, site, _ in run['events'] if site == target]

    return dict(baseline=a, variant=dict(b, low_budget=short), fault=f,
                checks=dict(reroute=arrivals(a) == [4, 7] and arrivals(b) == [5, 8],
                            bounded=not arrivals(short) and arrivals(short, 'court') == [2, 5],
                            disconnected=all(not arrivals(r, 'well') for r in (a, b, short)),
                            restored=all(a['final'].values()) and b['final']['mill'] and not b['final']['lane'],
                            fault_detected=f['final']['lane'] != b['final']['lane']),
                decision='Use a local fade if nobody can anticipate the next interruption. Keep delayed relays when a second route changes that prediction.')


def flight(draw_stride, draw_driven=False, rise=2):
    """One second climbing, two gliding. The flight path belongs to the 60 Hz host."""
    if draw_stride < 1:
        raise ValueError('Draw stride must be positive.')
    height, effort, samples = 0., 0., []
    for tick in range(1, 181):
        previous = height
        if tick <= 60:
            height += rise / 60
        demand = min(1., max(0., (height - previous) * 30))
        if not draw_driven or tick % draw_stride == 0:
            tau = .5 if demand > effort else 2.
            effort += (demand - effort) * (1 - exp(-1 / (60 * tau)))
        if tick in (30, 60, 90, 120, 180):
            samples.append([tick, round(height, 4), round(effort, 4)])
    return dict(draw_every=draw_stride, tick_height_effort=samples)


def biomechanics():
    a, b, f = flight(1), flight(3), flight(3, draw_driven=True)
    key = 'tick_height_effort'
    rise, peak, glide, _, end = [row[2] for row in a[key]]
    # Compare fractions of the way to each target over the same half second.
    # The climb starts one unit below demand. Recovery starts peak units above it.
    # Leave a margin for the four-decimal samples.
    return dict(baseline=a, variant=b, fault=f,
                checks=dict(cadence=a[key] == b[key],
                            recovery=0 < end < glide < peak and 0 < rise < peak,
                            slower_release=peak > 0 and rise - (peak - glide) / peak > .001,
                            fault_detected=f[key] != b[key]),
                decision='A steady glide can use a simple pose loop. Carry exertion across the crest if it makes a hard climb legible without changing steering.')


def landing(reach, conflate=False):
    """A water landing depresses a floating pad. Ripples can reach other markers."""
    if reach < 0:
        raise ValueError('Ripple reach must be nonnegative.')
    activated, ripple = [], []
    for name, distance in [('pad', 0), ('reed', 2), ('buoy', 5), ('shore', 9)]:
        if distance <= (reach if conflate else 1):
            activated.append(name)
        if reach and distance <= reach:
            ripple.append([name, distance * 2])
    return dict(activated=activated, ripple_ticks=ripple)


def presence():
    a, b, f = landing(3), landing(6), landing(6, conflate=True)
    return dict(baseline=a, variant=b, fault=f,
                checks=dict(contact=a['activated'] == b['activated'] == ['pad'],
                            outward=b['ripple_ticks'] == a['ripple_ticks'] + [['buoy', 10]],
                            fault_detected=f['activated'] != b['activated'] and f['ripple_ticks'] == b['ripple_ticks']),
                decision='Keep the cheaper contact cue where no observer can see the shore. Add a traveling response when it helps judge speed or scale.')


def ferry(catch, ignore_lease=False):
    """A cast rope returns to its mooring unless caught. Late callbacks carry the old lease."""
    revision, owner = 0, 'quay'
    history = []
    def transfer(tick, expected, destination):
        nonlocal revision, owner
        accepted = ignore_lease or expected == revision
        if accepted:
            owner = destination
            revision += 1
        history.append(dict(tick=tick, body='rope-7', revision=revision, owner=owner,
                            requested=destination, accepted=accepted))
    transfer(0, 0, 'courier')
    transfer(1, 1, 'air')
    airborne = revision
    if catch:
        transfer(2, airborne, 'deckhand')
    transfer(3, airborne, 'quay')
    transfer(4, revision, 'courier')
    return history


def lifecycle():
    a, b, f = ferry(False), ferry(True), ferry(True, ignore_lease=True)
    return dict(baseline=a, variant=b, fault=f,
                checks=dict(returned=a[-2]['owner'] == 'quay' and a[-2]['accepted'],
                            caught=b[-2]['owner'] == 'deckhand' and not b[-2]['accepted'],
                            reused=len({e['body'] for e in a + b}) == 1 and
                                   a[-1]['owner'] == b[-1]['owner'] == 'courier',
                            fault_detected=f[-2]['accepted'] and f[-2]['owner'] != b[-2]['owner']),
                decision='Pool background props freely. Retain identity and check handoff versions whenever a delayed action can reclaim a carried object.')


CASES = {'structure': structure, 'cascade': cascade, 'biomechanics': biomechanics,
         'presence': presence, 'lifecycle': lifecycle}
