"""Recommend expertise and a reversible test for a question. Reads local data only."""
import argparse
import json
import re
from pathlib import Path

from analysis_index import (DOCS, METHODS, PROFILES, canonical, family, record, shortlist,
                            without_links, words)
from route import DIRECTOR, ROOT, compile_route, require, resolve

MODES = ('quick', 'deep', 'exploratory', 'adversarial')
LEVELS = ('source', 'trace', 'fixture', 'device', 'participant', 'report')
STRATEGY = {
    'quick': ('Isolate one decision and change one variable.',
              'Stop after one reversible distinction. Escalate if its control fails.'),
    'deep': ('Trace the earliest divergence, then check one downstream consequence.',
             'Stop when the causal boundary and the protected control have both been checked.'),
    'exploratory': ('Extract a source relationship, transfer it to a changed constraint and try removing it.',
                    'Keep the smallest transferable idea. Drop it if a cheaper cue does the same work.'),
    'adversarial': ('Seek the strongest countercase with an independent reviewer and a clean control.',
                    'Withhold endorsement on missing cases, conflicting evidence or a failed control.'),
}


def text(value):
    return isinstance(value, str) and bool(value.strip())


def strings(value, field):
    require(isinstance(value, list) and all(map(text, value)) and len(value) == len(set(value)),
            field + ' must be distinct nonempty strings')
    return value


def choose_mode(asked, question, events, conflict):
    if asked != 'auto':
        return asked, 'requested'
    q = words(without_links(question))
    if conflict or re.search(r'\b(adversarial|stress test|falsify|disprove|break this|red team|ship|go live|release risk|blind spots|can we trust|what could go wrong|challenge)\b', q):
        return 'adversarial', 'counterevidence or a consequential decision'
    if re.search(r'\b(quick|briefly|quickly|sanity check)\b', q):
        return 'quick', 'a narrow check was requested'
    if re.search(r'\b(deep|why|diagnose|diagnosis|root cause|investigate|in depth|compare|regression)\b', q):
        return 'deep', 'a causal comparison'
    if any(row['supports'] or row['against'] for row in events):
        return 'deep', 'a specific comparison now bears on the decision'
    if re.search(r'\b(explore|exploratory|inspiration|ideas|borrow|transfer|learn|unfamiliar|adapt|what if|what can)\b', q):
        return 'exploratory', 'transfer to another context'
    if events:
        return 'deep', 'observations to reconcile'
    return 'quick', 'start with one decision'


def normalize_events(events):
    require(isinstance(events, list), 'observations must be a list')
    active, seen = {}, set()
    yield []
    for row in events:
        require(isinstance(row, dict) and set(row) <= {
            'id', 'source', 'level', 'text', 'supports', 'against', 'supersedes'
        }, 'unrecognized observation field')
        require(all(text(row.get(k)) for k in ('id', 'source', 'text')) and row.get('level') in LEVELS,
                'each observation needs id, source, level and text')
        eid = row['id']
        require(eid not in seen and eid != 'brief', 'duplicate or reserved observation id')
        seen.add(eid)
        event = dict(row)
        for k in ('supports', 'against'):
            event[k] = [canonical(s) for s in strings(row.get(k, []), k)]
            require(set(event[k]) <= DOCS.keys(), 'evidence must concern a craft decision')
        require(not any(k in event['against'] or family(k) in event['against']
                        for k in event['supports']), 'one event both supports and excludes a subject')
        for old in strings(row.get('supersedes', []), 'supersedes'):
            require(old in active, 'supersedes must name active evidence')
            del active[old]
        active[eid] = event
        yield list(active.values())


def bundle(keys):
    if not keys:
        return [], 0
    resources = compile_route(keys, mode='audit', explain=True)['required_resources']
    paths, total = {}, 0
    for r in resources:
        if r['path'] not in paths:
            size = (ROOT.parent / r['path']).stat().st_size
            paths[r['path']] = dict(id=r['id'], studio=r['studio'], package_path=r['package_path'], bytes=size)
            total += size
    return list(paths.values()), total


