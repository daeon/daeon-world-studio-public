#!/usr/bin/env python3
"""Daeon Routing Lab • advisory prototype for Python 3.10+"""
import argparse
import json
import sys
from pathlib import Path
from skill_router.bridge import ROOT, native, planner, adaptive, read, require, cost
from skill_router.router import advise, METHODS

from skill_router.guard import guarded
METHODS = (*METHODS, 'guarded')

def recommend(brief, method, **options):
    if method == 'guarded':
        return guarded(brief, **options)
    return advise(brief, method, **options)

def display(x):
    print(json.dumps(x,indent=2,ensure_ascii=False,allow_nan=False))

def describe(x):
    team=', '.join(x['team']) or 'no active craft'
    print(f"\n{x['method'].upper()}   {x['status']} / {x['mode']}   {team}   {x['context']['bytes']:,} proposed bytes")
    for v in x['chosen']:
        signal = v.get('relation') or v.get('cue') or ', '.join(v.get('concepts',[])) or ', '.join(v.get('source_ids',[])) or v['key']
        print(f"  {v['title']}  [{v['studio']}]  {v['reason']}  ({signal})")
        print(f"    {v['fit']}")
        e=x['steps'].get(v['key'])
        if e:
            print(f"    Try  {e['vary']}  [{e['requires']}]")
            print("    Controls  "+' / '.join(e['hold_fixed']))
            print(f"    Reopen  {e['challenges']}")
            if e.get('restricted'):
                print('    '+e['restricted'])
    if x['implicit']:
        print('  Required by the planner  '+', '.join(x['implicit']))
    if x['coordinator']:
        print('  Coordination  '+x['coordinator'])
    if not x['steps']:
        print('  '+x['action'])
    if x['outside_scope']:
        print('  Outside named scope  '+', '.join(x['outside_scope']))
    if x['held'] and x['held'][0].get('key'):
        print('  Held back  '+', '.join(v['key'] for v in x['held']))
        print('    '+x['held'][0]['held']+' '+x['held'][0]['reopen_if'])
    if x['context']['deferred']:
        print('  Deferred  '+json.dumps(x['context']['deferred'],ensure_ascii=False))
    if x['unknown']:
        print('  Unknown  '+', '.join(x['unknown']))
    if x['excluded']:
        print('  Contrary observations  '+json.dumps(x['excluded'],ensure_ascii=False))
    if len(x['timeline'])>1:
        print('  History  '+' → '.join(s['after']+' ['+(', '.join(s['selected']) or s['state'])+']' for s in x['timeline']))
    if 'guard' in x:
        print('  Handoff check  '+x['guard']['basis'])
    print('  Independent review pending. No writes.')

def interactive():
    print('Daeon Routing Lab   /demo  /all  /new  /quit')
    print('Enter a request. Add observations with /event followed by a JSON object.')
    state={}
    methods=['guarded']
    while True:
        previous=state
        try:
            s=input('\n› ').strip()
        except (EOFError,KeyboardInterrupt):
            break
        try:
            if s in ('/quit','/q'):
                break
            if s=='/demo':
                state=read(ROOT/'references/routing-example.json')
            elif s=='/new':
                state={}
                print('Cleared.')
                continue
            elif s=='/all':
                methods=METHODS if len(methods)==1 else ['guarded']
                print('Showing '+', '.join(methods))
            elif s.startswith('/event '):
                state=dict(state,observations=[*state.get('observations',[]),json.loads(s[7:])])
            elif s=='/undo':
                state=dict(state,observations=state.get('observations',[])[:-1])
            elif s:
                state={'question':s}
            if state:
                for method in methods:
                    describe(recommend(state,method))
        except (ValueError,TypeError) as e:
            print('Invalid input —',e)
            state=previous

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('question',nargs='?',help='a free-text request, or run without arguments to experiment')
    p.add_argument('--brief',type=Path,help='adaptive request or a native schema 2 brief')
    p.add_argument('--keys',nargs='+',help='pass an explicit list directly to the native outcome planner')
    p.add_argument('--route',nargs='+',help='call the unmodified exact selector compiler')
    p.add_argument('--compat',choices=['v4'],help='only for --route')
    p.add_argument('--production-mode',choices=native.MODES,default='design',help='for explicit planner and compiler calls')
    p.add_argument('--mode',choices=['auto',*adaptive.MODES])
    p.add_argument('--method',choices=[*METHODS,'all'],default='guarded')
    p.add_argument('--max-bytes',type=int)
    p.add_argument('--max-team',type=int)
    p.add_argument('--project',choices=tuple(planner.PROFILES))
    p.add_argument('--only',action='append')
    p.add_argument('--protect',action='append')
    p.add_argument('--json',action='store_true')
    p.add_argument('--export-brief',action='store_true',help='print one advisory schema 2 proposal')
    a=p.parse_args()
    if len(sys.argv)==1:
        return interactive()
    try:
        require(sum(x is not None for x in (a.question,a.keys,a.route,a.brief))==1,
                'choose a question, --brief, --keys or --route')
        require(not a.compat or a.route,'--compat requires --route')
        b=read(a.brief) if a.brief else {'question':a.question}
        require(isinstance(b,dict),'brief must be an object')
        if a.route or a.keys or 'schema' in b:
            require(all(x is None for x in (a.mode,a.max_team,a.max_bytes,a.only,a.protect)) and not a.export_brief,
                    'use native inputs for exact routes and outcome plans')
            if a.route:
                require(a.project is None,'project belongs to the planner')
                display(native.compile_route(a.route,mode=a.production_mode,compat=a.compat,explain=True))
            else:
                display(planner.plan(a.keys,brief=None if a.keys else b,mode=a.production_mode,project=a.project))
            return
        for field in ('mode','max_bytes','only','protect'):
            if getattr(a,field) is not None:
                b[field]=getattr(a,field)
        methods=METHODS if a.method=='all' else [a.method]
        results=[recommend(b,m,project=a.project,max_team=a.max_team) for m in methods]
        if a.export_brief:
            require(len(results)==1 and results[0]['schema_brief'] is not None,'a single active comparison is required')
            display(results[0]['schema_brief'])
        elif a.json:
            display(results if len(results)>1 else results[0])
        else:
            for answer in results:
                describe(answer)
    except (ValueError,TypeError,KeyError,OSError) as e:
        p.error(str(e))

if __name__=='__main__':
    main()
