"""Pure request → reversible recommendation; no code execution or release operations."""
from .bridge import (baseline, adaptive, index, family, REG, DIRECTOR, canonical,
                     native, CAPS, cost, require, planner, CAT)
from .policy import propose, minimize, sufficient
from .scope import clauses, selectors, EDITORIAL, world_upgrade
from .trials import trial, schema_brief
from collections import defaultdict

METHODS = ('deterministic','semantic','hybrid')
MESSAGES = {
 'inspect':'Find one observable consequence in the supplied material before choosing a specialist.',
 'direct':'Handle the wording or factual request directly.',
 'budget':'The complete bundle exceeds the limit. Split the task explicitly or raise the limit.',
 'disambiguate':'Choose a continuous play camera, an authored shot or an explicit handoff.',
 'reconcile':'Match the build, inputs and disputed event before resuming a comparison.',
 'triage':'Name a concrete decision before moving from analysis to delivery.',
 'unknown':'Resolve the unknown selector. No implicit substitution.',
}
def unique(items):
    return list(dict.fromkeys(items))

def evidence(active, fixed):
    """Supersession is applied by normalize_events. Repetition is not independent support."""
    yes, no = defaultdict(list), defaultdict(list)
    sources = {}
    for e in active:
        for k in e['against']:
            no[k].append(e['id'])
        for k in e['supports']:
            yes[k].append(e['id'])
        sources[e['id']]=e
    disputes = []
    for k in unique([*yes,*fixed]):
        ids = unique(no.get(k,[])+no.get(family(k),[]))
        if ids:
            disputes.append(dict(key=k,supports=yes.get(k,[]),against=ids,pinned=k in fixed))
    return yes, no, disputes, sources

def scope_votes(parts, question, fixed, active, method, yes, no, sources):
    if fixed:
        return [dict(key=k,reason='explicit scope',clause=question) for k in fixed], []
    if method=='deterministic':
        raise AssertionError('the deterministic path uses the unmodified advisor')
    votes, options = propose(parts,method,no)
    # Keep the narrowest supported reading for each family. A hypothesis in a report
    # can nominate a check, but a report alone cannot displace a live assignment.
    credible = [k for k in yes if any(sources[i]['level']!='report' for i in yes[k])]
    if credible:
        by_owner={}
        for key in credible:
            if family(key) not in by_owner or key in CAPS:
                by_owner[family(key)]=key
        signed=[dict(key=k,reason='explicit discriminating observation',source_ids=yes[k],
                     clause=sources[yes[k][0]]['text']) for k in by_owner.values()]
        if len(votes)>1:
            # Keep separately requested work unless disconfirmed. A lone symptom
            # never forms an excuse to accumulate alternatives.
            signed.extend(v for v in votes if v['family'] not in by_owner and
                          v['reason']=='separately requested decision')
        return signed,options
    # For unlabelled evidence, require one well-supported new mechanism on a
    # reproducible source. Inconclusive or incompatible accounts stay visible.
    alternatives={}
    for event in active:
        if event['supports'] or event['against'] or event.get('supersedes') or event['level']=='report':
            continue
        p,_=clauses(event['text'])
        update,_=propose(p,method,no)
        if len(update)==1 and update[0]['score']>=.63:
            alternatives[update[0]['family']]=dict(update[0],source_ids=[event['id']],
                                                   reason='specific observation, provisional')
    if len(alternatives)==1 and len(votes)<=1:
        return list(alternatives.values()),options
    if len(alternatives)>1:
        return [],options
    return minimize(votes,method,no),options

def describe(vote):
    key=vote['key']
    owner=native.resolve(key)
    if key==DIRECTOR:
        name=CAT['roles'][DIRECTOR]['identity']
        title,when,skip=name['title'],name['when'],name['skip']
    else:
        title,when,skip,_=index.record(key)
    return dict(vote, family=family(key), owner=owner, studio=CAT['roles'][owner]['studio'],
                title=title, fit=when, reconsider_if=skip)

