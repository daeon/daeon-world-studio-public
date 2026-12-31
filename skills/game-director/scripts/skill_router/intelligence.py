"""Full Studio Intelligence. A survey is neither an assignment nor a review."""
import re
from collections import Counter
from .bridge import CAT, CAPS, REG, ROOT, DIRECTOR, native, index, adaptive, planner, require, cost
from .direction import direction
from .guard import guarded
from .iteration import iterate
from .knowledge import TRIALS, PALETTE, combinations, consequence_cases
from .scope import clauses
from .semantic import SPACE

AMBITIONS = ('repair', 'refine', 'upgrade', 'transform')
LABS = {'visual': ['visual', 'perception'], 'world': ['world', 'motion'], 'play': ['gameplay'],
        'sound': ['acoustic'], 'performance': ['performance'], 'research': ['experimental'], 'learning': ['gameplay'], 'access': ['perception'], 'wildlife': ['world', 'motion']}
METHODS = {
    'semantic-discovery': 'Transfer an unfamiliar relationship',
    'expertise-ranking': 'Separate the owner from the strongest rival',
    'dynamic-routing': 'Revisit ownership with new evidence',
    'adaptive-depth': 'Fit the investigation to the risk',
    'context-management': 'Deduplicate readings and enforce limits',
    'analysis-synthesis': 'Combine compatible lessons into one decision',
    'blind-spot-detection': 'Check an omitted route or audience',
    'dialectical-analysis': 'Test a contrary reading',
    'experiment-selection': 'Choose a comparison that can reverse the choice',
    'routing-evaluation': 'Audit omissions and unsupported assignments',
}


def unique(items):
    return list(dict.fromkeys(items))


def has(pattern, text):
    return bool(re.search(r'\b(?:' + pattern + r')\b', text, re.I))


def non_design(text):
    """Respond to the operation before considering the subject matter of an edit."""
    if has(r'also (?:test|fix|build|implement|redesign|change|improve)|independently|separately', text):
        return None
    if has(r'word count|count (?:the )?(?:number of |how many )?words|bulleted (?:list|inventory)|'
           r'bullet points|date format|format (?:the )?(?:citations|bibliography)|alphabetical (?:list|order)|'
           r'proofread|correct the spelling|sort (?:these|the) (?:titles|names|files)|reformat', text):
        return 'direct', 'Apply the requested text or formatting change. Preserve supplied content outside it.'
    if (has(r'draft (?:a |an )?(?:short |brief )?(?:email|message|request)|ask (?:the |an )?(?:author|client|designer)', text)
            and has(r'missing|enough detail|clarif\w*|more information|supply|provide|which|whether', text)):
        return 'inspect', 'Request the missing context before treating the described example as a design task.'
    return None


def ambition_for(text, previous):
    if has(r'fix|debug|repair|broken|regression|crash\w*|typo|rename|diagnose|why', text):
        return 'repair'
    if has(r'polish|refine|tweak|minor|slightly|small adjustment|just|only', text):
        return 'refine'
    if has(r'transform|dramatic\w*|overhaul|reimagine|breathtaking|exquisit\w*|too subtle|completely|use everything', text):
        return 'transform'
    if has(r'skill tree|spend|price|payout|costs?|investment|currency|token price|buying', text) and not has(r'redesign|overhaul|improve', text):
        return 'refine'
    if has(r'upgrade|improve|redesign|revamp|rethink|rework|rebuild|beautiful|give .{0,50}(?:look|identity|character)|'
           r'borrow|teach(?:es|ing)?|immersive|feel alive|more fun|look and feel|'
           r'what (?:else )?(?:should|shall|can|could|would) (?:we|you) (?:do|change|learn)|make .{0,55}feel|learn from|'
           r'graphics and look|creative direction|make .{0,40}better|analy[sz]e .{0,35}(game|world)', text):
        return 'transform' if has(r'too subtle|barely|unnoticeable', ' '.join(previous)) else 'upgrade'
    return 'refine'


