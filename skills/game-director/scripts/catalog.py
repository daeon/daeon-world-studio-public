"""Generate/check compatibility views from one typed role catalog and one exact-prompt corpus."""
import argparse
import re
from html import unescape
from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT.parent
REFERENCES = ROOT / 'references'
CLASSES = {'state', 'event', 'policy', 'view'}
RESOURCE_KINDS = {'playbook', 'recipe', 'capability'}


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def normalized(value):
    require(isinstance(value, str) and value.strip(), 'expected a role name')
    raw = unescape(value).strip().casefold()
    require(raw, 'expected a role name')
    if raw[0] in ('@', '$'):
        raw = raw[1:]
    for prefix in ('daeon-world-studio:', 'daeon-game-studio:', 'daeon-world-builder:'):
        if raw.startswith(prefix):
            raw = raw[len(prefix):]
            break
    words = re.sub(r'[-_ ]+', ' ', raw.replace('&', ' and ')).strip().split()
    return ' '.join(words)


def _descriptors(source):
    """Derive all package locators from each owner's one declared guide."""
    resources = {}
    for ident, row in source['roles'].items():
        studio = row['studio']
        path = row['identity']['guide']
        require(path.startswith(studio+'/'), 'guide outside studio')
        kind = 'recipe' if ident == 'blender-texture-bake' else 'playbook'
        resources[ident] = dict(kind=kind,owner=ident,studio=studio,path=path,
            package_path=path[len(studio)+1:],required_receipt=True)
    for ident, cap in source['capabilities'].items():
        owner = cap['owner']
        require(owner in source['roles'] and ident not in resources,'invalid owner or duplicate capability')
        studio = source['roles'][owner]['studio']
        rel = cap['package_path']
        resources[ident] = dict(kind='capability',owner=owner,studio=studio,
            path=studio+'/'+rel,package_path=rel,required_receipt=cap['required_receipt'])
    return resources


def validate_inventory(doc):
    """Reject divergent routing, retrieval and evidence views before dispatch."""
    resources = _descriptors(doc)
    require(doc['resources']==resources, 'resource locator, owner or receipt policy drift')
    paths = set()
    aliases = {}
    def claim(spelling, ident):
        key = normalized(spelling)
        require(key and aliases.setdefault(key,ident)==ident, 'alias collision: '+spelling)
    for ident, row in doc['roles'].items():
        a = row['identity']
        names = [ident,a['title'],a['codename'],*a.get('aliases', [])]
        if row['decision']:
            names.append(row['decision']['key'])
        for name in names:
            claim(name, ident)
            if '&' in name:
                claim(name.replace('&',' '),ident)
    reserved = {normalized(x) for x in (*doc['roles'], *doc['decision_order'])}
    cap_names = {}
    for ident, res in resources.items():
        rel = res['package_path']
        require(res['path'] not in paths and rel==Path(rel).as_posix() and
                not Path(rel).is_absolute() and '..' not in Path(rel).parts and chr(92) not in rel,
                'invalid or duplicate package path: '+rel)
        paths.add(res['path'])
        if res['kind']=='capability':
            cap = doc['capabilities'][ident]
            require(cap['path']==res['path'] and cap['studio']==res['studio'], 'capability locator drift')
            require(cap['required_receipt'] is True,'capability receipt cannot be disabled')
            for name in [ident,cap['title'],*cap.get('aliases',[])]:
                # A legacy alias can also name one capability of that same owner.
                require(normalized(name) not in reserved, 'reserved decision or role alias: '+name)
                claim(name, cap['owner'])
                require(cap_names.setdefault(normalized(name),ident)==ident, 'duplicate capability alias: '+name)
    for label, spec in doc['ambiguous_aliases'].items():
        claim(label,'ambiguous:'+label)
        candidates = spec['candidates']
        compat = spec['v4_compat_capability']
        require(isinstance(candidates, list) and len(set(candidates)) == len(candidates) >= 2
                and set(candidates) <= set(doc['capabilities']) and compat in candidates
                and doc['capabilities'][compat]['owner'] == spec['v4_compat_owner']
                and sorted(spec.get('handoff_pair', candidates)) == sorted(candidates),
                'ambiguous alias drift: '+label)
    for rule in doc['outcome_rules'].values():
        require(rule['preferred'] in rule['within'] and rule['reason'] and
                set(rule['within'])<=set(doc['decision_order']), 'invalid outcome rule')


def compile_catalog(source):
    doc = deepcopy(source)
    require(not {'resources','release_expectations'} & doc.keys(), 'derived catalog fields in source')
    require(not any({'path','studio'} & c.keys() for c in doc['capabilities'].values()),
            'derive capability locations from owner and package_path')
    doc['resources'] = _descriptors(doc)
    for ident, cap in doc['capabilities'].items():
        for name in ('path','studio'):
            cap[name]=doc['resources'][ident][name]
    doc['release_expectations'] = dict(public_studios=len(doc['studios']),roles=len(doc['roles']),
        decision_keys=len(doc['decision_order']),capabilities=len(doc['capabilities']),
        dedicated_eval_suites=len(doc['roles']))
    validate_inventory(doc)
    return doc


