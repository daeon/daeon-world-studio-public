"""Opt-in outcome planning. Reads an explicit brief, never executes edits or approves a release."""
import argparse
import json
from graphlib import TopologicalSorter
from pathlib import Path

from check import unique_map, validate, words
from impact import impact
from receipts import LEVELS
from route import (AMBIGUOUS_INDEX, BY_ID, CATALOG, DIRECTOR, MODES, REG, ROOT,
                   compile_route, normalized, require, resolve, resource_locator)

PROFILES = json.loads((ROOT / 'references/project-impact.json').read_text(encoding='utf8'))
FIELDS = {'id', 'question', 'keys', 'depends', 'preserve', 'checks', 'outcome_owner',
          'reopen_if', 'escalate_to'}


def strings(seq):
    return isinstance(seq, list) and all(map(words, seq))


def choose(active, route, requested):
    if requested is not None:
        ident = resolve(requested)
        require(BY_ID.get(ident) in active, 'outcome owner must hold an assigned decision')
        return ident, 'brief', 'The brief names this decision owner.'
    if len(active) == 1:
        return REG[next(iter(active))][0], 'single', 'One specialist owns the question.'
    matches = [(name, rule) for name, rule in CATALOG['outcome_rules'].items()
               if rule['preferred'] in active and active <= set(rule['within'])]
    if len(matches) == 1:
        name, rule = matches[0]
        return REG[rule['preferred']][0], name, rule['reason']
    if BY_ID.get(route['lead']) in active:
        return route['lead'], route['lead_rule'], route['lead_reason']
    return None, 'split', 'Split the questions or name the assigned owner who can decide this tradeoff.'


def outcome(row, mode, dependencies):
    keys = row['keys']
    known, problems = [], {}
    for raw in keys:
        key = normalized(raw)
        if key in AMBIGUOUS_INDEX:
            problems[key] = compile_route([raw])['disambiguate'][0]
        else:
            try:
                resolve(raw)
                known.append(raw)
            except ValueError as exc:
                problems[key] = {'input': raw, 'reason': str(exc), 'candidates': []}
    route = compile_route(known or [DIRECTOR], mode, explain=True)
    active = {a['decision']: a['owner'] for a in route['assignments']}
    owner, rule, reason = choose(active.keys(), route, row.get('outcome_owner'))
    waiting = [dep for dep in dependencies if dependencies[dep]['status'] != 'planned']
    if waiting or problems:
        status = 'blocked'
    elif not owner:
        status = 'triage'
    else:
        status = 'planned'
    require(strings(row.get('preserve', [])), 'expected protected controls')
    target = row.get('escalate_to')
    require(('escalate_to' in row) == ('reopen_if' in row) and
            ('escalate_to' not in row or (words(target) and target in REG and words(row['reopen_if']))),
            'a reversal needs a condition and escalation decision')
    checks = row.get('checks', [])
    require(isinstance(checks, list), 'expected check list')
    names = set()
    for check in checks:
        require(isinstance(check, dict) and set(check) == {'claim', 'requires'}
                and words(check['claim']) and check['claim'] not in names
                and words(check['requires']) and check['requires'] in LEVELS, 'invalid or duplicate claim')
        names.add(check['claim'])
    if not active and route.get('capability_ids'):
        # Accountable for the analysis, still triage. No delivery permissions.
        owner, rule, reason = DIRECTOR, 'analysis', 'Name a craft decision before assigning delivery.'
    director_method = any(resolve(k) == DIRECTOR for k in route.get('capability_ids', []))
    return dict(id=row['id'], question=row['question'], status=status, depends=list(dependencies),
                waiting_for=waiting, unresolved=list(problems.values()), outcome_owner=owner,
                rule=rule, reason=reason, decisions=list(active), assignments=active,
                capabilities=route.get('capability_ids', []), preserve=row.get('preserve', []),
                reopen_if=row.get('reopen_if'), escalate_to=target,
                checks=[dict(check, status='unverified') for check in checks],
                required_resources=[r for r in route['required_resources']
                                    if r['id'] != DIRECTOR or not active or not owner or director_method])


