"""Content-based reservations and explicit dispatch for local tools or external job tracking."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import uuid
from production import (clone, digest, fingerprint, label, number, read, require,
                        show, snapshot, stage, update, utc)


def record(d,state,detail):
    d['state']=state
    d['history'].append({'at':utc(),'state':state,'detail':label(detail)})


def reserve(root,spec):
    required={'project','tool','version','operation','inputs','settings','cost','rights','fallback','acceptance'}
    require(isinstance(spec,dict) and set(spec)==required, 'unexpected recipe fields, see asset-job.json')
    for k in required-{'inputs','settings','cost'}:
        label(spec[k])
    require(isinstance(spec['settings'],dict) and isinstance(spec['inputs'],dict) and spec['inputs'],
            'specify settings and at least one input file or directory')
    cost=spec['cost']
    require(isinstance(cost,dict) and set(cost)=={'amount','unit'} and number(cost['amount'])
            and cost['amount']>=0 and label(cost['unit']), 'specify estimated amount and unit')
    inputs={}
    for key,path in spec['inputs'].items():
        require(re.fullmatch('[A-Za-z][A-Za-z0-9_-]*',key),'invalid input name')
        src=Path(label(path))
        inputs[key]={'source':str(src.absolute()),'fingerprint':fingerprint(src)}
    identity={k:spec[k] for k in ('project','tool','version','operation','settings')}
    identity['inputs']={k:v['fingerprint'] for k,v in inputs.items()}
    key=digest(identity)
    with update(root,'job',key) as d:
        fresh=not d
        if fresh:
            d.update(id=key,recipe={**spec,'inputs':inputs},history=[])
            record(d,'reserved','reserved once, no provider called')
        else:
            require(all(spec[k]==d['recipe'][k] for k in ('rights','cost','fallback','acceptance')),
                    'existing reservation has different terms, reconcile '+key)
        return dict(d,created=fresh)


def check_inputs(d):
    for key,src in d['recipe']['inputs'].items():
        require(fingerprint(src['source'])==src['fingerprint'], 'input changed: '+key)


def status(root,key):
    with update(root,'job',key) as d:
        require(d,'unknown job')
        if d.get('output'):
            snapshot(root,d['output'])
        return dict(d)


def event(root,key,op,note,output=None,external=None):
    with update(root,'job',key) as d:
        require(d,'unknown job')
        state=d['state']
        if op=='submit':
            require(state=='reserved','already submitted, query the original provider')
            check_inputs(d)
            d['external_id']=label(external)
            record(d,'submitted',note)
        elif op=='uncertain':
            require(state in ('running','submitted'),'no outstanding submission')
            record(d,'unknown',note)
        elif op=='failed':
            require(state in ('running','reserved','submitted','unknown'),'job already closed')
            record(d,'failed',note)
        elif op=='collect':
            require(state in ('submitted','unknown','running'),'cannot collect in this state')
            check_inputs(d)
            require(output,'output path required')
            dest=Path(output).resolve()
            for src in d['recipe']['inputs'].values():
                origin=Path(src['source']).resolve()
                require(not origin.is_relative_to(dest) and not dest.is_relative_to(origin),
                        'separate outputs from originals')
            d['output']=stage(root,output)
            record(d,'candidate',note)
        elif op in ('accept','reject'):
            require(state=='candidate','review a delivered candidate first')
            snapshot(root,d['output'])
            if op=='accept':
                check_inputs(d)
            record(d,'accepted' if op=='accept' else 'rejected',note)
        else:
            raise ValueError('unknown transition')
        return dict(d)


def run(root,key,argv,timeout=900):
    """No shell. Commands are supplied explicitly, never pulled out of a JSON record."""
    root=Path(root).resolve()
    require(argv and '{out}' in argv and timeout>0, 'command needs a separate {out} argument')
    with update(root,'job',key) as d:
        require(d and d['state']=='reserved','job unavailable for dispatch')
        spec=d['recipe']
        require(spec['cost']['amount']==0,'only zero-cost local jobs support direct dispatch')
        check_inputs(d)
        stage_dir=root/'local'/uuid.uuid4().hex
        dst=stage_dir/'output'
        inputs={'{input:'+k+'}':v['source'] for k,v in spec['inputs'].items()}
        require(any(k in argv for k in inputs),'use at least one declared {input:name} argument')
        require(all(x in inputs for x in argv if x.startswith('{input:')), 'undeclared input')
        for path in inputs.values():
            require(not dst.is_relative_to(Path(path).resolve()),'keep ledger outside inputs')
        stage_dir.mkdir(parents=True)
        # Preserve siblings (module imports and sidecars) without exposing the source as output.
        paths={k:Path(os.path.abspath(v)) for k,v in inputs.items()}
        common=Path(os.path.commonpath([p.parent for p in paths.values()]))
        staged={}
        for placeholder,src in paths.items():
            target=stage_dir/'inputs'/src.relative_to(common)
            if not target.exists():
                clone(src,target)
            require(fingerprint(target)==fingerprint(src),'staged input mismatch')
            staged[placeholder]=str(target)
        cmd=[staged.get(x,str(dst) if x=='{out}' else x) for x in argv]
        d.update(command=argv,local_output=str(dst))
        record(d,'running','started local command')
    try:
        with (stage_dir/'tool.log').open('xb') as log:
            result=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,timeout=timeout,cwd=stage_dir)
        if result.returncode:
            return event(root,key,'failed',f'exit {result.returncode}, check {stage_dir}/tool.log')
        return event(root,key,'collect',f'local process complete, log at {stage_dir}/tool.log',dst)
    except (OSError,subprocess.TimeoutExpired,ValueError) as exc:
        return event(root,key,'uncertain',str(exc)[:500])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    sub=p.add_subparsers(dest='op',required=True)
    sub.add_parser('reserve').add_argument('spec')
    for op in ('run','submit','status','collect','uncertain','failed','accept','reject','export'):
        q=sub.add_parser(op)
        q.add_argument('job')
        if op=='run':
            q.add_argument('command',nargs=argparse.REMAINDER)
        if op=='submit':
            q.add_argument('external')
        if op in ('collect','export'):
            q.add_argument('output')
        if op not in ('status','run','export'):
            q.add_argument('note')
    a=p.parse_args()
    if a.op=='reserve':
        out=reserve(a.root,read(a.spec))
    elif a.op=='status':
        out=status(a.root,a.job)
    elif a.op=='run':
        argv=a.command[1:] if a.command[:1]==['--'] else a.command
        out=run(a.root,a.job,argv)
    elif a.op=='export':
        out=status(a.root,a.job)
        require(out.get('output') and not Path(a.output).resolve().is_relative_to(a.root.resolve()),
                'export to a new location outside ledger')
        clone(snapshot(a.root,out['output']),a.output)
        require(fingerprint(a.output)==out['output'],'export mismatch')
    else:
        out=event(a.root,a.job,a.op,a.note,getattr(a,'output',None),getattr(a,'external',None))
    show(out)
    return 1 if a.op=='run' and out['state']!='candidate' else 0


if __name__=='__main__':
    try:
        sys.exit(main())
    except (KeyError,ValueError,OSError,TypeError) as exc:
        sys.exit(str(exc))