def validate_catalog(catalog, skills=SKILLS):
    validate_inventory(catalog)
    require(catalog.get('schema_version') in (1, 2), 'catalog version')
    roles = catalog['roles']
    studios = catalog['studios']
    exp = catalog.get('release_expectations') or {}
    if 'public_studios' in exp:
        require(len(studios) == exp['public_studios'], 'public discovery studio count')
    require(set(studios) == {p.parent.name for p in skills.glob('*/SKILL.md')}, 'discoverable skills')
    require(all(row['studio'] in studios for row in roles.values()), 'unmapped playbook')
    require(set(studios) <= set(roles), 'studio identity')
    if 'roles' in exp:
        require(len(roles) == exp['roles'], 'role count')
    require(roles['game-director']['decision'] is None, 'director triage is not a decision')

    registry = {}
    for ident, row in roles.items():
        identity, decision, authority = row['identity'], row['decision'], row['authority']
        require(all(identity.get(k) for k in ('title', 'codename', 'when', 'skip')), 'metadata: ' + ident)
        guide = identity.get('guide', ident + '/SKILL.md')
        require(guide.startswith(row['studio'] + '/'), 'guide outside studio: ' + ident)
        require((skills / guide).is_file(), 'guide: ' + ident)
        require(set(authority['write_classes']) <= CLASSES and type(authority['read_view']) is bool, 'authority: ' + ident)
        if decision is not None:
            key = decision['key']
            require(key not in registry and decision['domain'] and decision['deliverable'], 'decision: ' + key)
            registry[key] = [ident, decision['domain'], decision['deliverable']]
            require(not set(authority['write_classes']) & {'state', 'event'} or key == 'runtime', 'non-host authority: ' + key)

    order = catalog['decision_order']
    if 'decision_keys' in exp:
        require(len(registry) == exp['decision_keys'], 'decision key count')
    require(len(order) == len(set(order)) == len(registry) and set(order) == set(registry), 'decision order')

    if catalog['schema_version'] >= 2:
        capabilities = catalog.get('capabilities', {})
        if 'capabilities' in exp:
            require(len(capabilities) == exp['capabilities'], 'capability count')
        for cap_id, cap in capabilities.items():
            require(cap_id not in roles, 'capability collides with role ID: ' + cap_id)
            owner = cap.get('owner')
            require(owner in roles, 'unknown capability owner: ' + cap_id)
            studio = cap.get('studio')
            require(studio == roles[owner]['studio'], 'capability studio mismatch: ' + cap_id)
            path = cap.get('path', '')
            pkg_path = cap.get('package_path', '')
            require(path == f'{studio}/{pkg_path}' and (skills / path).is_file(), 'capability file: ' + cap_id)
            require(all(cap.get(k) for k in ('title', 'trigger', 'exclude')), 'capability metadata: ' + cap_id)
            require((skills / path).read_text(encoding='utf8').split('\n', 1)[0] == '# ' + cap['title'],
                    'wrong capability guide: ' + cap_id)
            require(type(cap.get('required_receipt')) is bool, 'capability required_receipt: ' + cap_id)

        ambiguous = catalog.get('ambiguous_aliases', {})
        for label, entry in ambiguous.items():
            require(label.strip(), 'empty ambiguous alias')
            require(entry.get('v4_compat_owner') in roles, 'ambiguous compat owner: ' + label)
            require(entry.get('v4_compat_capability') in capabilities, 'ambiguous compat capability: ' + label)
            cands = entry.get('candidates', [])
            require(isinstance(cands, list) and len(cands) >= 2 and set(cands) <= set(capabilities), 'ambiguous candidates: ' + label)
            require(isinstance(entry.get('reason'), str) and entry['reason'].strip(), 'ambiguous reason: ' + label)

        lead_rules = catalog.get('lead_rules', {})
        compose = lead_rules.get('scene_auto_compose', {})
        require(compose.get('add_decision') in registry, 'scene_auto_compose target')
        require(set(compose.get('any_of', [])) <= set(registry), 'scene_auto_compose any_of')
        for pair in compose.get('all_of_sets', []):
            require(set(pair) <= set(registry), 'scene_auto_compose all_of_sets')
        require(set(lead_rules.get('world_led_allowed_decisions', [])) <= set(registry), 'world_led_allowed_decisions')
        seen_pairs = set()
        for rule in lead_rules.get('pair_overrides', []):
            decs = rule.get('decisions', [])
            require(rule.get('id') and len(decs) == 2 and set(decs) <= set(registry), 'pair rule decisions')
            require(rule.get('lead_decision') in decs and rule.get('reason'), 'pair rule lead')
            pair_key = frozenset(decs)
            require(pair_key not in seen_pairs, 'duplicate pair rule: ' + rule['id'])
            seen_pairs.add(pair_key)

        resources = catalog.get('resources', {})
        expected_ids = set(roles) | set(capabilities)
        require(set(resources) == expected_ids, 'resource inventory must match roles + capabilities')
        for res_id, res in resources.items():
            require(res.get('kind') in RESOURCE_KINDS, 'resource kind: ' + res_id)
            require(res.get('owner') in roles, 'resource owner: ' + res_id)
            studio = res.get('studio')
            require(studio == roles[res['owner']]['studio'], 'resource studio: ' + res_id)
            require(res.get('path') == f"{studio}/{res.get('package_path', '')}", 'resource path: ' + res_id)
            require((skills / res['path']).is_file(), 'missing resource file: ' + res_id)
            require(type(res.get('required_receipt')) is bool, 'resource required_receipt: ' + res_id)

    return registry


