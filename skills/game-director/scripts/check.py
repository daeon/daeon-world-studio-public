"""Validate an orchestration plan without importing project code or mutating state."""
import argparse
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path, PureWindowsPath
from route import AUTHORITY, CAPABILITY_DEFS, REG, compile_route, require, resolve
from receipts import LEVELS, SHA256_RE, collect


def unique_map(items):
    result = {}
    for k, v in items:
        require(k not in result, 'duplicate JSON key ' + k)
        result[k] = v
    return result


def words(x):
    return isinstance(x, str) and bool(x.strip())


def review(record, active, budget, observed=None, strict=False, required=None):
    observed = observed or {}
    required = required or {}
    if record is None:
        return {'outcome': 'unrated', 'evidence_status': 'unrated'}
    rounds = record['rounds']
    require(type(rounds) is int and 0 <= rounds <= budget, 'review limit')
    entries = record['observations']
    require(isinstance(entries, dict) and set(entries) <= active.keys(), 'unassigned observation')
    failed = []
    pending = []
    for k in sorted(active):
        if k not in entries:
            pending.append(k)
            continue
        row = entries[k]
        state = row['status']
        require(state in ('pass', 'fail', 'pending'), 'unknown status')
        if state != 'pending':
            require(rounds > 0 and words(row.get('level')) and words(row.get('evidence')), 'missing evidence')
        if state != 'pass':
            require(words(row.get('note')), 'missing diagnosis')
            (failed if state == 'fail' else pending).append(k)
        if row.get('corrected'):
            require(words(row.get('control')), 'missing regression control')
    resolved = {k for k, row in entries.items() if row['status'] != 'pending'}
    supported = {k for k in resolved if k in observed and (not strict or observed[k] == required.get(k))}
    unverified = sorted(resolved - supported)
    mismatched = sorted(
        k for k in resolved if k in observed and (strict or k in required) and required.get(k) != observed[k]
    )
    # Preserve legacy structural outcomes, but never promote a report to strict evidence.
    return {
        'outcome': 'failed' if failed else ('pending' if pending or (strict and unverified) else 'supported'),
        'evidence_status': 'unverified' if unverified else ('receipt-backed' if observed else 'unrated'),
        'reported': sorted(resolved),
        'observed': observed,
        'unverified': unverified,
        'required_evidence': required,
        'level_mismatch': mismatched,
        'failed': failed,
        'pending': pending,
        'remaining': budget - rounds,
    }


def coverage(
    p,
    active,
    guides,
    observed=None,
    observed_reads=None,
    strict=False,
    required_capabilities=None,
    observed_capabilities=None,
):
    """Compare explicit brief, assignments, reported and independently receipted reads."""
    observed = observed or {}
    observed_reads = observed_reads or set()
    required_capabilities = required_capabilities or {}
    observed_capabilities = observed_capabilities or set()
    brief = p.get('outcomes', {})
    require(isinstance(brief, dict), 'outcomes must map acceptance claims to decision lists')
    reads = p.get('consulted', [])
    require(isinstance(reads, list), 'consulted must list guides read')
    seen = {resolve(name, compat=p.get('compat')) for name in reads}
    unknown = sorted(set(guides) - observed_reads)
    unreported = sorted(set(guides) - seen)
    unknown_caps = sorted(set(required_capabilities) - observed_capabilities)
    observations = (p.get('review') or {}).get('observations', {})
    outcomes = {}
    for claim, keys in brief.items():
        require(
            words(claim) and isinstance(keys, list) and all(words(k) and k in REG for k in keys),
            'expected an outcome and its decision keys',
        )
        missing = sorted(set(keys) - active.keys())
        states = [observations.get(k, {}).get('status', 'pending') for k in keys]
        status = 'fail' if 'fail' in states else ('pending' if not keys or 'pending' in states else 'pass')
        if missing:
            status = 'pending'
        unverified = sorted(set(keys) - set(observed))
        if strict and status == 'pass' and unverified:
            status = 'pending'
        outcomes[claim] = dict(decisions=keys, missing=missing, status=status, unverified=unverified)
    reads_ok = (not unknown and not unknown_caps) if strict else (not unreported)
    return dict(
        outcomes=outcomes,
        consulted=sorted(seen),
        reported_reads=sorted(seen),
        observed_reads=sorted(observed_reads),
        unknown_reads=unknown,
        unreported_reads=unreported,
        required_capabilities=sorted(required_capabilities),
        observed_capabilities=sorted(observed_capabilities),
        unknown_capabilities=unknown_caps,
        evidence_scope=(
            'external receipts; bytes, capability reads, observer separation and run linkage verified; observer truth not certified'
            if strict
            else 'structural self-report only'
        ),
        complete=bool(brief) and reads_ok and all(o['status'] == 'pass' for o in outcomes.values()),
    )


