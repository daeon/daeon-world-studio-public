"""Propose a discriminating action. A route cannot certify that an action was performed."""
import re
from .bridge import index, adaptive, family, REG, native

# Narrow comparisons supplement broad family tests when a symptom spans multiple owners.
# (alternative key, vary, reversal, protected comparison)
PROBES = {
 'contextual-onboarding': ('tutorial-runtime','Offer one contextual hint, then remove it on a different route. Compare the first unaided attempt.',
 'If the correct gesture fails to register, check input acceptance before revising the hint.','Same gesture, timing window and opportunity to skip.'),
 'tutorial-runtime': ('adaptive-tutorial-director','Interrupt the lesson on either side of a committed action. Reload and check progress and duplicate credit.',
 'If the state is right but the player still needs the cue, test unaided transfer.','Same action sequence, save slot and completion rule.'),
 'localization-director': ('rendering','Render a mixed-direction label with numbers, then change the value while focused. Compare glyph order to the logical value.',
 'If the glyph run is correct before the final composite, check clipping downstream.','Unchanged numeric value, input focus and tap bounds.'),
 'design-system-director': ('rendering','Render the same control in its smallest and largest states against a busy background and a flat one.',
 'If only the composited image fails, isolate the transparency pass.','Same text, interaction states and contrast target.'),
 'risk-reward-economy': ('intrinsic','Compare the safe and risky routes at matched skill. Change the bonus alone and measure loss exposure per attempt.',
 'If both choices persist without a bonus, test the pleasure of the route itself.','Unchanged hazards, base payout and restart cost.'),
 'world-streaming': ('performance','Repeat a fast approach, reversal and cancellation with the exact same tiles pinned locally. Inspect the first missing replacement.',
 'If a fully resident run still hitches, profile presentation time.','Identical camera, travel speed, residency budget and path.'),
 'surface-memory': ('causality','Mark a fixed patch and an untouched neighbor. Leave and return across a tile reload with the same elapsed time.',
 'If the mark is already missing before eviction, inspect the initial disturbance.','Same contact path, surface and elapsed time.'),
 'environmental-progression': ('runtime','Visit one completed and one untouched district before and after reopening the same save. Compare the visible consequence of the same milestone.',
 'If completion was lost or duplicated, inspect its committed event.','Unrelated district and milestone payout stay fixed.'),
 'ux-research-lab': ('interface','Compare matched newcomers on a fresh unprompted task. Include skips and unsuccessful first attempts in the denominator.',
 'If people execute only under guidance, return to the teaching design.','Same device, accepted action and opportunity to skip.'),
 'acoustic-propagation': ('spatial-audio-engineering','Move one barrier between a fixed listener and source. Compare direct and reflected arrivals.',
 'If the path timings agree but direction is wrong, check listener space.','Fixed source, listener, gain and event time.'),
 'hydrology-aquatic-environments-director': ('simulation','Vary one upstream gate. Compare depth and flow at a connected pool and an isolated one over equal elapsed time.',
 'If water changes before the gate event, inspect update order.','Same total inflow and unaffected basin.'),
 'image-pipeline-architecture': ('shader','Compare a fixed linear reference ramp before and after each pass. Bypass one output transform at a time.',
 'If the ramp is already wrong in the first pass, inspect the material.','Fixed exposure, camera and target color space.'),
 'planetary-rendering': ('streaming','Measure the same surveyed point from both sides of a local-origin shift with tiles resident.',
 'If only a late replacement moves the target, inspect tile loading.','Same geographic coordinates and height datum.'),
 'spatial-audio-engineering': ('runtime','Replay a moving emitter with one focus loss and regain. Count voice starts and compare left and right direction.',
 'If event timestamps already differ, inspect the host event stream.','Same listener orientation, event IDs and mix.'),
 'temporal-orchestration': ('runtime','Run the same real-time interval at two travel multipliers and log distance, host ticks and environmental clocks separately.',
 'If the multiplier changes the wrong accepted command, check mapping before the clock.','Hold real duration, seed and initial conditions fixed.'),
 'human-activities-social-choreography-director': ('simulation','Interrupt one shared errand mid-handoff. Observe whether each person resumes without duplicating an object.',
 'If two agents own the same item at once, inspect the shared update.','Same starting schedule and adjacent undisturbed group.'),
 'environmental-transition-director': ('runtime','Reverse at the midpoint of the crossing, then complete the same trip. Count destination activations on each run.',
 'If the transition commits twice with all assets resident, inspect the host event.','Same entry path, travel rate and one destination.'),
}
DEFAULT_CONTROLS = {
 'runtime':'Same input sequence and unaffected control path.',
 'motion':'Same support transforms, path and joint limits.',
 'embodiment':'Fixed support trace and an airborne near miss.',
 'audio':'Unchanged host event IDs, travel multiplier and listener pose.',
 'rendering':'Same accepted motion, timing and camera pose.',
 'perception':'Identical accepted steering, trajectory and field of view.',
 'interface':'Same accepted action and timing window with the help removed.',
 'replay':'Same candidate, seed and input tape with one untouched run.',
 'performance':'Same build, warm-up, path and device.',
 'cinematography':'Unchanged playable state on a full viewing and a skip.',
 'intrinsic':'Same challenges with all external incentives removed.',
}
HUMAN = {'intrinsic','embodiment','perception','story','interface','ux-research-lab'}
TRACE = {'runtime','simulation','replay','progression','memory','encounter','causality','streaming','atmosphere','everyday'}
def trial(key, question, mode, controls):
    if key not in index.DOCS:
        return None
    fam = family(key)
    e = adaptive.experiment(key, mode, controls)
    control = DEFAULT_CONTROLS.get(fam,'Same candidate, initial state and viewpoint with one unaffected path.')
    probe = PROBES.get(key)
    if key=='runtime' and re.search(r'cursor|mouse|escape|pointer',question,re.I):
        probe=('gameplay-camera','Pause and resume twice. Compare pointer deltas, accepted yaw and displayed heading past the screen edge.',
               'If accepted yaw continues through the failure, inspect camera follow.','Unchanged touch steering and an accessible way to exit pointer lock.')
    elif key=='runtime' and re.search(r'credit|save|duplicate|twice|unlock|debit|progress|reward',question,re.I):
        probe=('progression','Log each accepted event ID, save and reload, then retry the same input. Count state changes per eligible action.',
               'If each transaction occurs once but the benefit is wrong, inspect the reward rule.','Unchanged award schedule and a failed attempt with no credit.')
    elif key=='atmosphere' and re.search(r'gust|wind|lift|air|ridge',question,re.I):
        probe=('simulation','Sample the same points on both sides of a ridge with the air field held steady and then disabled.',
               'If the sampled field agrees but motion differs, compare force integration.','Same wind seed, altitude profile and no-wind glide.')
    elif key=='optical-simulation-director':
        control='Identical trajectory, clock, accepted gesture and travel rate.'
    if probe:
        rival, vary, switch, control = probe
        e = dict(subject=key,scope=key,alternative=rival,vary=vary,challenges=switch,
                 supports='Isolate the first difference that reproduces under the control.',
                 omitted_case=e['omitted_case'],status='proposed only')
    e['hold_fixed']=list(dict.fromkeys([*controls,control]))
    e['requires']=('device' if fam=='performance' or key=='mobile-ergonomics-director' else
                   'human' if fam in HUMAN or key in HUMAN else 'trace' if fam in TRACE else 'artifact')
    if mode=='adversarial':
        e['countercase']='Blind an independent observer to the order of a clean control and one known failure.'
    if mode=='exploratory':
        e['transfer']='Remove the proposed mechanism in the destination and compare with a cheaper cue.'
    return e

