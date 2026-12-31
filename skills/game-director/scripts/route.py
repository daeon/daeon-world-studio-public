"""Compile decisions, titles, capabilities or codenames into a single scoped plan. No network or engine dependencies."""
import argparse
from catalog import normalized, validate_inventory
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRECTOR = 'game-director'
CATALOG = json.loads((ROOT / 'references/role-catalog.json').read_text(encoding='utf8'))
validate_inventory(CATALOG)
MODES = ('explore', 'design', 'audit', 'build', 'test')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


# Single runtime source of truth: derive ROLES, REG, AUTHORITY, CAPABILITIES, and LEAD_RULES from role-catalog.json.
ROLES = {ident: row['identity'] for ident, row in CATALOG['roles'].items()}
_REG_UNORDERED = {
    row['decision']['key']: [ident, row['decision']['domain'], row['decision']['deliverable']]
    for ident, row in CATALOG['roles'].items()
    if row['decision'] is not None
}
REG = {key: _REG_UNORDERED[key] for key in CATALOG['decision_order']}
AUTHORITY = {
    row['decision']['key']: row['authority']
    for row in CATALOG['roles'].values()
    if row['decision'] is not None
}
AUTHORITY['host'] = {'write_classes': ['state', 'event', 'policy', 'view'], 'read_view': False}
BY_ID = {row[0]: key for key, row in REG.items()}
require(len(BY_ID) == len(REG) and DIRECTOR not in BY_ID, 'duplicate owner')
require(set(ROLES) == set(BY_ID) | {DIRECTOR}, 'role directory mismatch')

CAPABILITY_DEFS = CATALOG.get('capabilities', {})
AMBIGUOUS_DEFS = CATALOG.get('ambiguous_aliases', {})
LEAD_RULES = CATALOG.get('lead_rules', {})
RESOURCES = CATALOG.get('resources', {})


def _build_aliases(roles, capabilities):
    result = {}
    cap_index = {}
    for ident, record in roles.items():
        names = [ident, record['title'], record['codename'], BY_ID.get(ident, ident), *record.get('aliases', [])]
        for name in names + [n.replace('&', ' ') for n in names if '&' in n]:
            key = normalized(name)
            require(key and result.get(key, ident) == ident, 'ambiguous role: ' + name)
            result[key] = ident
    for cap_id, cap in capabilities.items():
        owner = cap['owner']
        names = [cap_id, cap['title'], *cap.get('aliases', [])]
        for name in names:
            key = normalized(name)
            require(key and result.get(key, owner) == owner, 'ambiguous capability: ' + name)
            result[key] = owner
            require(cap_index.get(key,cap_id)==cap_id, 'duplicate capability alias: '+key)
            cap_index[key] = cap_id
    return result, cap_index


def aliases(roles):
    result, _ = _build_aliases(roles, {})
    return result


NAMES, CAPABILITY_ALIASES = _build_aliases(ROLES, CAPABILITY_DEFS)
AMBIGUOUS_INDEX = {normalized(label): (label, spec) for label, spec in AMBIGUOUS_DEFS.items()}
# Legacy map kept for compatibility with external callers inspecting path strings by normalized alias.
CAPABILITIES = {alias: CAPABILITY_DEFS[cap_id]['path'] for alias, cap_id in CAPABILITY_ALIASES.items()}


def resolve(value, compat=None):
    key = normalized(value)
    if key in AMBIGUOUS_INDEX:
        label, spec = AMBIGUOUS_INDEX[key]
        if compat == 'v4':
            return spec['v4_compat_owner']
        raise ValueError(f"ambiguous alias '{label}': {spec['reason']}")
    require(key in NAMES, 'unknown decision or role: ' + value)
    return NAMES[key]


def resolve_capability(value, compat=None):
    """Return canonical capability ID if the input explicitly targets a capability, else None."""
    key = normalized(value)
    if key in AMBIGUOUS_INDEX:
        label, spec = AMBIGUOUS_INDEX[key]
        if compat == 'v4':
            return spec['v4_compat_capability']
        raise ValueError(f"ambiguous alias '{label}': {spec['reason']}")
    return CAPABILITY_ALIASES.get(key)


def title(ident):
    return ROLES[ident]['title'] if ident else None


