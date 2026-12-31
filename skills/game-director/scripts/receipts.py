"""Validate separately supplied evidence receipts against exact checks, guides, capabilities and runs.

The caller must obtain these receipts independently of the plan author. This verifies
local bytes, observer separation, run linkage and bindings—not the honesty of the
observer or proof of human/device play. Never load a receipt from plan content itself.
Missing receipts remain unknown.
"""
import hashlib
import json
from pathlib import Path
import re
from route import BY_ID, CAPABILITY_DEFS, DIRECTOR, ROOT, require, resolve

LEVELS = {'artifact', 'trace', 'device', 'emulator', 'fixture', 'unit', 'live', 'human'}
RECEIPT_KEYS = {'observations', 'guides', 'capabilities', 'run_links', 'plan_id', 'candidate_sha256'}
SHA256_RE = re.compile(r'^[0-9a-f]{64}$')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def artifact(row, root):
    path = row.get('artifact')
    require(isinstance(path, str) and path.strip(), 'receipt missing artifact')
    relative = Path(path)
    require(not relative.is_absolute() and '..' not in relative.parts, 'receipt artifact must be relative')
    file = (root / relative).resolve()
    require(file.is_relative_to(root) and file.is_file(), 'receipt artifact missing/outside evidence root')
    sha = row.get('sha256')
    require(isinstance(sha, str) and digest(file) == sha, 'receipt artifact hash mismatch')
    return file


def _check_separate_observer(observer, forbidden_ids, label):
    require(isinstance(observer, str) and observer.strip(), f'{label} must name a separate observer')
    try:
        observer_id = resolve(observer)
    except ValueError:
        observer_id = observer
    require(observer_id not in forbidden_ids, f'{label} must name a separate observer')


def _load_trace_events(row, root):
    trace = artifact(row, root)
    run_id = row.get('run_id')
    require(isinstance(run_id, str) and run_id.strip(), 'guide receipt missing trace run')
    try:
        payload = json.loads(trace.read_text(encoding='utf8'))
    except (ValueError, UnicodeError) as e:
        raise ValueError('guide trace must be structured JSON') from e
    events = payload.get('events', []) if isinstance(payload, dict) else payload
    require(isinstance(events, list), 'guide trace must be structured JSON')
    return events, run_id


def _validate_binding_value(key, value, label):
    require(isinstance(value, str) and bool(value.strip()), f'{label} requires non-empty {key}')
    if key == 'candidate_sha256':
        require(bool(SHA256_RE.fullmatch(value)), f'{label} requires 64-char lowercase hex candidate_sha256')


def _check_entry_bindings(row, expected_bindings, label, *, release):
    for key, expected in expected_bindings.items():
        if release or key in row:
            _validate_binding_value(key, row.get(key), label)
            require(row[key] == expected, f'{label} {key} mismatch (reused receipt across plans/candidates)')


