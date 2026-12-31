"""Propose competing experiences before costing a team. Scores are design priors only."""
import re

WEIGHTS = dict(impact=30, enjoyment=20, identity=15, reach=15, potential=10, feasibility=10)

# Match physical cues, never project IDs. Interpret these as proposals to check on location.
# Each setting supplies a sensation, a large compositional move, a different source of life
# and a lower-cost treatment that preserves the intended contrast.
PLACES = (
    (r'\b(?:coast\w*|sea|salt|ocean|beach\w*|islands?|shore\w*)\b',
     'Salt drying on skin',
     'Round a dark headland into a sweep of pale shallows. Let the offshore drop turn the water ink blue.',
     'Follow one wave across shelving rock. Foam outruns the water and a wet band holds the last light.',
     'Keep the shelf contour and a narrow moving foam line. Reduce reflection resolution.'),
    (r'\b(?:waterfalls?|rivers?|canals?|channels?|aqueducts?|water|lake\w*)\b',
     'The chill of spray after dry heat',
     'Slip from a white sunlit bank into deep shade under a bridge. Waterlight climbs the wet stone.',
     'Trace a pulse of water downstream as reeds bend and droplets drift past an otherwise still pool.',
     'Bake the cool shade and project ripples on the lower stones. Reserve spray for the outlet.'),
    (r'\b(?:dunes?|deserts?|sand|bugg(?:y|ies))\b',
     'Loose grains giving way under weight',
     'Break over a sharp crest into a basin of gold and blue shadow. Expose a winding ridge above the flat.',
     'Let each crossing cut a dark trough while low heavy grains and a high drifting veil separate in the wind.',
     'Keep the ridge silhouette and broad tracks. Thin the airborne grains.'),
    (r'\b(?:peaks?|snow\w*|glaciers?|mountains?|summit\w*|alpine)\b',
     'A breath of cold air at the edge',
     'Clear a wall of blue shade and see a tiny sunlit trail across a vast drop. Keep the far ridge still.',
     'Watch a gust strip snow off one ridge and bend exposed pines while the sheltered valley rests.',
     'Keep the depth layers and a single moving snow plume. Simplify distant trees.'),
    (r'\b(?:roofs?|rooftop\w*|towns?|cit(?:y|ies)|districts?|streets?|villages?|architecture)\b',
     'Heat held by walls after sundown',
     'Cross a hot copper skyline and drop into a blue courtyard. Leave one warm doorway visible on return.',
     'Let the evening market close in a wave. Shutters fall, lamps move indoors and the square empties.',
     'Bake broad shade and keep lit doorways at street scale. Pool distant figures.'),
    (r'\b(?:flight|fly\w*|wings?|pilots?|sail\w*|glid\w*)\b',
     'The pull of open space',
     'Pass a near ridge into a broad sweep of separated horizons. Let a single distant summit hold the bearing.',
     'Let a visible wind front travel from distant canopy to nearby grass before it passes beneath the player.',
     'Keep the near silhouette and layered horizons. Replace distant volumes with bands of haze.'),
)
DEFAULT = ('The change in air between shelter and open space',
           'Frame the first familiar destination through a tight foreground shape. Open the full depth as the player moves past it.',
           'Carry a gust across the whole approach. Let exposed surfaces react in sequence while a sheltered pocket stays still.',
           'Keep the foreground opening and one local reaction. Simplify distant motion.')


def _proposals(place, domains):
    # Each row has a different causal proposal, an observable failure and design
    # estimates on the same scale (1 limited, 5 strong) in WEIGHTS order.
    _, reveal, response, _ = place
    if 'research' in domains:
        yield ('Transfer a relationship',
               'Rebuild the reference’s strongest moment with different shapes and controls. Let players discover the same choice unaided.',
               'The benefit vanishes when the recognizable styling is removed.', (5, 4, 4, 4, 5, 3))
        yield ('Find the minimum cue',
               'Strip the reference to timing alone. Try the same anticipation and release on a different player action.',
               'Players recognize the event only after it ends.', (3, 4, 3, 5, 4, 5))
        return
    if not domains or domains & {'visual', 'world'}:
        yield ('Change the whole approach', reveal,
               'The reveal needs a staged camera or hides the next playable opening.', (5, 4, 5, 5, 4, 3))
        yield ('Give the place a rhythm', response,
               'The change reads as a repeating overlay or vanishes at ordinary speed.', (4, 4, 5, 4, 5, 4))
    if 'wildlife' in domains:
        yield ('Follow one animal through the landscape',
               'Let a group settle in shelter. On approach the nearest animal startles first, its neighbours react in a wave and distant animals continue feeding.',
               'The same group scatters at the same distance regardless of speed or cover.', (5, 5, 5, 4, 5, 3))
        yield ('Leave signs of an unseen population',
               'Connect tracks to a sheltered feeding ground. Give a returning player a chance to catch the migration itself.',
               'The animals never use the paths that their tracks imply.', (4, 5, 5, 4, 5, 3))
    if 'learning' in domains:
        yield ('Learn through a first success',
               'Place a safe, optional rehearsal on the actual route. Remove the hint at the next opportunity.',
               'The action disappears when the prompt does.', (5, 4, 4, 5, 5, 4))
        yield ('Teach through another player',
               'Show a nearby character succeeding once. Let the player try a different version at their own pace.',
               'Watching the example delays play without improving transfer.', (4, 4, 4, 4, 5, 3))
    if 'access' in domains:
        yield ('Anticipate a silent event',
               'Let the shape of the next choice change before its sound begins. Keep the timing readable when muted.',
               'The player recognizes the change only after committing.', (5, 4, 4, 5, 5, 4))
        yield ('Offer a persistent alternative',
               'Provide an optional high-contrast indicator that carries the same direction and time window.',
               'The cue obscures the object or relies on colour alone.', (5, 3, 3, 5, 4, 5))
    if 'play' in domains:
        yield ('Make mastery change the journey',
               'Turn a repeated stretch into a choice between a forgiving line and a demanding shortcut. Let players change their mind halfway.',
               'With rewards equal, players find only one route worth taking.', (5, 5, 4, 5, 5, 3))
        yield ('Give the next visit a purpose',
               'Let a successful first trip reopen a blocked passage. Return from the other side and use it without a marker.',
               'A forced retry accounts for every return.', (4, 5, 4, 3, 5, 4))
    if 'sound' in domains:
        yield ('Hear the destination first',
               'Lead with a distant working sound. Reveal its source on arrival and let it recede naturally behind the player.',
               'The source competes with a warning or becomes essential for navigation.', (5, 4, 5, 5, 4, 3))
        yield ('Hear the surface change',
               'Carry one familiar movement from a hard echoing enclosure onto a soft open surface. Preserve timing and vary the decay.',
               'The contrast disappears at matched loudness on a phone speaker.', (4, 4, 4, 5, 3, 5))
    if 'performance' in domains and not domains & {'visual', 'world', 'play', 'sound'}:
        yield ('Protect the fast turn',
               'Keep the next landing resident through a fast reversal. Stage distant detail after the turn.',
               'The warmed device still misses the same frames or the landing pops in.', (5, 5, 3, 5, 4, 3))
        yield ('Keep motion continuous',
               'Spread scenery uploads over the approach and hold the previous view until its replacement is ready.',
               'Latency increases or the stall migrates to the next approach.', (4, 4, 3, 5, 4, 4))


