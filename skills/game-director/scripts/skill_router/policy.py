"""Contrastive signals for hybrid retrieval. Match a mechanism, never a named game."""
import re
from collections import defaultdict
from .bridge import index, family, CAPS, REG
from .semantic import SPACE

# High-cost boundaries. The evidence is a pair of observable concepts, not just an object.
# The same role may have multiple boundaries. A repeated mention is never another vote.
BOUNDARIES = [
 ('cascading-systems-director',r'breach|cover\b|shield|wall|pane',r'same hit|second hit|blast|damage|simultaneous|second impact'),
 ('simulation-fidelity-director',r'particle|effects?|sparks|debris|confetti',r'crowd out|priority|starv|hide|obscure|displace|warning|critical cue'),
 ('structural-dynamics-director',r'supports?\b|braces?\b|joists?|pillars?|columns?|floor slabs?|foundations?',r'redistribut|collaps|failure|load|sever|sag|buckl|lose|detach'),
 ('cascading-systems-director',r'outages?|blackouts?|power grid|failures?|faults?\b',r'spread|propagat|disconnect|cascad|recover|restor|downstream'),
 ('physical-object-lifecycle-director',r'object|props?\b|debris|fragments?|crate|pickup',r'owner|reused|recycl|duplicate|reclaim|picked up twice|transfers?'),
 ('embodied-interaction-director',r'footfalls?|footsteps?|landings?|braking|skidding|touchdown',r'weightless|pressure|disturb|wave|rippl|dust|footprint|splash|judder|impact'),
 ('cinematic-event-director',r'replays?|highlights?',r'select|automatic|peak|moment|caus|aftermath|misses|lead in|picks?'),
 ('witness-perspective-director',r'witness|photograph|street view|dashcam|exposure',r'framing|hidden|see|impact|obstruct|occlu|visibility|blocked|viewpoint|sightline'),
 ('editorial-intelligence-director',r'photos?|albums?|gallery|photographs?|contact sheet|spread',r'variety|divers|redundan|select|curat|identical|angle|duplicate|pinned'),
 ('simulation-fidelity-director',r'quality|throttl|simulation detail|level of detail|effect budget|overload',r'ticks?|diverg|timing|physics|critical cue|warning|simulation rate|starv|contact'),
 ('material-history-director',r'patch|mended|repair|replacement',r'float|join|bond|support|attach|seam'),
 ('physical-performance-director',r'fingers?\b|palms?|grip|wrist',r'slide|slip|detach|release|handoff'),
 ('observer-dynamics',r'spectator|sideline|tracking shot|spectating',r'overshoot|track|pan|lag|loses|losing'),
 ('procedural-film-director',r'montage|cutaway|sequence of shots',r'caus|chronology|revers|reorder|after|before'),
 ('asset',r'geometry|mesh|model|rig|mount|joints?',r'new|create|repair|sculpt|rework|wing|point|bone|replace|build'),
 ('environment',r'lights?|shadows?|ambience|existing sounds?',r'place|grazing|illuminate|alone|only|position|mood'),
 ('embodiment',r'channels|hands?|seat|controls|forces',r'coheren|felt|feels?|ground|heavy|timing|weight|connected'),
 ('intrinsic',r'free|voluntary|play|mastery|curiosity|different routes|linger',r'without|no quests|voluntary|optional|invitations?|experiment|checklist'),
 ('story',r'meaning|signif|narrative|discovery|story|symbol',r'earlier|past|later|choice|underst|yesterday|previous'),
 ('runtime',r'keyboard|mapping|pointer|mouse|cursor|yaw|gesture|swipe|touch|input|press|jump|pinch|steer|click|tap|finger|escape key',r'inverted|remap|lock|capture|edge|delta|cancel|double|twice|lost|ignored|stops?|rejected|drop|register|unresponsive|accept|duplicate|resume|escape|discard|consume|first tick|fails?|stuck|no longer|never|missed|doesn t|cannot|can t'),
 ('runtime',r'credit|grant|sav(e|ing)|award|debit|charge|commit|trigger|payment|stamina|reward|progress|unlock',r'once|duplicat|twice|reconnect|reload|restart|restore|again|eligib|resume|reset|repeat|twice|charged|persist'),
 ('runtime',r'pinch|spread|gesture|tap|swipe|keyboard|steer|hold|drag|button|finger',r'map|toggle|accelerat|slow|brak|warp|speed|land|launch|barrel roll|bind|trigger|input'),
 ('runtime',r'ground|terrain|cliff|floor|roof|wall|mountain|surface|landing|obstacle',r'never|hit|intersect|crash|clip|safe|clearance|skim|prevent|collid|pass through'),
 ('simulation',r'suspension|solver|rapier|contact|spring|rigid bod|force|collision|torque|wheel|chassis|tyre|tire',r'bounc|integrat|friction|step|wobbl|slide|support|sinks?|force|solver|impulse|penetrat|tunnel|drift|physic|load|grip|normal'),
 ('temporal-orchestration',r'clock|time scale|world time|day night|game time|weather|sun|storm|time of day',r'multiplier|speed|fast forward|timescale|accelerat|faster|advance|independent'),
 ('gameplay-camera',r'camera|view|framing|follow|horizon|screen|heading',r'pan|chase|behind|head(ing)?|turn|steer|recenter|recentre|follow|trail|orbit|ride|wobble|sick|bank|lags?|look ahead|snap|late|leads?|reset|faces?|damp|dizz|backward|drift'),
 ('cinematic-camera',r'camera|view|shot|skip|cutscene|orbit|flyover',r'cut|photo mode|directed|scripted|cinematic|authored|handoff|give back|spectator|control back|play resumes'),
 ('procedural-film-director',r'edit|reorder|sequence|montage|shots?|skip|generated|procedural',r'film|cinema|narrative|reveal|cutscene|cuts?|movie|sequence of shots'),
 ('optical-simulation-director',r'lens|fish ?eye|projection|field of view|fov|wide angle|zoom|optics?',r'widen|distort|wide|warp|pinch|bend|curve|zoom|spread|fisheye|edge|perspective|stretch|speed|only'),
 ('temporal-stability-director',r'crawl|sparkle|flicker|shimmer|ghost|trails?|history|smear|jitter',r'frame|moving|motion|move|pan|turn|camera|temporal|taa|blur|history|ghost'),
 ('image-pipeline-architecture',r'passes|postprocessing|post processing|pipeline|bloom|hdr|gamma|tone map',r'order|pass|washed|bright|color|colour|compos|blend|gamma|hdr|exposure|tone map'),
 ('particle-vfx-direction',r'particle|quarks|emitter|sparks|spray|dust plume',r'emit|spawn|linger|fade|follow|lifetime|trail|spray|particle|burst'),
 ('performance',r'frame|fps|android|mobile|device|phone|gpu|cpu|heat|thermal|slow|performance|timing',r'smooth|heat|sustain|cost|budget|bottleneck|overheat|hot|drops?|spike|stutter|hitch|jank|throttl|measure|slow|sluggish|chug|p95|p99|benchmark|diagnos|pacing|miss|frame time'),
 ('world-streaming',r'tile|load|terrain|chunk|resident|evict|cache|prefetch|stream|district|crossing',r'arrive|missing|pop|gap|hole|late|fast|turn|stale|blank|boundary|stall|prefetch|evict|cancel|hitch|load order|seam|priorit'),
 ('geo',r'geographic|geospatial|coordinates\b|coordinate system|elevation|real|survey|satellite|latitude|longitude|gps|dem|gis|geojson',r'height|terrain|altitude|location|data|scale|accur|map|position|landmark|coordinate|origin|align|route'),
 ('planetary-rendering',r'origin|latitude|longitude|geospatial|earth|altitude|distance|globe|projection',r'precision|curvature|drift|jitter|floating|rebase|tangent|ecef'),
 ('atmosphere',r'wind|airflow|turbulence|updraft|gust|lift|draft|thermal|weather',r'lift|gust|slope|ridge|lee|field|altitude|change direction|simulation|affect|airflow|exposure|strength|sample|physics'),
 ('environment',r'light|mood|sunset|dusk|dawn|sky|lantern|shadow|fog|night|haze|weather|colour|color',r'place|atmosphere|golden|palette|tint|light|illuminate|dusk|dawn|sunrise|sunset|mood|shade|ambient|placement'),
 ('audio',r'sound|voice|wind|audio|mix|hear|music|call|chirp|cue|whoosh|note|silence|ear|volume|howler|footstep',r'quiet|loud|mask|mix|pitch|hear|silent|fade|playback|overlap|interrupt|volume|drown|speed|mute|audib|loop|pause|cut out|soft|balance|resume|delay|restart'),
 ('acoustic-propagation',r'hear|sound|audio|echo|reverb|bell|call|footstep',r'wall|occlu|through|around|muffle|travel|reflect|stone|arriv|distance|barrier'),
 ('motion',r'pose|wings?|flap|feet|foot\b|knee|hand|arm|leg|limb|ankle|body|stride|gait',r'animate|animation|weight|slid|timing|plant|load|step|move|flex|bend|fold|landing|float|phase|rigid|stiff|contact|skate|slip|articulat|natural|grip'),
 ('embodiment',r'feel|felt|sense|coherence|coherent|agree|grounded|weight|feedback',r'tyres?|tires?|wheels?|seat|body|across|together|haptic|rumble|channels|vibrat|impact|grounded|contact|landing|force'),
 ('surface-memory',r'tire|tyre|rut|track|sand|dent|footprint|mud|surface|snow',r'tracks?|ruts?|persist|reappear|erase|fade|marks?|imprint|retain|recover'),
 ('everyday',r'villager|npc|people|neighbour|vendor|stall|shop|worker|resident|market|crowd|pedestrian|courier|town|street',r'routine|schedule|work|resume|lunch|daily|social|errand|meet|life|liv(e|ing)|alive|interact|conversation|greet|gather|lived in|everyday|activity|ordinary'),
 ('environmental-progression',r'place|district|neighborhood|city|town|street|village|neighbourhood',r'after|earned|complet|contract|lasting|progress|achiev|repair|celebrate|unlock'),
 ('progression',r'earn|reward|pay|coin|money|profit|unlock|upgrade|permanent|ability|skill|income|price|cost|progress|payout|spend|levell?ing',r'balanc|tree|permanent|earn|payout|idle|price|cost|tier|grind|reward|perks?|improve|worth|bonus|benefit|investment|rate|economy|better|incentive|level|power'),
 ('risk-reward-economy',r'bonus|reward|worth|pay|price|earn|gain|loss|stake|coins?',r'risk|shortcut|danger|gamble|safe|bank|chance'),
 ('encounter',r'demands?|race|rival|combat|ambush|enemy|opponent|difficul|attacks?|pressure|danger|threat|wave',r'spawn|catch|fair|hard|easy|harder|tune|lead|timing|difficulty|race|compete|cooldown|pace|challenge|intensity|recovery|interval|chance|difficulty|spike|difficulty'),
 ('intrinsic',r'free|voluntar|return|revisit|linger|want to|fun|boring|mastery|explor|curious|wander|engag|enjoy|playful|interesting|enough|repeat',r'without|no |absence|why|voluntar|optional|choose|own|reason|come back|again|reward|mission|quest|points|score|free|motivat'),
 ('replay',r'replay|trace|recorded|seed|determin|history|repeatable|same input|regression|harness|test suite|playback',r'check|verify|test|differ|drift|first|diverg|break|run|same|identical|mismatch|reproduc|locate|compar|prove|assert|isolate|repeat|determin|regression'),
 ('critique',r'screenshot|capture|build|concept art|gameplay|frames?\b|footage|visual',r'audit|delivered|independent|compare|review|gap|shortfall|fall short|defect|matched|critique|judge|verdict|discrepanc'),
 ('ux-research-lab',r'participant|players?|people|novice|newcomer|human|user|beginners?|testers?',r'study|measure|prove|experiment|survey|control group|how (?:would|do|can) we (?:know|test|tell)|blind test|playtest'),
 ('tutorial-runtime',r'tutorial|lesson|onboarding|prompt|hint|demonstration',r'reset|resume|flag|reload|persist|commit|accepted|count|save|interruption|restart'),
 ('adaptive-tutorial-director',r'lesson|tutorial|hint|guidance|demonstration|help|teach|prompt|onboard|instruction|learn',r'again|novice|first|nudge|fade|stop|repeat|second|master|depend|unaided|adapt|know|need|on their own|later|without help'),
 ('contextual-onboarding',r'teach|learn|instruct|tutorial|onboard|hint|introduce|discover|show|explain',r'unobtrusive|subtle|gesture|pilots?|players?|without|intrus|in game|how to|beginner|interrupt|control|prompt|naturally'),
 ('mobile-ergonomics-director',r'touch|phone|tap|hand|mobile|thumb|reach|grip|target',r'thumb|reach|cover|hit|awkward|grip|landscape|portrait|accidental|one hand|finger|rotation'),
 ('localization-director',r'farsi|persian|rtl|arabic|right to left|bidi|translation',r'text|order|numeral|label|ui|display|word|direction|shap|mixed|digit|number|read|font|mirror|align|english|punctuation'),
 ('interface',r'ui|hud|panel|menu|button|label|icon|text|instruments?|tooltip|overlay|prompt|option',r'size|font|read|cover|find|confus|where|glass|hidden|layout|small|subtle|inconspicuous|clear|screen|native|contrast|display|overlap|block|style|visible|obscur|add|tap'),
 ('interaction-feedback-director',r'accepted|valid|register|confirm|submit|successful',r'no response|tell|feedback|cue|indicat|missing|acknowledg|unclear|know|looks|mislead'),
 ('accessibility-director',r'color|colour|vision|motion|audio|controls|accessible|muted|assist|channel|deaf|screen',r'blind|low vision|alternative|reduced|reduce motion|accessib|cannot hear|sound off|captions?|subtitles?|reader|muted|equivalent'),
 ('bake',r'uv|texture|mesh|seam|bake|albedo|paint',r'project|bake|painted|atlas|bleed|padding|photo'),
 ('gpu',r'instance|population|thousands?|gpu|compute|webgpu|copies|many|hundreds?',r'buffer|batch|dispatch|draw call|execution|scale|efficient|instances?|instance|compute|workgroup|parallel|variants?'),
 ('splat',r'gaussian|captured|scan|point cloud|splat',r'holes?|orbit|mesh|splat|parallax|fallback|composit|coverage'),
]
RULES = [(k,re.compile(r'\b(?:'+a+')'),re.compile(r'\b(?:'+b+')')) for k,a,b in BOUNDARIES]