def selection(mode, ranked, fixed, limit, conflict):
    if conflict and not fixed:
        return [], [], 0, []
    chosen, deferred = [], []
    if fixed:
        # Preserve a deliberate multi-role scope as a unit, including prerequisites.
        files, size = bundle(fixed)
        if limit is not None and size > limit:
            return [], [], 0, [dict(keys=fixed, required_bytes=size)]
        return fixed, files, size, []
    # Never fill unused slots with weak alternatives. There is no extra reviewer
    # just for asking for a long analysis.
    for item in ranked:
        key = item['key']
        if chosen:
            if mode == 'quick' or len(chosen) >= 2:
                break
            if family(key) in {family(k) for k in chosen} or item['priority'] < 6:
                continue
            if ranked[0]['priority'] >= 40 and item['priority'] < 40:
                continue
        _, size = bundle(chosen + [key])
        if limit is not None and size > limit:
            deferred.append(dict(keys=[key], required_bytes=size))
            if not chosen:
                break
            continue
        chosen.append(key)
    files, size = bundle(chosen)
    return chosen, files, size, deferred


def experiment(key, mode, protect):
    if key not in DOCS:
        return None
    parent = family(key)
    p = PROFILES.get(key, PROFILES[parent])
    probe = p['probe']
    # A family exercise can teach the comparison without testing a more
    # specific capability. Keep those scopes visible in the recommendation.
    trial = dict(subject=key, scope=key if key in PROFILES else parent,
                 alternative=p['rival'], hold_fixed=protect,
                 vary=p['comparison'], supports=p['if_supported'], challenges=p['if_challenged'],
                 omitted_case=p['blind_spot'],
                 fixture_hint=probe, status='proposed only')
    if key not in PROFILES and key != parent:
        _, trigger, skip, _ = record(key)
        trial.update(vary='Check this specific condition on a matched pair. ' + trigger,
                     supports='If present, isolate the first change that introduces it.',
                     challenges=skip, fixture_hint=None, scope=key,
                     omitted_case='Check whether the owner boundary applies. ' + skip)
    if mode == 'deep':
        rival = trial['alternative']
        subject = record(rival)[0]
        if rival in PROFILES:
            probe = PROFILES[rival]['comparison']
        else:
            probe = 'Check whether this condition holds. ' + record(rival)[1]
        trial['follow_up'] = f'If the first test is inconclusive, try {subject}. {probe}'
    elif mode == 'exploratory':
        trial['transfer'] = 'Repeat outside the original context. ' + trial['omitted_case'] + ' Remove the presumed cause and compare.'
    elif mode == 'adversarial':
        trial['countercase'] = 'Use an independent review of the clean pair and one injected failure. ' + trial['omitted_case']
        trial['veto'] = 'A missed fault or a changed control withholds the conclusion.'
    return trial


