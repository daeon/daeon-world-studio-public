"""Run matched, repeatable build comparisons and retain the best supported artifact."""
import argparse
import json
import re
import statistics
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path
from production import (require, canonical, number, read, label, show, utc,
                        update, snapshot, stage, clone, fingerprint)

LEVELS = {'unit','fixture','artifact','trace','emulator','device','live','human'}
KEY = ('playtest','run')


def validate_provenance(row, requested):
    # Preserve existing local unit and fixture drivers. Scopes that could be
    # mistaken for real observations always require explicit producer context.
    if 'level' not in row and 'limits' not in row and requested in ('fixture', 'unit'):
        return
    require(row.get('level') == requested, 'producer evidence scope mismatch')
    limits = row.get('limits')
    require(isinstance(limits, list) and limits and all(label(x) for x in limits), 'missing evidence limits')
    for name in ('source_sha256', 'harness_sha256', 'report_sha256'):
        if name in row:
            require(isinstance(row[name], str) and re.fullmatch('[0-9a-f]{64}', row[name]), 'invalid '+name)


def validate(c):
    require(set(c)=={'goal','evidence','conditions','scenarios','repeats','limit','timeout','metric',
                     'direction','margin','checks'}, 'see playtest example for contract fields')
    for k in ('goal','metric'):
        label(c[k])
    for k,lo,hi in [('repeats',2,100),('limit',1,1000),('timeout',1,3600)]:
        require(type(c[k]) is int and lo<=c[k]<=hi, 'invalid '+k)
    for key in ['scenarios','checks']:
        names=c[key]
        require(isinstance(names,list) and names and all(label(x) for x in names)
                and len(set(names))==len(names), 'expected unique '+key)
    require(c['direction'] in ['min','max'] and c['evidence'] in LEVELS,'bad direction or evidence')
    require(isinstance(c['conditions'],dict) and c['conditions'], 'identify device, seed and/or input')
    require(number(c['margin']) and c['margin']>=0, 'margin must be finite and nonnegative')
    canonical(c)


def measure(c, artifact, runner):
    # Supply a fresh private copy on each repeat. Run trusted local code only.
    results=[]
    seen=set()
    for repeat in range(c['repeats']):
        with tempfile.TemporaryDirectory() as tmp:
            build=Path(tmp)/'artifact'
            clone(artifact,build)
            command=[sys.executable,'-B',str(runner),str(build)]
            req={k:c[k] for k in ('conditions','scenarios','evidence')}
            run=subprocess.run(command,input=canonical(req),capture_output=True,text=True,
                               timeout=c['timeout'],cwd=tmp,encoding='utf-8')
            require(run.returncode==0, 'runner failed: '+run.stderr[-600:])
            report=json.loads(run.stdout)
            canonical(report)
            require(isinstance(report,dict) and report.keys()==req.keys() and
                    canonical(report['conditions'])==canonical(c['conditions'])
                    and report['evidence']==c['evidence'], 'unmatched conditions or evidence')
            rows=report['scenarios']
            require(isinstance(rows,dict) and set(rows)==set(c['scenarios']), 'scenario mismatch')
            for name,row in rows.items():
                require(isinstance(row,dict) and number(row.get(c['metric'])), 'missing or invalid metric')
                validate_provenance(row, c['evidence'])
                require(isinstance(row.get('checks'),dict) and set(row['checks'])==set(c['checks'])
                        and all(type(x) is bool for x in row['checks'].values()), 'invalid checks')
                label(row.get('observation'))
                label(row.get('match'))
                run_id=label(row.get('run_id'))
                require(run_id not in seen,'reused run ID within comparison')
                seen.add(run_id)
            results.append(rows)
    return results


def decide(c, results, baseline):
    misses=sorted({f'{s}/{key}' for rows in results for s,row in rows.items()
                   for key,ok in row['checks'].items() if not ok})
    medians={s:statistics.median(rows[s][c['metric']] for rows in results) for s in c['scenarios']}
    require(all(number(x) for x in medians.values()), 'invalid aggregate')
    if misses:
        return False,medians,'protected checks failed: '+', '.join(misses)
    if baseline is None:
        return True,medians,'repeatable control recorded'
    sign=1 if c['direction']=='max' else -1
    delta={s:sign*(v-baseline[s]) for s,v in medians.items()}
    if min(delta.values())<0:
        return False,medians,'regression on '+min(delta,key=delta.get)
    if max(delta.values())<=c['margin']:
        return False,medians,'no improvement above the declared margin'
    return True,medians,'improvement without a matched scenario regression'


def summary(d):
    require(d,'unknown run')
    result = {k:d[k] for k in ('phase','contract','runner','best','attempts','rejected','history')}
    result.update(provenance='recorded' if d.get('schema') == 2 else 'unknown',
                  independent_acceptance='unverified')
    return result


