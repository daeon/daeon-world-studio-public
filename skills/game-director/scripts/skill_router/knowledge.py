"""Decision patterns for assembling project-specific reading and falsifiable studies."""
import re

# Patterns describe an interaction. The catalog still owns every selector.
# Identify one phenomenon, transfer a principle and try to disprove the combination.
# A selected guide can suggest a small experiment. A proposal never implies execution.
CONSEQUENCE_CASES = {
    'structural-dynamics-director': ('structure',),
    'cascading-systems-director': ('cascade', 'sequencing'),
    'physical-object-lifecycle-director': ('lifecycle',),
    'embodied-interaction-director': ('presence', 'biomechanics'),
    'physiological-simulation': ('biomechanics',),
    'cinematic-event-director': ('cinematic',),
    'witness-perspective-director': ('witness',),
    'editorial-intelligence-director': ('witness',),
    'simulation-fidelity-director': ('priorities', 'fidelity'),
}

# Two capabilities can share a fixture, or one capability can own distinct questions.
# Keep the question that would change the decision visible in the normal advisory result.
TRIALS = {
    'structure': 'Remove equal support in different places. If nothing changes a route, compare an authored sag.',
    'cascade': 'Disconnect one relay and interrupt recovery. Does an independent neighbour stay unchanged?',
    'biomechanics': 'Compare a climb and a glide ending in the same pose. Does recovery follow exertion across draw rates?',
    'presence': 'Widen the disturbance and repeat a near miss. Did the actual contact boundary move?',
    'lifecycle': 'Deliver a stale claim after reuse. Check each transfer even when the final owner still agrees.',
    'sequencing': 'Reverse receiver order. Should the hit that removes cover see the breach, or only the next hit?',
    'cinematic': 'Move the score peak away from the action. Remove the approach and decline a misleading replay.',
    'witness': 'Block a sightline before comparing views. Which eligible frame explains something new without losing a manual pick?',
    'priorities': 'Crowd the frame at fixed cost. Did a warning survive long enough to change the turn?',
    'fidelity': 'Replay identical inputs across a quality change. Compare the first divergent tick and the last useful cue.',
    'crossing': 'Fix the inputs, then let the rider react to the warning. Can an early repair reverse the better route?',
}


def consequence_cases(text, selected):
    # Disambiguate neighbouring mechanisms after scope and resource selection.
    cases = list(dict.fromkeys(case for key in selected for case in CONSEQUENCE_CASES.get(key, ())))
    def prefer(first, second, signal):
        if first in cases and second in cases and re.search(signal, text, re.I):
            cases.remove(first)
            cases.insert(cases.index(second), first)
    prefer('sequencing', 'cascade', r'\b(?:hit|hits|breach|blast|damage|shield|volley)\b')
    prefer('biomechanics', 'presence', r'\b(?:effort|fatigue|tired|exhaustion|glide|recovery)\b')
    prefer('fidelity', 'priorities', r'\b(?:ticks?|physics|diverge\w*|simulation|timestep)\b')
    if 'priorities' in cases and {'structure', 'cascade'}.intersection(cases):
        cases.append('crossing')
    return cases


