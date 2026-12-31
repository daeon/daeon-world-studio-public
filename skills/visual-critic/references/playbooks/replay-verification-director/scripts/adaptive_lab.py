"""Run controlled changes to an analysis brief through the real offline selector."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / 'game-director/scripts'))
from adaptive import MODES, analyze
from analysis_index import record

# Expected outcomes are fixed independently of the catalog's mapping table.
# The alternate observations describe a cause without naming a guide.
CASES = (
    ('Turn', 'The camera turns late.', 'gameplay-camera',
     'The first steering sample was discarded before it reached the simulation.', 'runtime'),
    ('Landing', 'The landing feels floaty.', 'physical-performance-director',
     'The courier falls through the deck before the pose changes.', 'simulation'),
    ('Bell', 'I can hear the bell through solid rock.', 'acoustic-propagation',
     'The event is intact. The isolated sound is clear but music masks the onset.', 'audio'),
    ('Heat', 'The phone slows after several minutes.', 'performance',
     'The frame budget recovers when only the compute dispatch is bypassed.', 'gpu'),
    ('Approach', 'The district has no visible landmark.', 'world',
     'The follow view clips the tower in a turn. It is present on the same path.', 'gameplay-camera'),
    ('Surface', 'The shadows flicker when I move.', 'temporal-stability-director',
     'The defect is visible at rest on the raw bake map.', 'bake'),
    ('Plaza', 'The market feels empty.', 'environment',
     'A cutscene advances past the gathering. The crowd is present during play.', 'cinematography'),
    ('Controls', 'The tutorial keeps repeating.', 'adaptive-tutorial-director',
     'The action is correct but each tap is ignored during the transition.', 'runtime'),
    ('Zoom', 'The fisheye makes the edge unreadable.', 'optical-simulation-director',
     'The score is cut off before projection at this viewport width.', 'interface'),
    ('Gesture', 'There are accidental taps in landscape.', 'mobile-ergonomics-director',
     'The intended action is accepted but there is no feedback.', 'interaction-feedback-director'),
    ('Progress', 'The upgrade cost seems too high.', 'progression',
     'With all costs removed, the route is still repetitive.', 'intrinsic'),
    ('Arrival', 'The footsteps are inaudible.', 'audio',
     'The ground contact event is missing because the feet pass through walls.', 'simulation'),
    ('Capture', 'The point cloud has a gap.', 'splat',
     'The same scene is complete with tile loading disabled for the crossing.', 'streaming'),
    ('Route', 'The landmark disappears into the fog.', 'atmosphere',
     'With the sky turned off the effect survives until bloom is disabled.', 'rendering'),
    ('Seed', 'What can we learn from this procedural film?', 'procedural-film-director',
     'A replay of the same seed diverges before the reveal.', 'replay'),
    ('Warning', 'The warning is lost with reduced motion.', 'accessibility-director',
     'The moving and stationary trials both show a gesture rejected on the same tick.', 'runtime'),
)


def run(details=False):
    rows, failures = [], []
    for label, question, initial, change, expected in CASES:
        for mode in MODES:
            context = dict(question=question, mode=mode, protect=['Same build, input and reference path'])
            event = dict(id='B', source=label + ' synthetic contrast', level='fixture', text=change)
            base = analyze(context)
            variant = analyze(dict(context, observations=[event]))
            repeat = analyze(context)
            checks = dict(
                prior=base['selection'][:1] == [initial],
                update=variant['selection'][:1] == [expected],
                control=base == repeat and variant['protect'] == base['protect'],
                evidence=variant['evidence'][0]['source'] == event['source'],
                mode=variant['mode'] == base['mode'] == mode,
                reversal=bool(variant['experiment'] and variant['reconsider']),
                depth=(len(variant['selection']) <= (1 if mode == 'quick' else 2)))
            if not all(checks.values()):
                failures.append(dict(case=label, mode=mode, failed=[k for k in checks if not checks[k]],
                                     got=[base['selection'], variant['selection']], expected=[initial, expected]))
            if details:
                rows.append(dict(case=label, question=question, mode=mode, observation=change,
                                 expected=[initial, expected], before=base['selection'], after=variant['selection'],
                                 initial=base['experiment'], initial_bytes=base['context']['bytes'],
                                 context_bytes=variant['context']['bytes'], experiment=variant['experiment'],
                                 stop=variant['stop'], checks=checks))
    result = dict(cases=len(CASES), modes=list(MODES), pairs=len(CASES)*len(MODES),
                  repeated_controls=len(CASES)*len(MODES), failures=failures,
                  scope='Synthetic routing contrasts. No live dispatch, player or game measurements.')
    if details:
        result['comparisons'] = rows
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--details', action='store_true')
    p.add_argument('--html', type=Path, help='Create a new self-contained interactive comparison')
    args = p.parse_args()
    result = run(args.details or args.html)
    if args.html and not result['failures']:
        try:
            html = (Path(__file__).resolve().parents[1] / 'references/adaptive-view.html').read_text(encoding='utf8')
            keys = {k for r in result['comparisons'] for k in r['before'] + r['after']}
            data = dict(result, titles={k: record(k)[0] for k in sorted(keys)})
            payload = json.dumps(data, ensure_ascii=False).replace('<', r'\u003c')
            with args.html.open('x', encoding='utf8') as f:
                f.write(html.replace('__DATA__', payload))
        except OSError as exc:
            p.error(str(exc))
    if not args.details:
        result.pop('comparisons', None)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(bool(result['failures']))


if __name__ == '__main__':
    raise SystemExit(main())