def contrasts(text):
    s = index.words(text)
    ruled = {}
    for k,a,b in RULES:
        # A lone word matching both patterns is not two independent facts.
        left,right = list(a.finditer(s)), list(b.finditer(s))
        hits = [(x,y) for x in left for y in right if x.end()<=y.start() or y.end()<=x.start()]
        if hits:
            x,y = min(hits,key=lambda pair:abs(pair[0].start()-pair[1].start()))
            if abs(x.start()-y.start()) <= 110:
                ruled[k] = x.group()+' + '+y.group()
    return ruled

def rank(text, method, veto=()):
    semantic = SPACE.query(text)
    stock, signals = {}, {}
    if method=='hybrid':
        signals = contrasts(text)
        for key, val, reason in index.hits(text):
            if val > stock.get(key,(0,''))[0]:
                stock[key] = (val,reason)
    by_family = defaultdict(list)
    for k in sorted(semantic.keys() | stock.keys() | signals.keys()):
        fam = family(k)
        if fam in veto or k in veto:
            continue
        value = semantic.get(k,dict(score=0,mass=0,terms=[],cosine=0))
        base, cue = stock.get(k,(0,''))
        score = value['score']
        if method=='hybrid':
            score = .73*score + (.46 if k in signals else 0) + min(.58,base*.05)
            if base>0 and len(cue.split())==1 and k not in signals and k not in CAPS:
                score -= .065
        if method=='hybrid' and k=='critique' and k in signals and re.search(r'(?:actual|delivered|compare|against|matched|fall short|gap|review)',text,re.I):
            score+=.24
        by_family[fam].append(dict(key=k, family=fam, score=round(score,5),
                                   term_mass=value['mass'], concepts=value['terms'],
                                   semantic=value['score'], cue=cue, relation=signals.get(k,'')))
    order = []
    for fam, items in by_family.items():
        items.sort(key=lambda r:(-r['score'],r['key']))
        top = items[0].copy()
        # Corroboration in the same family, never a second specialist.
        if len(items)>1:
            top['score'] = round(top['score'] + .105*items[1]['score'],5)
        # Prefer a specific justified guide. A weak generic match should cost no extra read.
        specifics = [x for x in items if x['key'] in CAPS and x['score']>=.74*items[0]['score']
                     and (x['relation'] or x['term_mass']>=5.3 or len(x['cue'].split())>=2)]
        if specifics:
            top = dict(specifics[0], score=top['score'])
        elif top['key'] in CAPS and not (top['cue'] or top['relation'] or top['term_mass']>=4.3):
            top['matched_profile'] = top['key']
            top['key'] = fam
        order.append(top)
    return sorted(order,key=lambda r:(-r['score'],r['key']))