PATTERNS = [
    ('salvage after a failure', 'world', r'(?:collapse|breakaway|detached|fallen)\w* .{0,52}(?:salvage\w*|reuse\w*|pick up|carry|pickup|reclaim\w*)',
     'structural-dynamics-director physical-object-lifecycle-director', 'kaiju-chaos',
     'Transfer ownership at detachment only if the part has a second use.',
     'Interrupt the pickup and revisit. Can the part support the old span and the new one at once?'),
    ('failure through a network', 'world', r'(?:support|canopy|pillar|bridge|roof)\w* .{0,52}(?:outage|power grid|blackout|cascade|downstream)\w*',
     'structural-dynamics-director cascading-systems-director', 'kaiju-chaos',
     'A broken support may interrupt a connected supply. Give a nearby independent consumer a different fate.',
     'Repair the support before release. A later scheduled interruption should now have a reason to survive.'),
    ('a recorded moment', 'visual', r'(?:replay|highlight)\w* .{0,52}(?:album|photograph\w*|witness\w*|viewpoints?)',
     'cinematic-event-director witness-perspective-director editorial-intelligence-director', 'kaiju-chaos',
     'Choose an event, check what each observer could see, then spend the next frame on missing information.',
     'Hide the winning angle behind a barrier. Reject a false attribution even if the replacement looks less dramatic.'),
    ('a warning in a burst', 'performance', r'(?:particles?|effects?|sparks|debris|confetti) .{0,48}(?:warning|critical cue|landing signal)\w*',
     'simulation-fidelity-director particle-vfx-direction', 'kaiju-chaos',
     'Protect the earliest useful cue through saturation and reduce decorative work first.',
     'Hold the input fixed to check the event. Then let a runner react to the cue and compare the chosen route.'),
    ('light and travel', 'visual', r'light|shadow|graphics|visuals?|look and feel|beautiful|art direction|sunset|cinematic',
     'visual-identity illumination-systems cinematic-composition', 'rendering-study',
     'Make the dominant silhouette and the light reveal the same destination during movement.',
     'Take the less flattering approach. If the destination disappears, revise the masses before adding detail.'),
    ('air and distance', 'visual', r'fog|snow|weather|storm|atmosphere|clouds?|haze|dust|sandstorm|wind',
     'atmospheric-simulation volumetric-rendering particle-vfx-direction', 'descent',
     'Use one weather front to drive depth, airborne material and visible shelter.',
     'Fly the same line in clear air. If the wing still clips the ridge, inspect terrain and contact first.'),
    ('water and stone', 'world', r'water|waterfalls?|rivers?|channels?|waves?|coast|shore|salt|spray|lakes?',
     'hydrology-aquatic-environments-director material-history-weathering-director particle-vfx-direction', 'river-study',
     'Carry one flow direction into wet stone, reflected light and drifting spray.',
     'Compare the connected outlet with a sheltered pool. A uniform reaction breaks the illusion.'),
    ('a lived-in place', 'world', r'pedestrians?|crowds?|villages?|rooftops?|cities|districts?|market|city|inhabitants?|feel alive|living world',
     'human-activities-social-choreography-director environmental-progression material-history-director', 'return-study',
     'Let a visible change of routine reveal what the player achieved. Leave a neighbouring district untouched.',
     'Return from the other side with no banner. Check whether the change is attributable to progress or simply time.'),
    ('surface and motion', 'world', r'deserts?|tracks?|ruts?|footprints?|sand|dunes?|wake|mud|grooves?',
     'surface-memory disturbance-fields material-history-weathering-director', 'return-study',
     'Let contact leave a trace that belongs to the surface while the displaced material moves on.',
     'Leave and come back after a reload. An old highlight should vanish before an earned trace.'),
    ('flight and scale', 'world', r'fly|flying|flight|ridge|glide|altitude|mountains?|wings?|summit|peaks?',
     'scale-perspective-director environmental-discovery-traversal-director temporal-stability-director', 'flight-study',
     'Keep a distant bearing and let a nearby edge pass quickly enough to show scale.',
     'Bank away at speed. If apparent motion is only camera shake, the scale cue has failed.'),
    ('life and attention', 'wildlife', r'wildlife|birds?(?! (?:calls?|songs?|sounds?))|herds?|flocks?|animals?|fish|schools of fish|swarm',
     'animal-behaviour-director collective-intelligence-director ecological-succession-habitat-director', 'ecology-study',
     'Give a group a shared disturbance, different reaction times and a sheltered exception.',
     'Approach quietly and rapidly. A flock reacting identically to both may just be decoration.'),
    ('sound and space', 'sound', r'echo\w*|sound\w*|acoustic\w*|audio|listen\w*|hear\w*',
     'spatial-audio-engineering acoustic-propagation procedural-soundscape', 'field-studies',
     'Use occlusion and distance to let a player anticipate a source before seeing it.',
     'Match loudness and move a barrier. Check timing on a mono speaker and with sound off.'),
    ('meaning without sound', 'access', r'deaf|hard of hearing|without sound|muted|sound off|nonverbal|accessible|accessibility',
     'accessibility-director interaction-feedback-director', 'sensory-checks',
     'Keep the original event and provide an equally early visual or tactile choice.',
     'Mute before the approach. An explanation after the deadline cannot substitute for a timely cue.'),
    ('motion and delivery', 'performance', r'fps|frame rate|frame time|performance|mobile|stutter|overheat|hitch\w*|thermal',
     'adaptive-rendering-governor rendering-qualification', 'rendering-study',
     'Keep the visual identity through quality changes. Spend the saved time on the most visible passage.',
     'Replay a busy reversal on a warm target phone. Reject a speedup that loses the landing or delays input.'),
    ('scenery at speed', 'performance', r'evict\w*|stream\w*|preload\w*|tiles?|pop in|fast travel',
     'world-streaming visibility-intelligence', 'rendering-study',
     'Keep the route readable while nearby detail arrives in priority order.',
     'Reverse direction mid-load and measure the first missing surface against a resident run.'),
    ('a voluntary return', 'play', r'gameplay|fun|challenge|mastery|explor\w*|playable|rewards?|progression|races?|racing|replayability',
     'flow-director risk-reward-economy', 'sundown',
     'Offer a second line that tests a skill discovered along the first.',
     'Equalize rewards and distinguish a voluntary return from a required retry.'),
    ('learning through play', 'learning', r'tutorial|teach(?:es|ing)?|onboard\w*|learn to|first time|first run',
     'contextual-onboarding tutorial-runtime ux-research-lab', 'sensory-checks',
     'Offer help at the first safe opportunity and then remove it.',
     'Change the route. Check unassisted use and distinguish action from comprehension.'),
    ('return from a shot', 'visual', r'cutscene|cinema\w*|shot|film|montage|reveal',
     'procedural-film-director attention-and-gaze-director', 'cinematic-experience',
     'Stage the reveal in play before trying an authored camera.',
     'Skip the shot halfway and try to find the destination. Keep a continuous playable control.'),
    ('transfer a lesson', 'research', r'learn from|borrow|studying|research|studies|reference|transfer\w*|inspiration|postmortem',
     'semantic-discovery experiment-selection dialectical-analysis', 'lake-orsa',
     'Identify a relationship in the reference and change the medium while preserving the decision.',
     'Remove the most recognizable surface detail. Does the benefit transfer on a different route?'),
]