def survey(text, base, broad, domains, exhaustive):
    """Score each indexed subject and separately evaluate every analysis method."""
    vectors = SPACE.query(text)
    lexical = {}
    for key, score, signal in index.hits(text):
        if score > lexical.get(key, (0, ''))[0]:
            lexical[key] = score, signal
    methods = {
        'semantic-discovery': 'research' in domains or not base['selection'],
        'expertise-ranking': len(vectors) > 1,
        'dynamic-routing': bool(base['observations']),
        'adaptive-depth': True, 'context-management': True,
        'analysis-synthesis': broad or len(base['selection']) > 1,
        'blind-spot-detection': broad or base['mode'] == 'adversarial',
        'dialectical-analysis': bool(base['conflicts']) or base['mode'] == 'adversarial',
        'experiment-selection': broad or base['status'] == 'compare',
        'routing-evaluation': exhaustive or has(r'router|routing|skill selection', text),
    }
    require(methods.keys() == METHODS.keys() == index.METHODS, 'analysis method inventory drift')
    rows = {}
    for rid, info in CAT['resources'].items():
        key = native.BY_ID.get(rid, rid)
        strength, hit = lexical.get(key, (0, ''))
        vector = vectors.get(key, {})
        score = vector.get('score', 0) + strength / 12
        signal = hit or ', '.join(vector.get('terms', [])[:3])
        if key in methods:
            score = int(methods[key])
            signal = METHODS[key] if score else ''
        if key == DIRECTOR:
            score = int(broad or len(base['selection']) != 1)
            signal = 'Coordinate the brief' if score else ''
        rows[key] = dict(resource=rid, studio=info['studio'], score=round(score, 4),
                         signal=signal, state='reserve', reason='No additional supported duty')
    require(set(rows) == set(CAPS) | set(REG) | {DIRECTOR}, 'incomplete catalog')
    return rows


def load_once(resources, studies, limit, exhaustive, detailed):
    """Open unique package resources. Never count a proposed read as a completed one."""
    files = {r['path']: r['id'] for r in resources}
    for item in studies:
        files['game-director/' + item] = item
    if exhaustive:
        for rid, resource in CAT['resources'].items():
            files.setdefault(resource['path'], rid)
    opened, missing, deferred, extracts = [], [], [], {}
    total = 0
    for path, ident in files.items():
        p = ROOT.parent / path
        try:
            if limit is not None and total + p.stat().st_size > limit:
                deferred.append(ident)
                continue
            raw = p.read_bytes()
            body = raw.decode('utf8')
            require(body.strip(), 'empty guide ' + path)
        except (OSError, UnicodeError):
            missing.append(ident)
            continue
        total += len(raw)
        opened.append(ident)
        if detailed:
            extracts[ident] = next((line[:300] for line in body.splitlines()
                                    if len(line) > 55 and line[0].isalpha() and ': ' not in line[:14]), '')
    return dict(opened=opened, bytes=total, unavailable=missing, deferred=deferred, extracts=extracts)