def collect(receipts, evidence_root, plan, active, guides, capabilities=None, *, release=False):
    capabilities = capabilities or {}
    if receipts is None:
        return {}, set(), set()
    require(isinstance(receipts, dict), 'invalid receipt document')
    require(evidence_root is not None, 'receipts need an evidence root')
    root = Path(evidence_root).resolve()
    require(root.is_dir(), 'invalid evidence root')
    require(set(receipts) <= RECEIPT_KEYS, 'unknown receipt category')

    # Plan and candidate revision bindings (mandatory for release-grade acceptance; validated whenever supplied).
    expected_bindings = {}
    for bind_key in ('plan_id', 'candidate_sha256'):
        plan_val = plan.get(bind_key)
        rec_val = receipts.get(bind_key)
        if release:
            _validate_binding_value(bind_key, plan_val, 'release plan')
            _validate_binding_value(bind_key, rec_val, 'release receipt')
            require(rec_val == plan_val, f'receipt {bind_key} mismatch (reused receipt across plans/candidates)')
            expected_bindings[bind_key] = plan_val
        elif plan_val is not None or rec_val is not None:
            _validate_binding_value(bind_key, plan_val, 'plan')
            _validate_binding_value(bind_key, rec_val, 'receipt')
            require(rec_val == plan_val, f'receipt {bind_key} mismatch')
            expected_bindings[bind_key] = plan_val

    run_links = receipts.get('run_links', {})
    require(
        isinstance(run_links, dict)
        and all(
            isinstance(k, str) and k.strip() and isinstance(v, list) and all(isinstance(x, str) and x.strip() for x in v)
            for k, v in run_links.items()
        ),
        'invalid run_links mapping',
    )

    observations = receipts.get('observations', {})
    reads = receipts.get('guides', {})
    cap_reads = receipts.get('capabilities', {})
    require(isinstance(observations, dict) and set(observations) <= active.keys(), 'unassigned evidence receipt')
    require(isinstance(reads, dict) and set(reads) <= guides.keys(), 'unassigned guide receipt')
    require(isinstance(cap_reads, dict) and set(cap_reads) <= capabilities.keys(), 'unassigned capability receipt')

    rows = (plan.get('review') or {}).get('observations', {})
    observed = {}
    obs_runs = {}
    for k, row in observations.items():
        require(isinstance(row, dict), 'invalid observation receipt')
        require(k in rows, 'receipt without claimed observation')
        _check_entry_bindings(row, expected_bindings, f'observation receipt ({k})', release=release)
        claim = rows[k]
        _check_separate_observer(row.get('observer'), {k, active[k]}, 'observation receipt')
        require(
            row.get('check') == plan['checks'][k]
            and row.get('status') == claim.get('status')
            and row.get('level') == claim.get('level')
            and row.get('evidence') == claim.get('evidence'),
            'observation receipt claim mismatch',
        )
        if claim.get('corrected'):
            require(row.get('control') == claim.get('control'), 'receipt regression control mismatch')
        require(row['level'] in LEVELS, 'unrecognized observation level')
        require(row['status'] in ('pass', 'fail'), 'only resolved observations can be receipted')
        artifact(row, root)
        if row['level'] in ('device', 'emulator'):
            require(isinstance(row.get('device'), str) and row['device'].strip(), 'device receipt must identify observed device')
            require(
                row.get('device_kind') == ('physical' if row['level'] == 'device' else 'emulated'),
                'device provenance mismatch',
            )
        if release or row['level'] in ('trace', 'live', 'human', 'device', 'emulator'):
            require(isinstance(row.get('run_id'), str) and row['run_id'].strip(), 'receipt must identify observed run')
        if row.get('run_id') is not None:
            require(isinstance(row['run_id'], str) and row['run_id'].strip(), 'invalid observation run_id')
            obs_runs[k] = row['run_id']
        if row['level'] == 'live':
            require(isinstance(row.get('deployment'), str) and row['deployment'].strip(), 'live receipt must identify deployment')
        if row['level'] == 'human':
            require(isinstance(row.get('method'), str) and row['method'].strip(), 'human receipt must identify observation method')
        observed[k] = row['level']

    guide_runs = {}
    for guide, row in reads.items():
        require(isinstance(row, dict), 'invalid guide receipt')
        require(row.get('guide') == guide, 'guide receipt mismatch')
        _check_entry_bindings(row, expected_bindings, f'guide receipt ({guide})', release=release)
        forbidden = {guide}
        if guide in BY_ID:
            forbidden.add(BY_ID[guide])
        _check_separate_observer(row.get('observer'), forbidden, 'guide receipt')
        guide_path = (ROOT.parent / guides[guide]).resolve()
        # Reject entry SKILL.md substitutions: receipt must match the actual playbook/recipe file.
        require(guide_path.is_file() and row.get('guide_sha256') == digest(guide_path), 'guide revision mismatch')
        events, run_id = _load_trace_events(row, root)
        require(
            any(
                isinstance(e, dict)
                and e.get('event') == 'guide_read'
                and e.get('guide') == guide
                and e.get('guide_sha256') == row['guide_sha256']
                and e.get('run_id') == run_id
                and (not release or all(e.get(k) == v for k, v in expected_bindings.items()))
                for e in events
            ),
            'guide read unknown: matching trace event missing',
        )
        guide_runs[guide] = run_id

    cap_runs = {}
    for cap_id, row in cap_reads.items():
        require(isinstance(row, dict), 'invalid capability receipt')
        require(row.get('capability') == cap_id, 'capability receipt mismatch')
        _check_entry_bindings(row, expected_bindings, f'capability receipt ({cap_id})', release=release)
        owner = CAPABILITY_DEFS[cap_id]['owner']
        forbidden = {owner}
        if owner in BY_ID:
            forbidden.add(BY_ID[owner])
        _check_separate_observer(row.get('observer'), forbidden, 'capability receipt')
        cap_path = (ROOT.parent / capabilities[cap_id]).resolve()
        require(cap_path.is_file() and row.get('capability_sha256') == digest(cap_path), 'capability revision mismatch')
        events, run_id = _load_trace_events(row, root)
        require(
            any(
                isinstance(e, dict)
                and (
                    (
                        e.get('event') == 'capability_read'
                        and e.get('capability') == cap_id
                        and e.get('capability_sha256') == row['capability_sha256']
                    )
                    or (
                        e.get('event') == 'guide_read'
                        and e.get('guide') == cap_id
                        and e.get('guide_sha256') == row['capability_sha256']
                    )
                )
                and e.get('run_id') == run_id
                and (not release or all(e.get(k) == v for k, v in expected_bindings.items()))
                for e in events
            ),
            'capability read unknown: matching trace event missing',
        )
        cap_runs[cap_id] = run_id

    # Verify explicit run linkage whenever an observation specifies a run_id.
    for decision_key, obs_run in obs_runs.items():
        owner = active[decision_key]
        allowed = {obs_run, *run_links.get(obs_run, [])}
        if owner in guide_runs:
            require(
                guide_runs[owner] in allowed,
                f'unlinked guide and observation runs for {decision_key}: {guide_runs[owner]} vs {obs_run}',
            )
        for cap_id, cap_run in cap_runs.items():
            cap_owner = CAPABILITY_DEFS[cap_id]['owner']
            if cap_owner == DIRECTOR and DIRECTOR in guide_runs:
                require(guide_runs[DIRECTOR] in allowed, 'unlinked analysis guide and observation runs')
            if cap_owner in (owner, DIRECTOR):
                require(
                    cap_run in allowed,
                    f'unlinked capability and observation runs for {cap_id}: {cap_run} vs {obs_run}',
                )

    return observed, set(reads), set(cap_reads)