def plan(keys=None, *, brief=None, mode='design', project=None, before=None, after=None):
    require(mode in MODES, 'unknown mode')
    require((brief is None) != (keys is None), 'choose positional keys or a brief')
    if keys is not None:
        # Unqualified ambiguous or unknown selectors are separate unresolved work.
        # In a structured brief the author explicitly groups dependent selectors.
        require(strings(keys) and keys, 'expected at least one selector')
        good, unresolved = [], {}
        for raw in keys:
            try:
                resolve(raw)
                good.append(raw)
            except ValueError:
                unresolved[normalized(raw)] = raw
        rows = ([dict(id='focus', question='What observation would reverse this decision?', keys=good)]
                if good else [])
        # A flat list states no dependencies. Keep independent work available
        # when there is no rule for settling the integrated question.
        joint = outcome(rows[0], mode, {}) if good else None
        if joint and joint['rule'] == 'split':
            groups = {}
            for raw in good:
                groups.setdefault(resolve(raw), []).append(raw)
            # Preserve composition duties inferred from the combined request.
            for role in joint['assignments'].values():
                groups.setdefault(role, [role])
            rows = [dict(id=role, question=CATALOG['roles'][role]['identity']['when'], keys=items)
                    for role, items in sorted(groups.items())]
        rows.extend(dict(id=f'unresolved-{i}', question='Which decision does this request need?', keys=[raw])
                    for i, raw in enumerate(sorted(unresolved.values()), 1))
    else:
        require(isinstance(brief, dict) and set(brief) == {'schema', 'outcomes'} and brief['schema'] == 2,
                'expected a schema 2 brief')
        rows = brief['outcomes']
    require(isinstance(rows, list) and rows, 'empty outcome list')
    specs = {}
    graph = {}
    for row in rows:
        require(isinstance(row, dict) and set(row) <= FIELDS and words(row.get('id'))
                and row['id'] not in specs and words(row.get('question'))
                and strings(row.get('keys')) and row['keys'] and strings(row.get('depends', [])),
                'invalid or duplicate outcome')
        specs[row['id']] = row
        graph[row['id']] = row.get('depends', [])
    require(all(set(deps) <= specs.keys() for deps in graph.values()), 'unknown dependency')
    planned = {}
    for ident in TopologicalSorter(graph).static_order():
        planned[ident] = outcome(specs[ident], mode, {d: planned[d] for d in graph[ident]})
    outcomes = list(planned.values())
    assigned = {k: v for o in outcomes for k, v in o['assignments'].items()}
    ready = {k for o in outcomes if o['status'] == 'planned' for k in o['decisions']}
    studios = {CATALOG['roles'][role]['studio'] for role in assigned.values()}
    method = any(resolve(k) == DIRECTOR for o in outcomes for k in o['capabilities'])
    coordinator = DIRECTOR if method or len(studios) > 1 or any(o['status'] == 'triage' for o in outcomes) else None
    resources = {r['id']: r for o in outcomes for r in o['required_resources']}
    if coordinator:
        resources[coordinator] = resource_locator(coordinator)
    legacy_lead = None
    try:
        original = keys if keys is not None else [k for row in rows for k in row['keys']]
        legacy_lead = compile_route(original, mode)['lead']
    except ValueError:
        if not any(o['unresolved'] for o in outcomes):
            raise
    result = dict(schema=2, mode=mode, legacy_lead=legacy_lead, coordinator=coordinator,
                  outcomes=outcomes, assignments=assigned, ready_decisions=sorted(ready),
                  required_resources=list(resources.values()), writes={},
                  review=dict(stage='independent', status='pending', excluded_authors=sorted(set(assigned.values()) | ({DIRECTOR} if coordinator else set())),
                              checker='check.py --release'))
    require((before is None) == (after is None) and (before is None or project is not None),
            'snapshot comparison needs a project and both snapshots')
    if project is not None:
        require(project in PROFILES, 'unknown project')
        profile = PROFILES[project]
        result['project'] = project
        if before is not None:
            result['impact'] = impact(profile, before, after)
        else:
            result['proposed_controls'] = profile['decisions']
    return result


