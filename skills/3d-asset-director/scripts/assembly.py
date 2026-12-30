"""Validate an assembly-2 plan, resolve parameters and build an editable rigid assembly."""
import argparse
import json
import math
import re
from pathlib import Path
from meshkit import Asset,box,lathe,loft,vec
from forms import add,sub,sweep,subdivide,field,implicit
from inspect_rigid import read


def require(ok,why):
    if not ok:
        raise ValueError(why)


def keys(obj,allowed):
    extra = set(obj)-set(allowed.split())
    require(not extra,f"unknown fields {extra}")


def resolve(spec):
    keys(spec,"format units parameters parts constraints budget bounds source")
    require(spec['format']=='assembly-2' and spec['units']=='m',"require assembly-2 in metres")
    params = {}
    for name,s in spec.get('parameters',{}).items():
        keys(s,"value min max source")
        x = s['value']
        require(type(x) in (int,float) and math.isfinite(x) and
                s.get('min',x)<=x<=s.get('max',x), f"parameter {name} outside range")
        params[name] = x
    def expand(v):
        if isinstance(v,str) and v.startswith('$'):
            return params[v[1:]]
        if isinstance(v,list):
            return [expand(x) for x in v]
        if isinstance(v,dict):
            if 'param' in v:
                keys(v,'param scale offset')
                return params[v['param']]*v.get('scale',1)+v.get('offset',0)
            return {k:expand(x) for k,x in v.items()}
        return v
    doc = expand(spec)
    parts = {}
    pending = {}
    for p in doc['parts']:
        keys(p,'id parent at shape rgb metal rough dimensions tolerance source')
        name = p['id']
        require(re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*',name) and name not in pending,
                f"duplicate or unsafe part ID {name}")
        pending[name] = p
    require(pending,"empty assembly")
    while pending:
        for name,p in list(pending.items()):
            if p.get('parent') is None or p['parent'] in parts:
                vec(p.get('at',[0]*3))
                parts[name] = pending.pop(name)
                break
        else:
            raise ValueError(f"cycle or missing parent in {list(pending)}")
    doc['parts'] = list(parts.values())
    return doc


def geometry(s):
    kind = s['kind']
    options = {'box':'size','lathe':'profile sides','loft':'rings caps','sweep':'path sides steps caps',
               'field':'tree low high cells','triangles':'points faces'}
    require(kind in options,f'unknown primitive {kind}')
    keys(s,'kind subdivisions '+options[kind])
    if kind=='box':
        mesh = box(*s['size'])
    elif kind=='lathe':
        mesh = lathe(s['profile'],s.get('sides',24))
    elif kind=='loft':
        mesh = loft(s['rings'],s.get('caps',True))
    elif kind=='sweep':
        mesh = sweep(s['path'],s.get('sides',12),s.get('steps',1),s.get('caps',True))
    elif kind=='field':
        mesh = implicit(field(s['tree']),s['low'],s['high'],s.get('cells',20))
    else:
        mesh = s['points'],s['faces']
    return subdivide(mesh,s.get('subdivisions',0))


def build(doc):
    asset = Asset()
    report = {}
    for p in doc['parts']:
        name = p['id']
        mesh = geometry(p['shape']) if p.get('shape') else None
        asset.add(name,mesh,**{k:v for k,v in p.items() if k in ('parent','at','rgb','metal','rough')})
        origin = asset.origins[name]
        pts = asset.nodes[-1].get('p',[(0,0,0)])
        low,high = [add(origin,tuple(map(f,zip(*pts)))) for f in (min,max)]
        dims = sub(high,low)
        if 'dimensions' in p:
            require(max(map(abs,sub(dims,vec(p['dimensions']))))<=p.get('tolerance',.0001),
                    f"{name} dimensions {dims} differ from {p['dimensions']}")
        report[name] = dict(low=low,high=high,origin=origin,dimensions=dims,triangles=len(pts)//3)
    values = []
    for c in doc.get('constraints',[]):
        keys(c,'a b kind axis min max')
        a,b = report[c['a']],report[c['b']]
        if c['kind']=='gap':
            axis = ['x','y','z'].index(c['axis'])
            value = b['low'][axis]-a['high'][axis]
        elif c['kind']=='distance':
            value = math.dist(a['origin'],b['origin'])
        else:
            raise ValueError("constraint must be gap or distance")
        require(c['min']-1e-9<=value<=c['max']+1e-9,f"{c} measured {value:.7g} m")
        values.append(dict(**c,measured=value))
    total = sum(x['triangles'] for x in report.values())
    require(0<total<=doc['budget'],f"{total} triangles exceed budget or empty")
    if 'bounds' in doc:
        for fn,side,want in zip((min,max),('low','high'),doc['bounds'],strict=True):
            actual = [fn(row) for row in zip(*(r[side] for r in report.values() if r['triangles']))]
            require(math.dist(vec(want),actual)<=.0001,f'{side} bounds {actual} differ from {want}')
    return asset,dict(parts=report,triangles=total,constraints=values)


def compile_asset(source,out,plan=False):
    doc = resolve(json.loads(Path(source).read_text()))
    out = Path(out)
    out.mkdir(parents=True,exist_ok=False)
    (out/'parts.json').write_text(json.dumps(doc,indent=2,allow_nan=False))
    if plan:
        return
    asset,report = build(doc)
    asset.write(out/'model',doc['budget'])
    report['export'] = read(out/'model.glb')
    (out/'measurements.json').write_text(json.dumps(report,indent=2,allow_nan=False))
    (out/'complete').write_text('ok\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('out')
    parser.add_argument('--plan',action='store_true',help='resolve numbers and dependencies only')
    args = parser.parse_args()
    compile_asset(args.source,args.out,args.plan)