def views(include_corpus=None):
    catalog = load(REFERENCES / 'role-catalog.json')
    roles = catalog['roles']
    order = catalog['decision_order']
    exp = catalog.get('release_expectations') or {}
    registry = validate_catalog(catalog)
    result = {
        REFERENCES / 'roles.json': {k: v['identity'] for k, v in roles.items()},
        REFERENCES / 'registry.json': {k: registry[k] for k in order},
    }
    corpus_path = REFERENCES / 'case-corpus.json'
    if include_corpus is None:
        include_corpus = corpus_path.is_file()
    if not include_corpus:
        return result
    require(corpus_path.is_file(), 'missing authoring corpus: case-corpus.json')
    corpus = load(corpus_path)
    require(corpus['schema_version'] == 1, 'case corpus version')
    shared = {}
    dedicated = {p: {} for p in corpus['dedicated_metadata']}
    for cid, case in corpus['cases'].items():
        prompt = case['prompt']
        require(cid == 'case-' + hashlib.sha256(prompt.encode('utf8')).hexdigest()[:24], 'unstable case ID ' + cid)
        require(case['shared'] or case['dedicated'], 'orphan case ' + cid)
        for entry in case['shared']:
            row = dict(entry)
            index = row.pop('index')
            require(index not in shared and row['owner'] in roles and row['discriminator'], 'shared assertion: ' + cid)
            shared[index] = {'owner': row.pop('owner'), 'prompt': prompt, **row}
        for entry in case['dedicated']:
            row = dict(entry)
            index, path = row.pop('index'), row.pop('path')
            require(path in dedicated and index not in dedicated[path], 'dedicated assertion: ' + cid)
            require(row['assertions'] and row['expected_output'] and row['type'], 'incomplete assertion: ' + cid)
            dedicated[path][index] = {'id': row.pop('id'), 'type': row.pop('type'), 'prompt': prompt, **row}

    def ordered(rows):
        require(set(rows) == set(range(len(rows))), 'noncontiguous compatibility order')
        return [rows[k] for k in range(len(rows))]

    result[REFERENCES / 'judgment.json'] = {**corpus['shared_metadata'], 'cases': ordered(shared)}
    for path, cases in dedicated.items():
        target = SKILLS / path
        require(target.is_relative_to(SKILLS) and target.resolve().is_relative_to(SKILLS.resolve()), 'unsafe path')
        metadata = corpus['dedicated_metadata'][path]
        require(metadata['skill_name'] in roles, 'unknown dedicated owner')
        require(len({case['id'] for case in cases.values()}) == len(cases), 'duplicate dedicated ID')
        result[target] = {**metadata, 'evals': ordered(cases)}
    expected_suites = exp.get('dedicated_eval_suites', len(roles))
    require(len(dedicated) == expected_suites, 'all roles must have dedicated eval views')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='regenerate compatibility views')
    parser.add_argument('--runtime-only', action='store_true', help='validate role-catalog, roles, and registry only (no authoring corpus)')
    parser.add_argument('--require-corpus', action='store_true', help='fail if authoring case-corpus.json is absent')
    args = parser.parse_args()
    if args.runtime_only and args.require_corpus:
        parser.error('cannot combine --runtime-only and --require-corpus')
    include_corpus = False if args.runtime_only else (True if args.require_corpus else None)
    all_views = views(include_corpus=include_corpus)
    for path, value in all_views.items():
        if args.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf8')
        else:
            require(path.is_file() and load(path) == value, 'stale compatibility file: ' + str(path.relative_to(SKILLS)))
    mode = 'runtime' if len(all_views) == 2 else 'full'
    print(f'{len(all_views)} {mode} compatibility views {"generated" if args.write else "verified"}')


if __name__ == '__main__':
    main()