def advise(brief,method='hybrid',*,project=None,max_team=None,creative=False):
    require(method in METHODS,'unknown method')
    require(max_team is None or type(max_team) is int and max_team>=0,'invalid team limit')
    require(isinstance(brief,dict) and set(brief)<={'question','only','protect','mode','observations','max_bytes'},
            'expected an adaptive brief; no permissions or results accepted')
    question=brief.get('question')
    require(adaptive.text(question),'missing question')
    asked=brief.get('mode','auto')
    require(adaptive.text(asked) and asked.lower() in (*adaptive.MODES,'auto'),'unknown analysis mode')
    protected=adaptive.strings(brief.get('protect',[]),'protect')
    limit=brief.get('max_bytes')
    require(limit is None or type(limit) is int and limit>=0,'invalid byte limit')
    require(project is None or project in planner.PROFILES,'unknown project')
    named=adaptive.strings(brief.get('only',[]),'only') or selectors(question)
    ambiguous=[k for k in named if native.normalized(k) in native.AMBIGUOUS_INDEX]
    unknown=[k for k in named if native.normalized(k) not in native.NAMES and k not in ambiguous]
    fixed=unique(canonical(k) for k in named if k not in unknown+ambiguous)
    parts, controls = clauses(question)
    protected=unique([*protected,*controls])
    art = (creative and method == 'hybrid' and not named and
           not brief.get('observations') and world_upgrade(parts))
    history, last = [], []
    for active in adaptive.normalize_events(brief.get('observations',[])):
        yes,no,conflict,sources=evidence(active,fixed)
        mode,mode_reason=adaptive.choose_mode(asked.lower(),question,active,conflict)
        obs_id=active[-1]['id'] if active else 'brief'
        denied=[dict(key=k,against=ids) for k,ids in no.items()]
        outside=[k for k in yes if fixed and k not in fixed and family(k) not in fixed]
        votes, ranked, deferred = [],[],[]
        state = None
        if ambiguous or unknown:
            state='disambiguate' if ambiguous else 'unknown'
        elif conflict:
            state='reconcile'
            votes=[dict(key=k,reason='pinned but opposed, comparison paused',clause=question) for k in fixed]
        elif art:
            if asked.lower() == 'auto' and mode_reason == 'start with one decision':
                mode, mode_reason = 'exploratory', 'open visual direction'
            votes = [dict(key='world', reason='whole-scene creative direction',
                          cue='visual transformation', clause=question)]
        elif method=='deterministic':
            # Original analysis algorithm; no query rewriting, training or improved policy.
            # Re-run the live prefix with retractions already applied.
            b = dict(brief,only=fixed,observations=[{k:v for k,v in x.items() if k!='supersedes'} for x in active])
            base=baseline(b)
            ranked=[dict(key=i['key'],family=family(i['key']),cue=i['signal']) for i in base['shortlist']]
            votes=[dict(next((x for x in ranked if x['key']==k),{}),key=k,
                        clause=question,reason='explicit scope' if fixed else '6.7 advisor') for k in base['selection']]
            state=base['status']
            deferred=base['context']['deferred']
        elif not fixed and not active and EDITORIAL.search(index.without_links(question)):
            state='direct'
        else:
            # Weak hearsay does not exclude the only owner. An explicit dispute still pauses above.
            veto={k:ids for k,ids in no.items() if any(sources[i]['level']!='report' for i in ids)}
            votes,ranked=scope_votes(parts,question,fixed,active,method,yes,veto,sources)
        selected=[v['key'] for v in votes]
        if not fixed and asked.lower()=='quick' and len(votes)>1:
            deferred.append(dict(keys=selected[1:],reason='quick pass limits the active comparison'))
            selected,votes=selected[:1],votes[:1]
        if not state:
            state=('inspect' if not selected else 'triage' if all(k in index.METHODS or k==DIRECTOR
                          for k in selected) else 'compare')
        if state=='compare' and selected and all(k in index.METHODS or k==DIRECTOR for k in selected):
            state='triage'
        # Price the complete native plan, including any inferred owner or prerequisite.
        initial = planner.plan(selected, mode='audit',project=project) if selected else None
        total = cost(initial['required_resources']) if initial else 0
        width = len(initial['assignments']) if initial else 0
        if initial and ((max_team is not None and width>max_team) or (limit is not None and total>limit)):
            state='budget'
            deferred.append(dict(keys=selected,required_bytes=total,required_team=width))
            selected,votes,initial,total = [],[],None,0
        if state=='reconcile':
            total=0
        history.append(dict(after=obs_id,state=state,mode=mode,selected=selected,
                            added=[k for k in selected if k not in last],
                            retired=[k for k in last if k not in selected],
                            withdrawn=active[-1].get('supersedes',[]) if active else [],
                            proposed_bytes=total))
        last=selected
    chosen = [describe(v) for v in votes]
    picked = {family(k) for k in selected}
    options=[]
    if state=='compare' and not fixed:
        for x in ranked:
            if x['family'] in picked or x['key'] in no or x['family'] in no:
                continue
            if method!='deterministic' and not (x['score']>=.42 and sufficient([x],method)):
                continue
            options.append(dict(x,held='No separate supported obligation.',reopen_if=index.record(x['key'])[1]))
        options=options[:2]
    trials={}
    plan=initial
    schema=None
    if state=='compare':
        for key in selected:
            probe=trial(key,question,mode,protected)
            if art and probe:
                probe.update(
                    vary='Choose a sensation for this place. Compare two distinct scene designs in ordinary play, then show the strongest against the original in unlabeled clips.',
                    alternative='rendering',
                    challenges='If the scene works in a still but loses its character in motion or on mobile, inspect the rendering path.',
                    supports='Independent viewers describe the intended sensation unaided and prefer the new passage.',
                    omitted_case='Check an ordinary reverse approach away from the showcase angle.',
                    hold_fixed=unique([*protected,'Same route, speed, camera controls, device and gameplay rules.']),
                    requires='human')
                probe.pop('follow_up',None)
                if mode == 'exploratory':
                    probe['transfer']='Carry the defining sensation to the lowest device tier. Compare a cheaper treatment in motion.'
            if probe:
                other=probe['alternative']
                if (fixed and other not in fixed and family(other) not in fixed) or other in no or family(other) in no:
                    probe['restricted']='Dependency only. Reopen after conflicting evidence or explicit scope changes.'
                    probe.pop('follow_up',None)
                elif family(other) not in picked and not any(r['family']==family(other) for r in options):
                    options.insert(0,dict(key=other,family=family(other),
                                  held='Alternative cause. Await the protected comparison.',
                                  reopen_if=probe['challenges']))
                trials[key]=probe
        schema=schema_brief(selected,trials,question,protected)
        plan=planner.plan(brief=schema,mode='audit',project=project)
        require(plan['assignments']==initial['assignments'],'schema conversion changed authority')
        require(cost(plan['required_resources'])<=total,'schema conversion expanded context')
        total=cost(plan['required_resources'])
    elif state=='reconcile':
        # A user pin stays visible but cannot produce a ready plan during a dispute.
        plan=None
        total=0
        history[-1]['proposed_bytes']=0
    elif state in ('unknown','disambiguate') and named:
        # Show the native resolution detail without executing any independent work.
        options=planner.plan(named,mode='audit')['outcomes']
    team = list(plan['assignments']) if plan else []
    implied = [d for d in team if d not in picked]
    guides = plan['required_resources'] if plan else []
    action = ' '.join(e['vary'] for e in trials.values()) if trials else MESSAGES.get(state,'Inspect the scope.')
    review = plan['review'] if plan else dict(stage='independent',status='pending',excluded_authors=[])
    require(review['status']=='pending' and not (plan or {}).get('writes'),'invalid authority')
    return dict(method=method,question=question,status=state,mode=mode,mode_reason=mode_reason,
                scope=named or 'automatic',selection=selected,team=team,
                coordinator=plan['coordinator'] if plan else None,implicit=implied,
                chosen=chosen,held=options,protect=protected,steps=trials,action=action,
                timeline=history,observations=active,conflicts=conflict,excluded=denied,
                outside_scope=outside,unknown=unknown,ambiguous=ambiguous,
                context=dict(bytes=total,guides=[g['id'] for g in guides],deferred=deferred,
                             max_bytes=limit,max_team=max_team,measure='unique proposed bytes, no read receipts'),
                schema_brief=schema,plan=plan,review=review,writes={},
                stop=adaptive.STRATEGY[mode][1],
                limits='Routing advice only. No dispatch, verification, authority, or release.')
