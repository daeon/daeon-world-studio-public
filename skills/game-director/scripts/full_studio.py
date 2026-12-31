#!/usr/bin/env python3
"""Daeon 7.0. Survey the studio and prepare a reversible plan without dispatch or approval."""
import argparse
import json
from pathlib import Path
from skill_router.bridge import adaptive, planner, read, require
from skill_router.intelligence import AMBITIONS, assemble


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('question', nargs='?')
    p.add_argument('--brief', type=Path, help='Adaptive analysis JSON, including protected controls and observations')
    p.add_argument('--record', type=Path, help='Read one project history, never save automatically')
    p.add_argument('--project', choices=sorted(planner.PROFILES))
    p.add_argument('--mode', type=str.lower, choices=['auto', *adaptive.MODES])
    p.add_argument('--ambition', choices=AMBITIONS)
    p.add_argument('--only', action='append')
    p.add_argument('--max-bytes', type=int)
    p.add_argument('--max-team', type=int)
    p.add_argument('--weights', type=Path, help='JSON map of provisional creative impact weights')
    p.add_argument('--utilization', action='store_true', help='Include every survey row, reading extracts and full plan')
    p.add_argument('--exhaustive', action='store_true', help='Also read the full eligible catalog within budget')
    p.add_argument('--json', action='store_true', help='JSON is the default')
    a = p.parse_args()
    try:
        require(bool(a.question) != bool(a.brief), 'choose a question or --brief')
        brief = read(a.brief) if a.brief else {'question': a.question}
        require(isinstance(brief, dict), 'expected a brief object')
        for key in ('only', 'mode', 'max_bytes'):
            if getattr(a, key) is not None:
                brief[key] = getattr(a, key)
        record = read(a.record) if a.record else None
        weights = read(a.weights) if a.weights else None
        require(not a.record or isinstance(record, dict), 'expected a project record object')
        require(not a.weights or isinstance(weights, dict), 'expected a weight map')
        result = assemble(brief, record=record, weights=weights, project=a.project, ambition=a.ambition,
                          max_team=a.max_team, utilization=a.utilization, exhaustive=a.exhaustive)
        print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    except (ValueError, TypeError, KeyError, OSError) as e:
        p.error(str(e))


if __name__ == '__main__':
    main()