def assess(brief, reports, receipts, evidence_root, *, mode='design'):
    """Recompute the plan from an independent brief and recheck each claim separately."""
    result = plan(brief=brief, mode=mode)
    require(isinstance(reports, dict) and isinstance(receipts, dict), 'expected report and receipt maps')
    ids = {o['id'] for o in result['outcomes']}
    require(set(receipts) <= set(reports) <= ids, 'unexpected outcome')
    plans, revisions, statuses = set(), set(), {}
    for o in result['outcomes']:
        ident = o['id']
        supplied, docs = reports.get(ident, {}), receipts.get(ident, {})
        require(isinstance(supplied, dict) and isinstance(docs, dict) and
                set(docs) <= set(supplied) <= {c['claim'] for c in o['checks']}, 'unexpected claim')
        require(not supplied or o['status'] == 'planned', 'unresolved assignment cannot claim delivery')
        for check in o['checks']:
            claim = check['claim']
            if claim not in supplied:
                continue
            p = supplied[claim]
            require(isinstance(p, dict) and p.get('mode') == mode and not p.get('compat'),
                    'review mode or routing mismatch')
            owner = BY_ID[o['outcome_owner']]
            require(p.get('checks', {}).get(owner) == claim
                    and p.get('required_evidence', {}).get(owner) == check['requires']
                    and p.get('outcomes') == {claim: o['decisions']}, 'claim scope changed')
            verified = validate(p, receipts=docs.get(claim), evidence_root=evidence_root, release=True)
            require({a['decision']:a['owner'] for a in verified['assignments']} == o['assignments']
                    and verified['coverage']['required_capabilities'] == o['capabilities'],
                    'review no longer covers assigned resources')
            require(p['plan_id'] not in plans, 'use a distinct plan ID per claim')
            plans.add(p['plan_id'])
            revisions.add(p['candidate_sha256'])
            require(len(revisions) == 1, 'cannot combine candidate revisions')
            check.update(status=verified['independent_acceptance'], plan_id=p['plan_id'],
                         observations=verified['claims'])
        states = {c['status'] for c in o['checks']}
        statuses[ident] = ('failed' if 'failed' in states else 'accepted'
                           if states == {'accepted'} and all(statuses[d]=='accepted' for d in o['depends'])
                           else 'pending')
        o['independent_acceptance'] = statuses[ident]
    overall = set(statuses.values())
    result['review']['status'] = ('failed' if 'failed' in overall else 'accepted'
                                 if overall == {'accepted'} else 'pending')
    result['review']['candidate_sha256'] = next(iter(revisions), None)
    return result


def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'), object_pairs_hook=unique_map)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('keys', nargs='*')
    p.add_argument('--mode', choices=MODES, default='design')
    p.add_argument('--brief')
    p.add_argument('--project', choices=sorted(PROFILES))
    p.add_argument('--before')
    p.add_argument('--after')
    p.add_argument('--reports', type=Path, help='claim-specific delivery plans, grouped by outcome and claim')
    p.add_argument('--receipts', type=Path, help='independent receipt documents grouped the same way')
    p.add_argument('--evidence-root', type=Path)
    args = p.parse_args()
    try:
        data = {key: read(path) for key in ('brief', 'before', 'after') if (path := getattr(args, key))}
        require(None not in data.values(), 'null document')
        review = (args.reports, args.receipts, args.evidence_root)
        if any(review):
            require(all(review) and set(data) == {'brief'} and not args.keys and not args.project,
                    'review needs --brief, --reports, --receipts and --evidence-root alone with --mode')
            require(len({Path(args.brief).resolve(), args.reports.resolve(), args.receipts.resolve()}) == 3,
                    'supply independent brief, reports and receipt documents')
            result = assess(data['brief'], read(args.reports), read(args.receipts), args.evidence_root,
                            mode=args.mode)
        else:
            result = plan(args.keys or None, mode=args.mode, project=args.project, **data)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        if any(review) and result['review']['status'] != 'accepted':
            raise SystemExit(1)
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        p.error(str(exc))


if __name__ == '__main__':
    main()
