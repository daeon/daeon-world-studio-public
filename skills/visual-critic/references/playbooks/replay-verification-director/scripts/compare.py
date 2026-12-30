"""Compare two small trusted checkpoint exports. Does not simulate gameplay."""
import argparse
import json
import math
import sys
from pathlib import Path

def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate object key ' + key)
        result[key] = value
    return result

def finite(n):
    value = float(n)
    if not math.isfinite(value):
        raise ValueError("nonfinite number")
    return value

def read(path):
    doc = json.loads(path.read_text(encoding='utf8'), object_pairs_hook=unique,
                     parse_float=finite, parse_constant=finite)
    if type(doc) is not dict or type(doc.get('build')) is not str or not doc['build'].strip():
        raise ValueError('missing build')
    for field, kind in [('conditions',dict),('checkpoints',list)]:
        if type(doc.get(field)) is not kind or not doc[field]:
            raise ValueError('invalid ' + field)
    previous = -1
    for c in doc['checkpoints']:
        if type(c) is not dict or type(c.get('tick')) is not int or c['tick'] <= previous:
            raise ValueError('ticks must be nonnegative and strictly increasing')
        if type(c.get('state')) is not dict or not c['state']:
            raise ValueError('missing checkpoint state')
        previous = c['tick']
    return doc

def difference(a,b,path=()):
    if type(a) is not type(b):
        return path
    if type(a) in (dict,list):
        fields = sorted(set(a)|set(b)) if type(a) is dict else range(max(len(a),len(b)))
        for f in fields:
            if type(a) is dict:
                missing = f not in a or f not in b
            else:
                missing = f >= len(a) or f >= len(b)
            if missing:
                return path+(f,)
            d = difference(a[f],b[f],path+(f,))
            if d is not None:
                return d
    elif a != b:
        return path
    return None

def compare(a,b):
    d = difference(a['conditions'],b['conditions'])
    if d is not None:
        raise ValueError('conditions differ at ' + json.dumps(d))
    left, right = a['checkpoints'], b['checkpoints']
    result = dict(builds=[a['build'],b['build']], compared=0, last_equal_tick=None)
    for i in range(max(len(left),len(right))):
        ticks = [seq[i]['tick'] if i<len(seq) else None for seq in (left,right)]
        if ticks[0]!=ticks[1]:
            return 1,dict(result, difference='checkpoint coverage', ticks=ticks)
        d = difference(left[i]['state'],right[i]['state'])
        result['compared'] += 1
        if d is not None:
            return 1,dict(result,difference='state',tick=ticks[0],field=d)
        result['last_equal_tick']=ticks[0]
    return 0,dict(result, equal_at_supplied_checkpoints=True)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('baseline',type=Path)
    cli.add_argument('candidate',type=Path)
    args=cli.parse_args()
    try:
        status, report=compare(read(args.baseline),read(args.candidate))
    except (ValueError,OSError,RecursionError) as error:
        cli.error(str(error))
    print(json.dumps(report))
    sys.exit(status)