def assemble(brief, *, record=None, project=None, ambition=None, max_team=None,
             utilization=False, exhaustive=False, weights=None):
    """Pure local analysis with no automatic dispatch, API, hidden project state or writes."""
    require(ambition is None or ambition in AMBITIONS, 'unknown ambition')
    require(isinstance(brief, dict), 'expected a brief')
    if 'only' in brief:
        for key in adaptive.strings(brief['only'], 'only'):
            native.resolve(key)
    journal = iterate(record)
    if project and journal['project']:
        require(project == journal['project'], 'project and record differ')
    protected = adaptive.strings(brief.get('protect', []), 'protect')
    brief = dict(brief, protect=unique(protected + journal['protect']))
    require(adaptive.text(brief.get('question')), 'missing question')
    original = brief['question']
    clean = re.sub(r'\b(?:analysis only|analyse only|analyze only|read.only|no implementation|without implementing changes)\b',
                   ' ', original, flags=re.I).strip(' .,;:')
    clean = re.sub(r'\s+(?=(?:without|avoid|do not|no changes to)\s+)', '; ', clean, flags=re.I)
    clean = re.sub(r'(?i)(^|[.;])\s*(?:avoid|without)\s+(?!sound\b)(?=[a-z]+ing\b)', r'\1 do not ', clean)
    brief['question'] = clean or original
    base = guarded(brief, project=project, max_team=max_team)
    q, state, scope = base['question'], base['status'], base['scope']
    parts, _ = clauses(q)
    requested = ' . '.join(parts)
    base['protect'] = [re.sub(r'^do not (\w+ing) ', r'without \1 ', re.sub(r'\s+and$', '', v))
                       for v in base['protect']]
    requested = re.sub(r'\buse (?:everything|all (?:its |your )?(?:skills|capabilities))\b', '', requested, flags=re.I).strip(' .,;:')
    exhaustive = exhaustive or has(r'use everything|use all (?:its |your )?(?:skills|capabilities)', q)
    full_detail = utilization or exhaustive
    locked = scope != 'automatic' or bool(brief.get('observations'))
    clerical = None if locked else non_design(requested)
    if clerical:
        state, base['action'] = clerical
        base['guard']['decision'] = state
    blocked = state in ('reconcile', 'budget', 'direct', 'disambiguate', 'unknown', 'triage')
    tier = ambition or ambition_for(requested, journal['feedback'])
    quick = brief.get('mode', 'auto').lower() == 'quick' or has(r'quick|briefly|sanity check', requested)
    broad = tier in ('transform', 'upgrade') and not (blocked or locked or quick)
    if base['guard']['decision'] == 'inspect' or not requested:
        broad = False
    if exhaustive and requested and base['guard']['decision'] != 'inspect' and not (quick or blocked or locked) and not ambition and tier == 'refine' and not has(r'only|minor|polish|refine', requested):
        broad, tier = True, 'upgrade'
    if quick or blocked or locked or not broad:
        tier = tier if tier in ('repair', 'refine') else 'refine'
    primary = list(base['selection']) if not blocked else []
    mode = base['mode']
    if broad and mode == 'quick' and brief.get('mode', 'auto').lower() == 'auto':
        mode = 'exploratory'
    goal = (journal['goal'] or '') if broad else ''
    context = ' '.join([requested, goal, *(e['text'] for e in base['observations'])])
    visual = has(r'graphics|graphical|visuals?|art direction|look and feel|beautiful\w*|scenery|landscapes?|streets?|districts?|'
                 r'deserts?|mountains?|forests?|towns?|cities|canals?|ocean|coast|rivers?|valleys?|immersive|atmosphere|worlds?|feel alive|lighting|breathtaking|tangible', requested)
    local_ui = has(r'graphics (?:menu|settings?|options?|card)|hud|interface|menus?|typography|icons?', requested)
    if local_ui and not has(r'worlds?|scenery|landscape', requested):
        broad = False
        tier = 'refine' if tier != 'repair' else tier
        mode = base['mode']
    domains = ['visual'] if visual and broad else []
    if broad and has(r'game|gameplay|fun|experience|exploration|playable', requested) and not visual:
        domains += ['play', 'visual'] if not has(r'audio|sound|performance|research|learn', requested) else []
    matched = combinations(context, domains, broad)
    domains = unique(domains + [r['domain'] for r in matched])
    if broad and not domains and has(r'game|play|mechanic|fun|challenge', requested):
        domains = ['play']
        matched = combinations(context, domains, broad)
    if broad and has(r'fps|frame rate|mobile', ' '.join(base['protect'])) and 'performance' not in domains:
        domains.append('performance')
        matched.extend(x for x in combinations('mobile', [], False) if x['domain'] == 'performance')
    if broad and not domains:
        broad, tier = False, 'refine'
    creative = direction(' '.join([requested, goal]), tier, domains, base['protect'], journal['feedback'], weights=weights)
    rows = survey(context, base, broad, domains, exhaustive)
    limit = brief.get('max_bytes')
    rejected = {v['key'] for v in base['excluded']}
    selected, deferred = [], list(base['context']['deferred'])
    plan = None

    def include(keys, why):
        nonlocal plan
        keys = unique(keys)
        if not keys or any(k in rejected or index.family(k) in rejected for k in keys):
            return False
        proposal = planner.plan(unique(selected + keys), mode='audit', project=project)
        size = cost(proposal['required_resources'])
        width = len(proposal['assignments'])
        if (limit is not None and size > limit) or (max_team is not None and width > max_team):
            deferred.append(dict(keys=keys, required_bytes=size, required_team=width))
            for k in keys:
                if k not in selected:
                    rows[k].update(state='deferred', reason='Complete dependencies exceed budget')
            return False
        for k in keys:
            if k not in selected:
                selected.append(k)
                rows[k].update(state='selected', reason=why)
        plan = proposal
        return True

    if not (locked or blocked or broad) and has(r'quality|samples?|resolution|detail|shadows?', requested) and has(r'thresholds?|hysteresis|oscillat\w*|adaptive|restore quality', requested) and has(r'budget|frame|gpu|quality|performance', requested):
        primary = ['adaptive-rendering-governor']
        base['action'] = 'Compare sustained frame pressure and recovery with distinct thresholds, a cooldown and a fixed manual setting.'
    if broad and not has(r'progression|price|economy|unlock|reward|cost|currency|payout', requested):
        primary = [k for k in primary if index.family(k) != 'progression']
    if not locked and not blocked and not quick and 'access' in domains and 'sound' in domains and has(r'compose|add|create|mix|design|give', requested):
        primary = ['audio','accessibility-director']
        base['action'] = 'Design the audible warning and an equally early silent cue. Check the same decision window with and without sound.'
    if broad and 'visual' in domains and 'research' not in domains:
        if not has(r'interface|hud|menu|ui|overlay|buttons?|tutorial|accessib\w*', requested):
            primary = [k for k in primary if index.family(k) != 'interface']
        primary = unique(['world'] + [k for k in primary if k != 'performance'])
    elif broad and not primary:
        primary = [{'play':'intrinsic', 'sound':'audio', 'performance':'performance',
                    'research':'semantic-discovery', 'world':'world', 'learning':'contextual-onboarding', 'access':'accessibility-director'}.get(domains[0], 'world')]
    if state == 'triage':
        primary = list(base['selection'])
    if not requested and not locked and not blocked:
        primary, state = [], 'inspect'
    if primary and not include(primary, 'Requested scope' if locked else 'Primary decision'):
        state, blocked = 'budget', True
    if locked and not blocked and base['plan']:
        plan = base['plan']
    if not blocked and not locked and not quick:
        # Several complementary guides may belong to one owner. Use the full
        # survey rather than the winning family label to recover strong matches.
        for key in sorted(CAPS, key=lambda k: (-rows[k]['score'], k)):
            if (primary and index.family(key) in {index.family(v) for v in primary}
                    and key not in index.METHODS and key not in selected
                    and rows[key]['score'] >= .55 and len(rows[key]['signal'].split()) > 1):
                include([key], rows[key]['signal'])
        for item in matched:
            # Combine complementary guides without activating every matching role.
            # A focused brief may refine an existing owner or require accessible feedback.
            group = item['keys']
            if not broad:
                group = [k for k in group if index.family(k) in {index.family(v) for v in primary}
                         and rows[k]['score'] >= .45]
                if item['name'] == 'meaning without sound' and has(r'deaf|accessib\w*|hard of hearing', requested):
                    group = ['accessibility-director']
            if group:
                include(group, item['principle'])
        if broad:
            # Only add specific corroborated guidance. No one-guide-per-owner cap.
            for key in sorted(CAPS, key=lambda k: (-rows[k]['score'], k)):
                if key not in index.METHODS and rows[key]['score'] >= 1 and key not in selected:
                    include([key], rows[key]['signal'])
    if state == 'inspect' and selected:
        state = 'compare'
    resources = plan['required_resources'] if plan else []
    ids = {r['id'] for r in resources}
    for row in rows.values():
        if row['resource'] in ids and row['state'] != 'selected':
            row.update(state='prerequisite', reason='Required by the outcome planner')
    for k in rejected:
        rows[k].update(state='excluded', reason='Contrary observation')
    combined = [item for item in matched if set(item['keys']) <= ids]
    studies = unique(item['study'] for item in combined)
    experiments = []
    if not (blocked or locked or quick):
        experiments = consequence_cases(requested, selected)
        if experiments or ('research' in domains and has(r'kaiju\s+chaos', requested)):
            studies = unique(studies + ['references/kaiju-chaos.md'])
    # Broad reading is opt-in. Explicit scope, retractions and hard stops always prevail.
    opened = load_once(resources, studies, limit, exhaustive and not (blocked or locked), full_detail)
    unavailable = set(opened['unavailable']) | set(opened['deferred'])
    if unavailable & ids:
        state = 'incomplete'
    for item in combined:
        item['source_status'] = 'opened' if item['study'] in opened['opened'] else 'unavailable'
    synthesis = []
    if len(combined) > 1:
        anchor = combined[0]
        for complement in combined[1:]:
            synthesis.append(dict(
                pair=[anchor['name'], complement['name']],
                treatment=anchor['principle'] + ' ' + complement['principle'],
                isolate='Compare the original, each treatment alone and both together on the same route.',
                reject_if=[anchor['test'], complement['test']],
                sources=[anchor['study'], complement['study']]))
    if broad and creative['sensory'] and not blocked:
        creative['palette'] = [dict(family=name, guide=k, check=check, proposed=k in ids)
                               for name, (k, check) in PALETTE.items()]
    if blocked or state == 'incomplete':
        creative = None
        if state == 'budget':
            action = 'Narrow scope or increase the budget. Keep the complete first decision together.'
        elif state == 'incomplete':
            action = 'Restore missing prerequisites before relying on this plan.'
        else:
            action = base['action']
    elif not locked and (journal['decision'] in ('stop','recheck','handoff') or
                         (broad and journal['decision'] == 'revise')):
        action, state = journal['next'], journal['decision']
    elif not requested and not locked:
        action = 'Inspect the project and identify a concrete outcome before assigning work.'
    elif broad and creative['visions']:
        action = creative['action']
    else:
        action = base['action']
    by_studio = {}
    for sid, studio in CAT['studios'].items():
        local = [r for r in rows.values() if r['studio'] == sid]
        by_studio[sid] = dict(title=studio['title'], surveyed=len(local),
                              proposed=sum(r['resource'] in ids for r in local),
                              opened=sum(r['resource'] in opened['opened'] for r in local))
    usage = dict(studios=by_studio, roles_surveyed=len(CAT['roles']), capabilities_surveyed=len(CAPS),
                 states=dict(Counter(r['state'] for r in rows.values())), proposed=len(ids),
                 guide_files_opened=len(set(opened['opened']) & CAT['resources'].keys()),
                 studies_opened=[s for s in studies if s in opened['opened']],
                 bytes_opened=opened['bytes'], unavailable=opened['unavailable'],
                 reading_deferred=opened['deferred'], deferred=deferred, applied=None, verified=None,
                 measurement='Local file bytes. Host use, application, independent review and billing are unobserved.')
    if full_detail:
        usage.update(survey=rows, reading=opened['extracts'])
    review = (plan or {}).get('review', base['review']).copy()
    review['excluded_authors'] = sorted(set(review.get('excluded_authors', [])) |
                                        set(journal['review'].get('excluded_authors', [])))
    review['required'] = 'Use independent claim-specific receipts for this build. Council prompts never count.'
    labs = unique(v for d in domains for v in LABS.get(d, []))
    if broad:
        labs = unique(labs + ['experimental', 'judgment'])
    if blocked or locked:
        labs = []
    lab_plan = dict(proposed=labs, executed=[], command='studio-lab')
    if experiments:
        lab_plan['consequences'] = dict(proposed=experiments, executed=[], command='consequence-lab',
                                       questions={key: TRIALS[key] for key in experiments})
        if state == 'compare' and len(selected) == 1 and selected[0] in (
                'cascading-systems-director', 'embodied-interaction-director', 'simulation-fidelity-director'):
            action = TRIALS[experiments[0]]
    assignments = (plan or {}).get('assignments', {})
    team = unique([index.family(k) for k in selected if index.family(k) in assignments] + list(assignments))
    return dict(director='Full Studio Intelligence', question=original, mode=mode, ambition=tier,
                status=state, selection=selected, scope=scope, owners=unique(map(native.resolve, selected)),
                team=team, decision=action, protect=base['protect'],
                creativity=creative, combinations=combined, synthesis=synthesis, project=journal, review=review, writes={},
                utilization=usage, labs=lab_plan,
                context=dict(bytes=cost(resources), guides=list(r['id'] for r in resources), max_bytes=limit),
                timeline=base['timeline'], timeline_scope='Initial routing before studio synthesis',
                conflicts=base['conflicts'], excluded=base['excluded'], evidence=base['observations'],
                rationale={k:rows[k]['reason'] for k in selected},
                limits='Advisory. No project edits, agent dispatch, billing or release authority.',
                **({'plan':plan} if full_detail else {}))
