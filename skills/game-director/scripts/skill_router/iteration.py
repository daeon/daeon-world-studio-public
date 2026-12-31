"""Plan the next experiment from a caller-supplied project record. Never approve a build."""
from unicodedata import normalize

from .bridge import native, require
from receipts import LEVELS

REQUIRED = {'project', 'build', 'goal', 'authors', 'protect'}
OPTIONAL = {'feedback', 'alternatives', 'requires', 'limit', 'attempts'}
OBSERVATION = {'build', 'idea', 'reviewer', 'level', 'result', 'control', 'evidence'}


def _text(x):
    return isinstance(x, str) and bool(x.strip()) and x == x.strip()


def _key(s):
    return ' '.join(normalize('NFKC', s).casefold().split())


def _identity(name):
    key = _key(name)
    tag = native.normalized(key)
    require(tag not in native.AMBIGUOUS_INDEX, 'use an unambiguous reviewer or author identity')
    return native.NAMES.get(tag, key)


def _labels(data, key, required=False):
    values = data.get(key, [])
    require(isinstance(values, list) and all(_text(s) for s in values), key + ' needs clean strings')
    require(not required or values, key + ' cannot be empty')
    require(len(set(map(_key, values))) == len(values), 'duplicate entry in ' + key)
    return list(values)


def iterate(record=None):
    """Read one project and goal. Evidence is a declaration, never an independent receipt."""
    if record is None:
        return dict(project=None, build=None, goal=None, protect=[], feedback=[], alternatives=[],
                    decision='plan', reason='No project history supplied.',
                    next='Use the current brief. Establish the reference build and protected action.',
                    remaining=0, review={'stage': 'independent', 'status': 'pending'}, writes={})
    require(isinstance(record, dict) and REQUIRED <= record.keys() <= REQUIRED | OPTIONAL,
            'expected one project record with project, build, goal, authors and protect')
    require(all(_text(record[k]) for k in ('project', 'build', 'goal')), 'missing project, build or goal')
    authors = _labels(record, 'authors', True)
    excluded = {_identity(name) for name in authors}
    protect = _labels(record, 'protect', True)
    feedback = _labels(record, 'feedback')
    alternatives = _labels(record, 'alternatives')
    levels = _labels(record, 'requires', True) if 'requires' in record else ['human']
    require(set(levels) <= LEVELS, 'unknown evidence level')
    limit = record.get('limit', 3)
    require(type(limit) is int and 1 <= limit <= 5, 'limit must be an integer from 1 to 5')
    rows = record.get('attempts', [])
    require(isinstance(rows, list), 'attempts must be a list')
    builds, current, authorship = {}, [], []
    for row in rows:
        require(isinstance(row, dict) and row.keys() == OBSERVATION and all(_text(v) for v in row.values()),
                'invalid observation fields')
        require(row['level'] in LEVELS, 'unknown observation level')
        require(row['result'] in ('better', 'same', 'worse', 'unclear'), 'unknown comparison')
        require(row['control'] in ('preserved', 'regressed', 'unknown'), 'unknown control')
        build, idea = row['build'], row['idea']
        require(builds.setdefault(build, idea) == idea, 'one treatment per build')
        if build == record['build']:
            current.append(dict(row))
            if _identity(row['reviewer']) in excluded:
                authorship.append(row['reviewer'])

    tried = set(map(_key, builds.values()))
    unused = [v for v in alternatives if _key(v) not in tried]
    remaining = max(0, limit - len(builds))
    missing = [level for level in levels if not any(
        r['level'] == level and _identity(r['reviewer']) not in excluded for r in current)]
    review = dict(stage='independent', status='pending', excluded_authors=authors, requires=levels,
                  missing_levels=missing, author_reports=sorted(set(authorship)),
                  reference='references/strict-evidence.md',
                  instruction='Bind the same candidate and checks to independent receipts. Run the strict release check.')
    summary = dict(project=record['project'], build=record['build'], goal=record['goal'],
                   protect=protect, feedback=feedback, alternatives=unused, remaining=remaining,
                   history=[dict(row) for row in rows], stale_builds=[b for b in builds if b != record['build']],
                   review=review, writes={})

    def advise(decision, reason, action):
        return dict(summary, decision=decision, reason=reason, next=action)

    if not rows:
        action = ('Compare the baseline with ' + unused[0] if unused else
                  'Propose two contrasting treatments and test the stronger one against the baseline.')
        return advise('plan', 'No comparisons recorded for this goal.', action)
    if not current:
        return advise('recheck', 'Only earlier builds have observations.',
                      'Repeat the comparison and protected checks on the current build.')
    if any(r['control'] == 'regressed' for r in current):
        return advise('stop', 'A protected behavior reportedly regressed.',
                      'Keep the baseline. Isolate the regression before any further expansion.')
    if authorship:
        return advise('recheck', 'An author supplied a current review.',
                      'Separate author notes from independent comparisons. Request a different observer.')
    if any(r['control'] == 'unknown' or r['result'] == 'unclear' for r in current):
        return advise('recheck', 'An outcome or protected control is unresolved.',
                      'Repeat the ambiguous passage alongside an unchanged control.')
    if missing:
        return advise('recheck', 'Missing evidence for ' + ', '.join(missing) + '.',
                      'Obtain independent observations at the missing levels on this build.')
    results = {r['result'] for r in current}
    if len(results) != 1:
        return advise('recheck', 'Observations disagree.',
                      'Reconcile the tested route, baseline, inputs and claim before choosing a winner.')
    if 'better' in results:
        return advise('handoff', 'Reported improvement with declared controls preserved.',
                      review['instruction'])
    if not remaining or not unused:
        return advise('stop', 'Trial limit reached.' if not remaining else 'No untried alternative.',
                      'Keep the baseline. Reconsider the direction before spending another trial.')
    return advise('revise', 'The current treatment did not improve the goal.',
                  'Test a different treatment on a new build under the same controls. Try ' + unused[0])