def analyze(brief):
    require(isinstance(brief, dict) and set(brief) <= {
        'question', 'mode', 'only', 'observations', 'protect', 'max_bytes'
    }, 'unknown brief field')
    q = brief.get('question')
    require(text(q), 'a nonempty question is required')
    asked = brief.get('mode', 'auto')
    require(text(asked) and asked.lower() in (*MODES, 'auto'), 'unknown analysis mode')
    asked = asked.lower()
    protect = strings(brief.get('protect', []), 'protect')
    limit = brief.get('max_bytes')
    require(limit is None or type(limit) is int and limit >= 0, 'max_bytes must be a nonnegative integer')
    fixed = list(dict.fromkeys(canonical(k) for k in strings(brief.get('only', []), 'only')))
    editorial = not fixed and not brief.get('observations') and re.search(
        r'\b(typo|spelling only|alphabeti[sz]e|sort alphabetically|rename only|correct the spelling)\b',
        words(without_links(q)))
    history, last = [], []
    for active in normalize_events(brief.get('observations', [])):
        ranked, conflicts, rejected = shortlist(q, active)
        mode, reason = choose_mode(asked, q, active, conflicts)
        if editorial:
            ranked = []
        selected, guides, cost, deferred = selection(mode, ranked, fixed, limit, conflicts)
        history.append(dict(after=active[-1]['id'] if active else 'brief', mode=mode,
                            added=[x for x in selected if x not in last],
                            retired=[x for x in last if x not in selected],
                            state='conflict' if conflicts else 'scoped' if fixed else
                            'budget' if deferred and not selected else 'ranked' if selected else 'unresolved'))
        last = selected
    opposed = [k for k in fixed if any(x in row['against'] for row in active for x in (k, family(k)))]
    if editorial:
        status = 'direct'
        action = 'Handle the narrow editorial request directly. No craft review is needed.'
    elif conflicts or opposed:
        status = 'reconcile'
        action = 'Check the conflicting scope, build and inputs before recommending a change.'
    elif not selected and deferred:
        status = 'budget'
        action = 'Narrow the scope or fund the entire first comparison. Do not substitute a cheaper unrelated guide.'
    elif not selected:
        status = 'inspect'
        action = ('Inspect the supplied reference and locate one change with a visible consequence. '
                  'If inaccessible, identify the missing excerpt or trace. Leave the specialist undecided.')
    elif selected[0] in METHODS or selected[0] == DIRECTOR:
        status = 'triage'
        action = 'Use the requested analysis method to name the decision before selecting a craft.'
    else:
        status = 'compare'
        action = 'Start with ' + record(selected[0])[0] + '. ' + experiment(selected[0], mode, protect)['vary']
    trial = experiment(selected[0], mode, protect) if status == 'compare' else None
    if trial:
        alternative = trial['alternative']
        excluded_keys = {k for row in active for k in row['against']}
        if {alternative, family(alternative)} & excluded_keys:
            trial['alternative_status'] = 'Reopen only if contrary evidence is withdrawn or fails to reproduce.'
            if 'follow_up' in trial:
                trial['follow_up'] = 'Repeat the disconfirming result under the same conditions before reopening the alternative.'
        elif fixed and alternative not in fixed:
            trial['alternative_status'] = 'Outside the named scope. Treat this as a dependency only.'
            if 'follow_up' in trial:
                trial['follow_up'] = 'Repeat within the named scope. ' + trial['omitted_case']
    # Priority values are sorting rules. Expose observable reasons rather than
    # presenting arbitrary weights as confidence or a measured effect.
    for candidate in ranked:
        del candidate['priority']
    next_change = trial['challenges'] if trial else 'Reassess after the missing comparison becomes available.'
    basis = ('named scope' if fixed else ranked[0]['basis'] if ranked and selected else None)
    return dict(director='Adaptive Analysis Director', mode=mode, reason=reason, decision_basis=basis,
                objective=STRATEGY[mode][0], status=status, question=q, protect=protect,
                selection=selected, scope=fixed or 'automatic', owners=list(dict.fromkeys(map(resolve, selected))),
                shortlist=ranked[:4], excluded=rejected, conflicts=conflicts, opposed=opposed, timeline=history,
                context=dict(guides=guides, bytes=cost, max_bytes=limit, deferred=deferred,
                             measure='unique file sizes, no read receipts'),
                evidence=active, experiment=trial, decision=action, reconsider=next_change,
                stop=STRATEGY[mode][1], limits='Advisory only. Source, device and human claims require separate verification.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('question', nargs='?')
    p.add_argument('--brief', type=Path, help='JSON question, constraints and ordered observations')
    p.add_argument('--mode', type=str.lower, choices=['auto', *MODES])
    p.add_argument('--only', action='append', help='pin one or more named routes, repeat for each')
    p.add_argument('--max-bytes', type=int)
    args = p.parse_args()
    try:
        require(bool(args.brief) != bool(args.question), 'give either a question or --brief')
        brief = json.loads(args.brief.read_text(encoding='utf8')) if args.brief else {'question': args.question}
        require(isinstance(brief, dict), 'expected a JSON object')
        for k in ('mode', 'only', 'max_bytes'):
            if getattr(args, k) is not None:
                brief[k] = getattr(args, k)
        print(json.dumps(analyze(brief), indent=2, ensure_ascii=False))
    except (ValueError, OSError) as e:
        p.error(str(e))


if __name__ == '__main__':
    main()