# A separate deliverable needs an action or explicit separation. A causal comparison between
# explanations is one question. Separate support by distinct input clauses, never vote count.
ACTION = re.compile(r'\b(?:add|separately|also|design|adjust|create|choose|change|make|fix|implement|build|redesign|profile|measure|verify|test|review|investigate|diagnose|raise|improve|set|tune|rebalance|recover|repair|give|teach|introduce|reduce|play|allow|restore|provide|move|replace|prevent|remove|ensure|persist|decide|bring|correct|report|prove|rework|increase|map|evaluate|plan|want|need|independent|show|explain|define|render|specify|coordinate|reproduce|test|place)\b',re.I)
def sufficient(r,method):
    if not r:
        return False
    v = r[0]
    if v['relation'] or (v['cue'] and v['score']>=.38) or (v['score']>=.45 and v['term_mass']>=1.7 and (len(r)==1 or r[1]['score']<v['score']*.65)):
        return True
    # A diffuse cosine from many nearby documents is not evidence of a decision.
    if len(r)>1 and v['score']<.42 and v['score']-r[1]['score']<.04:
        return False
    return (v['term_mass']>=2.9 and v['score']>=(.34 if method=='semantic' else .26))

def propose(parts, method, veto=()):
    joint = rank(' . '.join(parts),method,veto)
    votes = []
    if sufficient(joint, method):
        votes.append(dict(joint[0],clause=' | '.join(parts),reason='strongest supported decision'))
    both = any(re.search(r'\b(?:both|independently|separately)\b',x,re.I) for x in parts)
    if len(parts)>1:
        for text in parts:
            rr = rank(text,method,veto)
            if not sufficient(rr,method):
                continue
            leader = rr[0]
            if votes and leader['family']==votes[0]['family']:
                if leader['score']>=votes[0]['score']*.80:
                    votes[0]['clause']=text
                continue
            if not votes or ((both or ACTION.search(text)) and leader['score']>=.42 and
                             (both or leader['term_mass']>=4.5 or leader['relation'] or
                              re.match(r'(?:add|fix|make|change|improve|raise|build|teach|adjust|redesign|rework|profile|ensure|define|render|play|reproduce|verify|test|repair|introduce|design|provide)\b',text,re.I)) and
                             (len(rr)<2 or leader['score']>rr[1]['score']*1.12)):
                if not any(r['family']==leader['family'] for r in votes):
                    votes.append(dict(leader,clause=text,reason='separately requested decision'))
    if len(votes)>1 and ' | ' in votes[0]['clause']:
        # A single explanatory or protected clause cannot create a new assignment.
        votes=[votes[0]]+[r for r in votes[1:] if any(
            t!=r['clause'] and (rr:=rank(t,method,veto)) and rr[0]['family']==votes[0]['family']
            and sufficient(rr,method) for t in parts)]
    # Enumerated deliverables must have their own evidence even in isolation.
    # Never expand a list of incidental objects from an analysis question.
    for text in parts:
        if not re.search(r'\b(?:design|create|coordinate|plan|rework|implement|build|add|both)\b',text,re.I):
            continue
        if re.search(r'\b(?:or|whether|diagnose|between|only|without|preserv|already|instead of|across)\b',text,re.I):
            continue
        pieces = [s.strip() for s in re.split(r', |\s+and (?:a |the )?',text) if s.strip()]
        if not 2<=len(pieces)<=6 or not re.search(r'\band\b',text,re.I):
            continue
        members=[]
        for piece in pieces:
            if len(piece.split())>10:
                continue
            rr=rank(re.sub(r'^.*?\b(?:with|including|coordinate|design)\s+','',piece,flags=re.I),method,veto)
            if not rr or not sufficient(rr,method):
                continue
            r=rr[0]
            if r['score']>=.44 and (len(rr)==1 or r['score']>rr[1]['score']*1.25) and (
                r['term_mass']>=2.65 or r['relation'] or r['cue'] and len(piece.split())<=4):
                members.append(dict(r,clause=piece,reason='distinct enumerated deliverable'))
        if len({m['family'] for m in members})>=2:
            if len(parts)==1 and not any(v['relation'] for v in votes):
                votes=[]
            for r in members:
                if not any(v['family']==r['family'] for v in votes):
                    votes.append(r)
    return votes,joint[:5]

