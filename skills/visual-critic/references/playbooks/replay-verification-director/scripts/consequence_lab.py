"""Run paired synthetic tests for consequences, witnesses and the player's decision window."""
import argparse
import json
import sys

import consequence_world
import consequence_view
from consequence_chain import chain

CASES = {**consequence_world.CASES, **consequence_view.CASES, 'crossing': chain}


def encode(value):
    return json.dumps(value, allow_nan=False, sort_keys=True)


def run(names=()):
    results, failures = {}, {}
    for name in dict.fromkeys(names or CASES):
        trial = CASES[name]
        try:
            case = trial()
            if encode(case) != encode(trial()):
                raise ValueError('non-repeating result')
            if any(case.get(key) is None for key in ('baseline', 'variant', 'fault')):
                raise ValueError('missing comparison')
            if not isinstance(case.get('decision'), str) or not case['decision'].strip():
                raise ValueError('missing decision')
            checks = case.get('checks')
            if not isinstance(checks, dict) or len(checks) < 2 or 'fault_detected' not in checks:
                raise ValueError('missing control or fault detector')
            rejected = [key for key, value in checks.items() if value is not True]
            if rejected:
                failures[name] = rejected
            results[name] = case
        except (TypeError, ValueError, KeyError, AttributeError) as error:
            failures[name] = [str(error)]
    return dict(scope='Synthetic comparisons only. Verify timing, perception and performance in the target build.',
                repeats=2, cases=results, failures=failures)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--list', action='store_true', help='Show the available experiments')
    parser.add_argument('cases', nargs='*', help='Select experiments by name. Default runs all.')
    args = parser.parse_args(argv)
    for name in args.cases:
        if name not in CASES:
            parser.error(f'Unknown case {name}. Choose from {", ".join(CASES)}.')
    if args.list:
        print('\n'.join(CASES))
        return 0
    report = run(args.cases)
    print(json.dumps(report, allow_nan=False, indent=2))
    return int(bool(report['failures']))


if __name__ == '__main__':
    sys.exit(main())