def schema_brief(keys, proposed, question, protect, mode='audit'):
    """Retain native grouping and inferred duties. Never assign a claim to an invented owner."""
    from .bridge import planner
    base = planner.plan(keys,mode=mode)
    outputs = []
    for n,o in enumerate(base['outcomes'],1):
        group=[k for k in keys if native.resolve(k) in o['assignments'].values()
               or k in o['capabilities'] or (not o['assignments'] and k=='game-director')]
        for d in o['decisions']:
            if d not in {family(k) for k in group}:
                group.append(d)
        if not group:
            continue
        task = dict(id=f'focus-{n}',question=question,keys=group,preserve=list(protect))
        trials=[proposed[k] for k in group if k in proposed]
        if trials:
            task['preserve']=list(dict.fromkeys([*protect,*(v for p in trials for v in p['hold_fixed'])]))
            checks={}
            for p in trials:
                claim = index.record(p['subject'])[0]+' — '+p['vary']
                checks[claim] = dict(claim=claim,requires=p['requires'])
            task['checks']=list(checks.values())
            first=next((p for p in trials if native.resolve(p['subject'])==o['outcome_owner']),trials[0])
            if family(first['alternative']) not in o['decisions'] and not first.get('restricted'):
                task.update(reopen_if=first['challenges'],escalate_to=family(first['alternative']))
        outputs.append(task)
    return dict(schema=2,outcomes=outputs)