def validate(p, strict=False, receipts=None, evidence_root=None, *, release=False):
    require(isinstance(p, dict) and words(p.get('goal')), 'missing outcome')
    if release:
        strict = True
        require(words(p.get('plan_id')), 'release-grade verification requires non-empty plan_id')
        require(
            isinstance(p.get('candidate_sha256'), str) and bool(SHA256_RE.fullmatch(p['candidate_sha256'])),
            'release-grade verification requires 64-char lowercase hex candidate_sha256',
        )
    compat = p.get('compat')
    r = compile_route(p['keys'], p['mode'], p.get('budget', 3), p.get('workflows'), compat=compat, explain=True)
    cap_ids = r.pop('capability_ids', [])
    required_capabilities = {
        cid: CAPABILITY_DEFS[cid]['path']
        for cid in cap_ids
        if CAPABILITY_DEFS[cid].get('required_receipt', True)
    }

    if r.get('status') == 'disambiguate':
        require(
            not any(p.get(k) for k in ('writes', 'verification_writes', 'fields', 'handoffs', 'workflows', 'outcomes', 'review')),
            'disambiguate ambiguous aliases before asserting delivery, edits or evidence',
        )
        r.update(
            delivery_order=[],
            workflows={},
            review={'outcome': 'unrated', 'evidence_status': 'unrated'},
            coverage=coverage(p, {}, r['guides'], strict=strict),
            structural_valid=True,
            evidence_complete=False,
            independent_acceptance='pending',
        )
        return r

    require(resolve(p.get('lead', r['lead']), compat=compat) == r['lead'], 'competing project lead')
    active = {a['decision']: a['owner'] for a in r['assignments']}
    owners = p.get('owners', active)
    require(isinstance(owners, dict) and {k: resolve(v, compat=compat) for k, v in owners.items()} == active, 'owner mismatch')
    checks = p.get('checks', {})
    require(isinstance(checks, dict), 'checks must be a decision map')
    require(set(checks) == set(active) and all(words(v) for v in checks.values()), 'acceptance coverage')
    required = p.get('required_evidence', {})
    require(
        isinstance(required, dict)
        and set(required) <= active.keys()
        and all(isinstance(level, str) and level in LEVELS for level in required.values()),
        'invalid required_evidence',
    )
    if r.get('status') == 'triage':
        require(
            not any(p.get(k) for k in ('writes', 'verification_writes', 'fields', 'handoffs', 'workflows', 'outcomes', 'review')),
            'triage cannot assert delivery, edits or evidence; choose concrete decisions next',
        )
        r.update(
            delivery_order=[],
            workflows={},
            review={'outcome': 'unrated', 'evidence_status': 'unrated'},
            coverage=coverage(p, active, r['guides'], strict=strict, required_capabilities=required_capabilities),
            structural_valid=True,
            evidence_complete=False,
            independent_acceptance='pending',
        )
        return r

    edits = {}
    production = p.get('writes', {})
    verification = p.get('verification_writes', {})
    require(isinstance(production, dict) and isinstance(verification, dict), 'writes must map decisions to targets')
    require(set(verification) <= {'replay'} and all(isinstance(v, list) for v in verification.values()), 'only replay declares verification_writes')
    require(not set(production) & set(verification), 'mixing verification and production writes')
    for owner, targets in {**production, **verification}.items():
        require(owner in active and isinstance(targets, list), 'unknown editor')
        require(owner != 'critique' or not targets, 'visual critic is read-only')
        require(owner != 'replay' or not targets or owner in verification, 'replay cannot edit production or oracle under review')
        require(not targets or p['mode'] in ('build', 'design', 'explore') or (owner in verification and p['mode'] == 'test'), 'edit in read-only mode')
        for t in targets:
            require(words(t) and not t.endswith('#'), 'invalid edit target')
            path, _, symbol = t.strip().replace(chr(92), '/').partition('#')
            path, symbol = path.strip(), symbol.strip()
            require(not PureWindowsPath(path).anchor and not Path(path).is_absolute() and str(Path(path)) != '.', 'use a project-relative edit path')
            require(bool(path) and '..' not in Path(path).parts, 'use a canonical target')
            if owner in verification:
                require(
                    Path(path).parts[0] in ('tests', 'test', 'fixtures', 'verification', 'benchmarks'),
                    'verification_writes must be isolated test artifacts, not production or golden oracle',
                )
            paths = edits.setdefault(str(Path(path)), {})
            require(all(o == owner or (symbol and s and symbol != s) for s, o in paths.items()), 'competing editors: ' + t)
            paths[symbol] = owner

    ids = set()
    neighbors = {k: set() for k in active}
    for f in p.get('fields', []):
        key = f['id']
        require(words(key) and key not in ids, 'duplicate or missing field')
        ids.add(key)
        writer = f['writer']
        require(writer == 'host' or writer in active, 'unassigned writer')
        require(writer != 'critique', 'critic cannot produce scene fields')
        require(writer not in ('perception', 'splat', 'rendering') or f['class'] == 'view', f'{writer} is presentation only')
        require(f['class'] in ('state', 'event', 'policy', 'view') and words(f['contract']), 'field contract')
        consumers = f['readers']
        require(isinstance(consumers, list) and consumers and all(words(v) for v in consumers) and set(consumers) <= active.keys(), 'unassigned reader')
        participants = set(consumers)
        if writer != 'host':
            participants.add(writer)
        for k in participants:
            neighbors[k].update(participants - {k})
        if writer in ('encounter', 'causality', 'replay'):
            require(f['class'] == 'policy', f'{writer} proposes policy or test conditions, the host commits events')
        if f['class'] in ('state', 'event'):
            require(writer in ('host', 'runtime'), 'non-authoritative state writer')
        require(f['class'] in AUTHORITY[writer]['write_classes'], f'{writer} cannot write {f["class"]} fields')
        if f['class'] == 'view':
            require(all(AUTHORITY[c]['read_view'] for c in consumers), 'presentation feeds game rules')

    fields = {f['id']: f for f in p.get('fields', [])}
    field_graph = {}
    for ident, f in fields.items():
        deps = f.get('depends_on', [])
        require(isinstance(deps, list) and all(words(d) and d in fields and d != ident for d in deps), 'invalid field dependency')
        require(all(f['writer'] in fields[d]['readers'] for d in deps) or f['writer'] == 'host', 'writer has not declared source field read')
        field_graph[ident] = set(deps)
    try:
        inherited_view = set()
        for ident in TopologicalSorter(field_graph).static_order():
            f = fields[ident]
            if f['class'] == 'view' or field_graph[ident] & inherited_view:
                inherited_view.add(ident)
                require(
                    f['class'] == 'view' or (f['class'] == 'policy' and not any(not AUTHORITY[c]['read_view'] for c in f['readers'])),
                    'presentation-derived field feeds authoritative rules',
                )
    except CycleError as e:
        raise ValueError('cyclic field dependencies') from e

    graph = {k: set() for k in active}
    for edge in p.get('handoffs', []):
        a, b = edge['from'], edge['to']
        require(a in active and b in active and a != b, 'invalid handoff')
        require(words(edge['output']) and words(edge['test']), 'unverifiable handoff')
        graph[b].add(a)
        neighbors[b].add(a)
        neighbors[a].add(b)

    remaining = set(active)
    components = []
    while remaining:
        reached = set()
        stack = [min(remaining)]
        while stack:
            item = stack.pop()
            if item in reached:
                continue
            reached.add(item)
            stack.extend(neighbors[item] - reached)
        components.append(frozenset(reached))
        remaining -= reached

    declared = p.get('workflows')
    if declared is None:
        require(len(components) == 1, 'disconnected assignment; declare independent workflows')
        r['workflows'] = {'integrated': sorted(active)}
    else:
        require(isinstance(declared, dict) and declared, 'workflows must map names to independent decision groups')
        groups = []
        for name, keys in declared.items():
            require(words(name) and isinstance(keys, list) and keys and all(k in active for k in keys) and len(set(keys)) == len(keys), 'invalid workflow')
            groups.append(frozenset(keys))
        require(len(groups) == len(set(groups)) and set(groups) == set(components), 'workflows must exactly partition connected assignments; cross-workflow links are not independent')
        r['workflows'] = {k: sorted(v) for k, v in sorted(declared.items())}

    try:
        r['delivery_order'] = list(TopologicalSorter({k: sorted(v) for k, v in graph.items()}).static_order())
    except CycleError as e:
        raise ValueError('cyclic delivery dependencies') from e

    observed, observed_reads, observed_caps = collect(
        receipts, evidence_root, p, active, r['guides'], required_capabilities, release=release
    )
    r['review'] = review(p.get('review'), active, r['budget'], observed, strict, required)
    matched_observed = {k: v for k, v in observed.items() if not strict or required.get(k) == v}
    r['coverage'] = coverage(
        p,
        active,
        r['guides'],
        matched_observed,
        observed_reads,
        strict,
        required_capabilities,
        observed_caps,
    )
    if (strict or 'outcomes' in p) and not r['coverage']['complete'] and r['review']['outcome'] == 'supported':
        r['review']['outcome'] = 'pending'
        r['review']['note'] = 'Check missing outcomes, assignments, guide reads or capability receipts in coverage.'

    # Distinct v5 status fields so structural validity never masquerades as independent acceptance.
    evidence_complete = (
        strict and r['review']['evidence_status'] == 'receipt-backed'
        and not r['review'].get('unverified')
        and not r['review'].get('level_mismatch')
        and not r['coverage']['unknown_reads']
        and not r['coverage']['unknown_capabilities']
        and set(matched_observed) == set(active)
    )
    if r['review'].get('failed'):
        acceptance = 'failed'
    elif evidence_complete and r['coverage']['complete'] and r['review']['outcome'] == 'supported':
        acceptance = 'accepted'
    elif r['review']['evidence_status'] == 'unverified' or (not strict and observed):
        acceptance = 'unverified'
    else:
        acceptance = 'pending'

    r['structural_valid'] = True
    r['evidence_complete'] = evidence_complete
    r['independent_acceptance'] = acceptance
    # Compatibility field denotes requested mode only. New consumers can
    # distinguish support for each claim from the overall release decision.
    r['release_grade'] = bool(release)
    r['release_accepted'] = bool(release and acceptance == 'accepted')
    r['claims'] = {}
    for decision in active:
        if decision in r['review'].get('failed', []):
            status, reason = 'failed', 'reported failure'
        elif decision not in observed:
            status, reason = 'unverified', 'no independent observation'
        elif not strict or observed[decision] != required.get(decision):
            status, reason = 'unverified', 'strict evidence level not established'
        else:
            status, reason = 'supported', 'observation and required level match'
        r['claims'][decision] = dict(check=checks[decision], requires=required.get(decision),
                                     observed=observed.get(decision), status=status, reason=reason)
    return r