def resource_locator(res_id):
    """Return logical (studio, package_path) locator for any role or capability resource."""
    if res_id in RESOURCES:
        return dict(id=res_id, **RESOURCES[res_id])
    raise ValueError('unknown resource: ' + res_id)


def _select_lead(active, selected, workflows):
    units = {REG[k][1] for k in active}
    world_allowed = set(LEAD_RULES.get('world_led_allowed_decisions', [
        'world', 'art', 'form', 'shader', 'environment',
        'cinematography', 'asset', 'bake', 'audio',
    ]))
    if units == {'asset'}:
        return REG['asset'][0], 'asset_unit', 'Texture Baking is a recipe in 3D Asset Studio.'
    if len(active) == 1:
        only = next(iter(active))
        return REG[only][0], 'single_decision', f'Single active decision ({only}) keeps its owner as lead.'
    if (
        REG['world'][0] in selected
        and active <= world_allowed
        and (workflows is None or len(workflows) == 1)
    ):
        return REG['world'][0], 'explicit_world_scene_lead', 'World Art Director explicitly selected across scene-adjacent craft decisions.'
    if units == {'scene'} and 'world' in active:
        return REG['world'][0], 'scene_unit_with_world', 'Scene-only work including world composition stays with World Art Director.'
    for rule in LEAD_RULES.get('pair_overrides', []):
        if active == set(rule['decisions']):
            return REG[rule['lead_decision']][0], rule['id'], rule['reason']
    return DIRECTOR, 'default_world_architect', 'Mixed or cross-domain decisions escalate to World Architect.'


