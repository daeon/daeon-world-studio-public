"""Trace changed design facts to invalidated checks. No inferred dependencies."""
import argparse
import sys
from production import canonical, label, read, require, show


def impact(graph,before,after):
    require(isinstance(graph,dict) and set(graph)=={'facts','decisions'},'expected facts and decisions')
    facts,decisions=graph['facts'],graph['decisions']
    require(isinstance(facts,list) and facts and all(label(x) for x in facts)
            and len(set(facts))==len(facts),'expected unique fact names')
    require(isinstance(before,dict) and isinstance(after,dict) and isinstance(decisions,dict) and decisions,
            'empty graph or invalid snapshots')
    require(not set(facts).intersection(decisions),'duplicate node')
    reasons={}
    unknown=set()
    for f in set(facts)|before.keys()|after.keys():
        if f not in before or f not in after or before[f] is None or after[f] is None:
            unknown.add(f)
        elif canonical(before[f])!=canonical(after[f]):
            reasons[f]=[f]
            if f not in facts:
                unknown.add(f)
        else:
            continue
        if f in facts:
            reasons[f]=[f]
    visiting=set()
    done=set(facts)
    work=[]
    def visit(name):
        if name in done:
            return
        require(name in decisions,'unresolved dependency '+name)
        require(name not in visiting,'cyclic dependency '+name)
        visiting.add(name)
        node=decisions[name]
        require(isinstance(node,dict) and set(node)=={'depends','owner','check'},'invalid decision '+name)
        deps=node['depends']
        require(isinstance(deps,list) and deps and all(label(x) for x in deps),'missing dependencies')
        label(node['owner'])
        label(node['check'])
        for dep in deps:
            visit(dep)
        inputs=sorted({x for dep in deps for x in reasons.get(dep,[])})
        if inputs:
            reasons[name]=inputs
            work.append({'decision':name,'because':inputs,'owner':node['owner'],'check':node['check']})
        visiting.remove(name)
        done.add(name)
    for name in decisions:
        visit(name)
    unmapped=set(reasons).intersection(facts)-{f for item in work for f in item['because']}
    unknown.update(unmapped)
    return {'status':'coverage unknown' if unknown else 'recheck' if work else 'no declared change',
            'unknown':sorted(unknown),'reopen':work,
            'unchanged_in_graph':sorted(set(decisions)-set(reasons))}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for field in ('graph','before','after'):
        p.add_argument(field)
    args=p.parse_args()
    try:
        report=impact(read(args.graph),read(args.before),read(args.after))
        show(report)
        sys.exit(2 if report['unknown'] else 1 if report['reopen'] else 0)
    except (OSError,ValueError,TypeError) as exc:
        sys.exit(str(exc))