def main():
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('plan', type=Path)
    cmd.add_argument('--outcomes', type=Path, help='Independent JSON map of requested outcomes to required decision keys')
    cmd.add_argument('--require-supported', action='store_true', help='Require explicit outcomes and separately supplied evidence receipts for observations, guides and capabilities')
    cmd.add_argument('--release', action='store_true', help='Require independent support and matching plan_id and candidate_sha256 on plan, receipt document, all rows and read events')
    cmd.add_argument('--receipts', type=Path, help='Independent observer JSON receipts (never embedded in plan)')
    cmd.add_argument('--evidence-root', type=Path, help='Root of receipt-referenced artifacts')
    args = cmd.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding='utf8'), object_pairs_hook=unique_map)
        if args.outcomes:
            plan['outcomes'] = json.loads(args.outcomes.read_text(encoding='utf8'), object_pairs_hook=unique_map)
        require(not args.receipts or args.receipts.resolve() != args.plan.resolve(), 'receipt document must be separate from plan')
        receipt_doc = json.loads(args.receipts.read_text(encoding='utf8'), object_pairs_hook=unique_map) if args.receipts else None
        strict_mode = args.require_supported or args.release
        result = validate(plan, strict=strict_mode, receipts=receipt_doc, evidence_root=args.evidence_root, release=args.release)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        if strict_mode and result['independent_acceptance'] != 'accepted':
            raise SystemExit(1)
    except (KeyError, ValueError, OSError, TypeError, AttributeError) as error:
        cmd.error(str(error))


if __name__ == '__main__':
    main()