def compile_route(keys, mode='design', budget=3, workflows=None, *, compat=None, explain=False):
    require(mode in MODES, 'unknown mode')
    require(type(budget) is int and budget >= 0, 'invalid review budget')
    require(isinstance(keys, (list, tuple)) and keys and all(isinstance(x, str) for x in keys), 'expected decision keys')
    require(workflows is None or isinstance(workflows, dict), 'workflows must be a mapping')
    require(compat in (None, 'v4'), 'unsupported compatibility mode')

    if compat != 'v4':
        ambiguous_hits = []
        seen_amb = set()
        for raw in keys:
            norm = normalized(raw)
            if norm in AMBIGUOUS_INDEX and norm not in seen_amb:
                seen_amb.add(norm)
                label, spec = AMBIGUOUS_INDEX[norm]
                ambiguous_hits.append({
                    'input': raw,
                    'alias': label,
                    'reason': spec['reason'],
                    'candidates': [
                        {
                            'capability': cid,
                            'title': CAPABILITY_DEFS[cid]['title'],
                            'owner': CAPABILITY_DEFS[cid]['owner'],
                            'studio': CAPABILITY_DEFS[cid]['studio'],
                            'package_path': CAPABILITY_DEFS[cid]['package_path'],
                            'trigger': CAPABILITY_DEFS[cid]['trigger'],
                        }
                        for cid in spec['candidates']
                    ],
                    'handoff_pair': spec.get('handoff_pair', spec['candidates']),
                    'v4_compat_owner': spec['v4_compat_owner'],
                })
        if ambiguous_hits:
            result = dict(
                lead=DIRECTOR,
                lead_title=title(DIRECTOR),
                lead_codename=ROLES[DIRECTOR]['codename'],
                mode=mode,
                budget=budget,
                status='disambiguate',
                assignments=[],
                disambiguate=ambiguous_hits,
                guides={DIRECTOR: ROLES[DIRECTOR].get('guide', DIRECTOR + '/SKILL.md')},
            )
            if explain:
                result.update(
                    lead_rule='ambiguous_alias_disambiguation',
                    lead_reason=ambiguous_hits[0]['reason'],
                    required_resources=[resource_locator(DIRECTOR)],
                    rule_trace=['ambiguous_alias_disambiguation'],
                )
            return result

    selected = {resolve(k, compat=compat) for k in keys}
    cap_ids = sorted({cid for k in keys for cid in [resolve_capability(k, compat=compat)] if cid})
    active = {BY_ID[ident] for ident in selected if ident != DIRECTOR}
    rule_trace = []

    if not active:
        result = dict(
            lead=DIRECTOR,
            lead_title=title(DIRECTOR),
            lead_codename=ROLES[DIRECTOR]['codename'],
            mode=mode,
            budget=budget,
            status='triage',
            assignments=[],
            guides={DIRECTOR: ROLES[DIRECTOR].get('guide', DIRECTOR + '/SKILL.md')},
        )
        # Analysis methods require a read, never an extra simulation writer.
        if cap_ids:
            result['capability_guides'] = sorted(CAPABILITY_DEFS[c]['path'] for c in cap_ids)
        if explain:
            if cap_ids:
                result['capability_ids'] = cap_ids
            result.update(
                lead_rule='director_triage',
                lead_reason='Director-only request stays in triage until concrete decisions are chosen.',
                required_resources=[resource_locator(k) for k in [DIRECTOR, *cap_ids]],
                rule_trace=['director_triage'],
            )
        return result

    # Art direction is not a tax on every pair of scene-adjacent specialists.
    # Auto-assign composition for an integrated art/environment or form/material
    # decision. Explicit independent workflows own their declared scope.
    compose = LEAD_RULES.get('scene_auto_compose', {})
    scene_domain = compose.get('domain', 'scene')
    scene = {k for k in active if REG[k][1] == scene_domain}
    any_of = set(compose.get('any_of', ['art', 'environment']))
    all_of_sets = [set(s) for s in compose.get('all_of_sets', [['form', 'shader']])]
    if workflows is None and len(scene) >= compose.get('min_scene_decisions', 2) and (
        (scene & any_of) or any(pair <= scene for pair in all_of_sets)
    ):
        target_dec = compose.get('add_decision', 'world')
        if target_dec not in active:
            active.add(target_dec)
            rule_trace.append(compose.get('id', 'scene_auto_compose'))

    lead, lead_rule, lead_reason = _select_lead(active, selected, workflows)
    rule_trace.append(lead_rule)

    owners = {k: v[0] for k, v in REG.items() if k in active}
    require(len(set(owners.values())) == len(owners), 'registry repeats a specialist')
    assignments = []
    for k, owner in owners.items():
        parent = lead
        if REG[k][1] == 'scene' and 'world' in owners and k != 'world':
            parent = owners['world']
        if k == 'bake' and 'asset' in owners:
            parent = owners['asset']
        assignments.append(dict(
            decision=k,
            owner=owner,
            owner_title=title(owner),
            codename=ROLES[owner]['codename'],
            deliverable=REG[k][2],
            reports_to=None if owner == lead else parent,
            reports_to_title=None if owner == lead else title(parent),
        ))

    # Resolve guides once, including the lead even if it has no assignment.
    guide_ids = [lead, *owners.values()]
    if 'bake' in active:
        guide_ids.insert(1, REG['asset'][0])
    if any(CAPABILITY_DEFS[k]['owner'] == DIRECTOR for k in cap_ids):
        guide_ids.append(DIRECTOR)
    guides = {i: ROLES[i].get('guide', i + '/SKILL.md') for i in guide_ids}
    extras = sorted({CAPABILITY_DEFS[cid]['path'] for cid in cap_ids})
    result = dict(
        **({'capability_guides': extras} if extras else {}),
        lead=lead,
        lead_title=title(lead),
        lead_codename=ROLES[lead]['codename'],
        mode=mode,
        budget=budget,
        assignments=assignments,
        guides=guides,
    )
    if explain:
        seen_res = []
        for gid in guides:
            seen_res.append(resource_locator(gid))
        for cid in cap_ids:
            seen_res.append(resource_locator(cid))
        result.update(
            lead_rule=lead_rule,
            lead_reason=lead_reason,
            capability_ids=cap_ids,
            required_resources=seen_res,
            rule_trace=rule_trace,
        )
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('keys', nargs='+', help='Decision key, role title, capability, codename or stable identifier')
    p.add_argument('--mode', choices=MODES, default='design')
    p.add_argument('--budget', type=int, default=3)
    p.add_argument('--compat', choices=('v4',), default=None, help='Use v4 alias compatibility mode')
    p.add_argument('--explain', action='store_true', help='Include winning lead rule and typed required resources')
    opts = p.parse_args()
    try:
        print(json.dumps(
            compile_route(opts.keys, opts.mode, opts.budget, compat=opts.compat, explain=opts.explain),
            indent=2,
            ensure_ascii=False,
        ))
    except ValueError as e:
        p.error(str(e))


if __name__ == '__main__':
    main()