# Survey a family even if the correct result is to omit it. No pass is switched on here.
PALETTE = {
    'Shape and scale': ('geometry-intelligence', 'Can the silhouette carry the scene without texture?'),
    'Composition and camera': ('cinematic-composition', 'Keep the destination legible from the playable camera.'),
    'Light and shadow': ('illumination-systems', 'Where does light bounce, meet the ground and give way to shelter?'),
    'Material response': ('material-history-weathering-director', 'Make exposure and use visible at grazing angles.'),
    'Weather and air': ('volumetric-rendering', 'Where does distance need depth and where must the air stay clear?'),
    'Water and reflections': ('hydrology-aquatic-environments-director', 'Test the waterline and the image beyond a screen edge.'),
    'Living activity': ('human-activities-social-choreography-director', 'Give inhabitants a purpose or preserve intentional solitude.'),
    'Motion and traces': ('particle-vfx-direction', 'Tie traces to contact or wind. Preserve an unaffected patch.'),
    'Colour and optics': ('image-pipeline-architecture', 'Keep highlights and shaded materials distinct at actual exposure.'),
    'Stability and streaming': ('temporal-stability-director', 'Reverse at speed and protect edges on the lowest quality tier.'),
}


def combinations(text, domains, broad):
    result = []
    for name, domain, pattern, keys, study, principle, challenge in PATTERNS:
        match = re.search(r'\b(?:' + pattern + r')\b', text, re.I)
        fallback = broad and ((name == 'light and travel' and 'visual' in domains)
                              or (name == 'a voluntary return' and 'play' in domains))
        if match or fallback:
            result.append(dict(name=name, domain=domain, cue=match[0] if match else 'creative brief',
                               keys=keys.split(), study='references/' + study + '.md',
                               principle=principle, test=challenge))
    return result