def compare(root, runner, build, reason, contract=None, change_of_plan=None):
    label(reason)
    runner=Path(runner).resolve(strict=True)
    require(runner.is_file(), 'runner must be a trusted Python file')
    tool=fingerprint(runner)
    meta=stage(root,build)
    ticket=uuid.uuid4().hex
    with update(root,*KEY) as d:
        if contract is not None:
            validate(contract)
            require(not d,'use a fresh ledger for a new baseline')
            d.update(schema=2,phase='baseline',contract=contract,runner=tool,best=None,attempts=0,rejected=0,history=[])
        require(d and d['runner']==tool,'initialize first or restore the pinned runner')
        require(d.get('schema') == 2, 'historical provenance unknown, use a fresh baseline')
        c=d['contract']
        require(d['phase'] in ('baseline','improve','rethink'), 'budget exhausted or comparison already active')
        if d['phase']=='rethink':
            label(change_of_plan)
        if d['best']:
            snapshot(root,d['best']['artifact'])
            d['attempts']+=1
        d.update(phase='running',pending={'id':ticket,'artifact':meta,'reason':reason,
                                          'hypothesis':change_of_plan,'started':utc()})
    try:
        result=measure(c,snapshot(root,meta),runner)
        require(fingerprint(runner)==tool,'runner changed during test')
        snapshot(root,meta)
        failure=None
    except (OSError,ValueError,TypeError,KeyError,OverflowError,subprocess.SubprocessError) as exc:
        result=[]
        failure=str(exc)[:800] or 'invalid runner output'
    return complete(root,ticket,result,failure)


def complete(root,ticket,result,error=None):
    with update(root,*KEY) as d:
        require(d and d.get('pending',{}).get('id')==ticket,'job no longer pending')
        job=d.pop('pending')
        previous_ids={r['run_id'] for previous in d['history']
                      for trial in previous['evidence'] for r in trial.values()}
        if any(r['run_id'] in previous_ids for trial in result for r in trial.values()):
            error='run ID already recorded'
        if error:
            keep,score,why=False,{},error
        else:
            keep,score,why=decide(d['contract'],result,d['best'] and d['best']['medians'])
            if keep:
                # Match what actually happened, even if a seed branches after the first action.
                identities={s:result[0][s]['match'] for s in d['contract']['scenarios']}
                if any(row['match']!=identities[s] for trial in result for s,row in trial.items()):
                    keep,why=False,'unmatched repeats'
                elif d['best'] and identities!=d['best']['matches']:
                    keep,why=False,'unmatched control paths, inspect the first divergence'
                job['matches']=identities
        job.update(ended=utc(),decision='keep' if keep else 'invalid' if error else 'discard',
                   evidence=result,medians=score,explanation=why)
        d['history'].append(job)
        if keep:
            d.update(best={key:job[key] for key in ['id','artifact','medians','matches']},rejected=0)
        else:
            d['rejected']+=1
        d['phase']=('baseline' if not d['best'] else 'review' if d['attempts']>=d['contract']['limit']
                    else 'rethink' if d['rejected']>=2 else 'improve')
        return {'phase':d['phase'],'decision':job['decision'],'why':why,'medians':score,
                'observed_levels':sorted({r.get('level','unknown') for trial in result for r in trial.values()}),
                'independent_acceptance':'unverified',
                'best':d['best'],'attempts':d['attempts']}


def restore(root,dest):
    with update(root,*KEY) as d:
        require(d and d['best'],'no passing build')
        meta=d['best']['artifact']
        source=snapshot(root,meta)
        require(not Path(dest).resolve().is_relative_to(Path(root).resolve()),'export outside ledger')
        clone(source,dest)
        require(fingerprint(dest)==meta, 'export mismatch')
        return {'path':str(dest),'verified':meta}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    cmds=p.add_subparsers(dest='op',required=True)
    a=cmds.add_parser('init')
    a.add_argument('contract')
    a.add_argument('runner')
    a.add_argument('build')
    a=cmds.add_parser('try')
    a.add_argument('runner')
    a.add_argument('build')
    a.add_argument('reason')
    a.add_argument('--rethink',help='new hypothesis after repeated failures')
    a=cmds.add_parser('batch',help='try a queue of prepared variants, pausing on review or rethink')
    a.add_argument('runner')
    a.add_argument('queue',help='JSON list of objects with build and reason')
    cmds.add_parser('status')
    cmds.add_parser('restore').add_argument('destination')
    cmds.add_parser('interrupt').add_argument('ticket',help='record confirmed interrupted attempt as invalid')
    args=p.parse_args()
    root=args.root
    if args.op=='init':
        out=compare(root,args.runner,args.build,'baseline',read(args.contract))
    elif args.op=='try':
        out=compare(root,args.runner,args.build,args.reason,change_of_plan=args.rethink)
    elif args.op=='batch':
        queue=read(args.queue)
        require(isinstance(queue,list) and queue,'empty queue')
        out=[]
        for item in queue:
            r=compare(root,args.runner,item['build'],item['reason'])
            out.append(r)
            if r['phase']!='improve' or r['decision']=='invalid':
                break
        show(out)
        return 2 if out[-1]['decision']=='invalid' else 0
    elif args.op=='interrupt':
        out=complete(root,args.ticket,[],'interrupted by operator')
    elif args.op=='restore':
        out=restore(root,args.destination)
    else:
        with update(root,*KEY) as d:
            out=summary(d)
            if d['best']:
                snapshot(root,d['best']['artifact'])
            if d.get('pending'):
                out['pending']=d['pending']
    show(out)
    return 2 if out.get('decision')=='invalid' or (args.op=='init' and not out['best']) else 0


if __name__=='__main__':
    try:
        sys.exit(main())
    except (ValueError,KeyError,TypeError,OSError) as exc:
        sys.exit(str(exc))