def minimize(votes, method, veto=()):
    """Solve a small cover over supported obligations, not every mention in the text.

    Only a near-tied alternative already required elsewhere can cover two requests.
    Never hide an explicit relation behind a generic neighbor. Beyond eight clauses
    retain all distinct duties and ask for an explicit split instead of a long search.
    """
    from itertools import combinations
    from .bridge import planner, cost
    if not 1 < len(votes) <= 8:
        return votes
    covers = []
    owners = [x['family'] for x in votes]
    for v in votes:
        candidates = {v['family']}
        if not v['relation']:
            order = rank(v['clause'],method,veto)
            if order:
                candidates.update(x['family'] for x in order if x['family'] in owners and
                                  x['score']>=.90*order[0]['score'] and x['term_mass']>=5.1 and
                                  x['key'] not in CAPS and sufficient([x],method))
        covers.append(candidates)
    best = None
    for n in range(1,len(votes)+1):
        for group in combinations(votes,n):
            kept={v['family'] for v in group}
            if not all(kept.intersection(c) for c in covers):
                continue
            plan=planner.plan([v['key'] for v in group],mode='audit')
            objective=(len(plan['assignments']),cost(plan['required_resources']),
                       -sum(v['score'] for v in group),tuple(sorted(kept)))
            if best is None or objective<best[0]:
                best=objective,group
        if best and n>=best[0][0]:
            break
    selected=[dict(v,covers=[v['clause']]) for v in best[1]]
    for decision,can in zip(votes,covers):
        if decision['family'] not in best[0][3]:
            next(v for v in selected if v['family'] in can)['covers'].append(decision['clause'])
    return selected
