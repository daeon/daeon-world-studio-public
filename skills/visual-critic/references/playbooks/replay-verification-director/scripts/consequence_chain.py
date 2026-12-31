"""Festival crossing. Synthetic beats demonstrate a decision window, not human reaction time."""
from consequence_view import allocate, ride
from consequence_world import canopy, irrigation


def crossing(cheap=False, reserve=True, *, repair=None, take_bypass=None):
    """A courier can take the dry arcade or pass the festival mill by water.

    The rail approach is identical until the fork. A loose silk strip trips the
    water clock. The mill gate pauses when that signal reaches it. The view
    controls which warning reaches a scripted rider, never the gate itself.
    """
    approach = ride(cheap)
    start = approach['positions'].index(8)
    cloth = canopy('L', repair=repair)
    warnings = [start + r['tick'] for r in cloth if r['warning']]
    release = [start + r['tick'] for r in cloth if r['release']]
    snag = next((start + r['tick'] for r in cloth if 'silk' in r['loose']), None)
    gate = [] if snag is None else [
        [snag + delay, action] for delay, site, action in irrigation()['events'] if site == 'mill']
    world = dict(warnings=warnings, release=release, snag=snag, gate=gate)

    # Lanterns compete with the warning in the same presented frame. A lower
    # draw cadence must retain the original contact tick across a skipped draw.
    slots = 2 if cheap else 6
    seen, shown = None, []
    for draw in approach['draws']:
        if not draw['crossings']:
            continue
        cues = [(f'lantern-{i}', 'decoration', 5 - i) for i in range(4)]
        cues.append(('rail', 'contact', 1))
        if any(t in warnings for t in draw['crossings']):
            cues.append(('silk', 'warning', 1))
        shown = allocate(cues, slots, reserve)['shown']
        if 'silk' in shown:
            seen = draw['tick']

    # The fork closes after two beats, independent of whether a hook fails.
    # A recorded choice overrides the policy. Replaying it must survive a lost cue.
    fork = start + 2
    if take_bypass is None:
        take_bypass = seen is not None and seen < fork
    arrival = fork + (7 if take_bypass else 6)
    wait = 0
    if not take_bypass:
        state = 'on'
        for tick, action in gate:
            if tick <= arrival:
                state = action
            elif state == 'off' and action == 'on':
                wait = tick - arrival
                break
    return dict(world=world, slots=slots, shown=shown, seen=seen, fork=fork,
                route='arcade' if take_bypass else 'mill', wait=wait, finish=arrival + wait)


def chain():
    a, b, f = crossing(), crossing(True), crossing(True, False)
    return dict(
        baseline=a, variant=b, fault=f,
        checks=dict(
            same_world=a['world'] == b['world'] == f['world'],
            cheaper=b['slots'] < a['slots'] and len(b['shown']) < len(a['shown']),
            warning=a['seen'] is not None and b['seen'] is not None and
                    a['seen'] < b['seen'] < b['fork'] and b['world']['release'] == [b['fork']],
            detour=a['route'] == b['route'] == 'arcade' and a['finish'] == b['finish'],
            fault_detected=f['seen'] is None and f['route'] == 'mill' and f['wait'] > 0
                           and f['finish'] > b['finish']),
        decision='Keep the lighter view if the warning still buys time to turn. Try the crossing '
                 'with real couriers and a repaired canopy before treating every warning as a detour.')
