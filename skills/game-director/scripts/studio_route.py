"""Project the decision compiler onto eight discovery studios with typed resource locators."""
import argparse
import json
from route import (
    CATALOG,
    CAPABILITY_DEFS,
    MODES,
    compile_route,
    resource_locator,
)

GROUPS = CATALOG['studios']


def studio_route(keys, mode='design', budget=3, workflows=None, *, compat=None, explain=False):
    route = compile_route(keys, mode, budget, workflows, compat=compat, explain=explain)
    by_studio = {}
    for role, guide in route['guides'].items():
        studio = CATALOG['roles'][role]['studio']
        loc = resource_locator(role)
        by_studio.setdefault(studio, []).append({
            'role': role,
            'playbook': guide,
            'package_path': loc['package_path'],
        })

    if route.get('status') != 'disambiguate':
        paths = set(route.get('capability_guides', ()))
        cap_ids = sorted(cid for cid, cap in CAPABILITY_DEFS.items() if cap['path'] in paths)
        for cid in cap_ids:
            cap = CAPABILITY_DEFS[cid]
            studio = cap['studio']
            for row in by_studio.get(studio, []):
                if row['role'] == cap['owner']:
                    row.setdefault('capabilities', []).append(cap['path'])
                    row.setdefault('capability_ids', []).append(cid)

    out = {
        'lead_studio': CATALOG['roles'][route['lead']]['studio'],
        'studios': [
            {'entry': s, 'title': GROUPS[s]['title'], 'playbooks': p}
            for s, p in by_studio.items()
        ],
        'decision_route': route,
    }
    if explain:
        out['required_resources'] = route.get('required_resources', [])
        out['lead_rule'] = route.get('lead_rule')
        out['lead_reason'] = route.get('lead_reason')
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('keys', nargs='+')
    p.add_argument('--mode', choices=MODES, default='design')
    p.add_argument('--budget', type=int, default=3)
    p.add_argument('--compat', choices=('v4',), default=None)
    p.add_argument('--explain', action='store_true')
    a = p.parse_args()
    try:
        print(json.dumps(
            studio_route(a.keys, a.mode, a.budget, compat=a.compat, explain=a.explain),
            indent=2,
            ensure_ascii=False,
        ))
    except ValueError as e:
        p.error(str(e))