def _weights(weights):
    w = dict(WEIGHTS)
    if weights is not None:
        if not isinstance(weights, dict) or set(weights) - w.keys():
            raise ValueError('Use named impact weights')
        w.update(weights)
    if any(type(x) not in (float, int) or not 0 <= x <= 100 for x in w.values()) or not sum(w.values()):
        raise ValueError('Use finite weights from zero to 100 with a positive total')
    return w


def direction(question, ambition, domains, protect, feedback, *, weights=None):
    """Return a reversible recommendation. Never choose staff, execute work or verify taste."""
    if ambition not in ('repair', 'refine', 'upgrade', 'transform'):
        raise ValueError('Unknown creative ambition')
    out = dict(ambition=ambition, visions=[], council=[], sensory={}, protect=list(protect),
               feedback=list(feedback), uncertainty='Concept only. No player preference, device result or independent verdict measured.',
               lead='Stay within the requested change',
               action='Compare the requested change with the original under matched conditions.',
               reject_if='The issue remains or a protected behavior regresses.')
    w = _weights(weights)
    if ambition in ('repair', 'refine'):
        return out
    areas = set(domains)
    place = next((s[1:] for s in PLACES if re.search(s[0], question, re.I)), DEFAULT)
    rows = list(_proposals(place, areas))
    if not rows:
        out.update(lead='Clarify the creative decision',
                   action='Identify a repeated experience and a concrete consequence before choosing a treatment.')
        return out

    notes = ' '.join([question, *feedback])
    too_small = re.search(r'\b(?:too subtle|too small|barely|unnoticeable|hardly|more dramatic)\b', notes, re.I)
    for title, action, fail, ratings in rows:
        factors = dict(zip(WEIGHTS, ratings))
        score = sum(factors[k] * v for k, v in w.items()) / (5 * sum(w.values()))
        out['visions'].append(dict(title=title, action=action, reject_if=fail, factors=factors,
                                   score=round(100 * score, 2), basis='Provisional design estimate'))
    out['visions'].sort(key=lambda item: -item['score'])
    first = out['visions'][0]
    out.update(lead=first['title'], action=first['action'], reject_if=first['reject_if'], weights=w,
               scale='Reimagine the whole journey and prove one defining passage.' if ambition == 'transform'
               else 'Change one frequently experienced sequence from approach through return.',
               comparison='Replay the previous attempt beside a structurally different version. Reject another intensity adjustment.'
               if too_small else 'Compare both proposals against ordinary play with the same starting state.')
    visual = (not areas or areas & {'visual', 'world'}) and 'research' not in areas
    if visual:
        out['sensory'] = dict(sensation=place[0], fallback=place[3],
            guide='world-director/PLAYBOOK.md · Make a place the player can feel',
            taste='Choose a silhouette legible at a glance, a material recognizable in motion and a quiet area that lets the eye rest.',
            check='Show shuffled, muted approaches without naming the sensation. Ask what the air and surfaces feel like, and where the viewer would go next.')
    out['council'] = [
        dict(role='The Visionary', question='Which journey would a player describe tomorrow, and what could make the alternative stronger?'),
        dict(role='The Artist', question='What single quality belongs to this place, and which competing accent should disappear?'),
        dict(role='The Engineer', question='Which cheaper version preserves the experience on the target device without changing the protected action?'),
        dict(role='The Player', question='What would I try voluntarily on a second visit without another reward?'),
        dict(role='The Critic', question='Can an independent comparison expose this failure? ' + first['reject_if']),
    ]
    out['council_status'] = 'Prompts only. Independent review pending.'
    return out
