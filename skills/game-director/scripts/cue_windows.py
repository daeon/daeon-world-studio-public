"""Compare cue timing against one measured or modeled input deadline.

Read a local JSON record. The output is a diagnostic, never a playtest receipt.
Each cue can convey one or several facts. A choice needs all required facts.
"""
import argparse
import json
import math
from pathlib import Path

SCREENS = {'world', 'instrument', 'hud', 'caption'}
CHANNELS = SCREENS | {'audio', 'haptic'}
CONDITIONS = {
    'all': set(),
    'audio_only': CHANNELS - {'audio'},
    'muted': {'audio'},
    'optional_hud_hidden': {'hud'},
    'muted_and_optional_hud_hidden': {'audio', 'hud'},
}

def clock(x):
    if type(x) not in (int, float) or not math.isfinite(x):
        raise ValueError('time must be finite milliseconds on the occurrence clock')
    return x

def names(items):
    if not isinstance(items, list) or not items or not all(isinstance(i,str) and i.strip() for i in items):
        raise ValueError('expected a nonempty list of named facts')
    if len(items) != len(set(items)):
        raise ValueError('duplicate fact')
    return set(items)

def compare(record):
    if not isinstance(record,dict) or record.get('basis') not in ('schedule','delivery'):
        raise ValueError('choose schedule or delivery for one run')
    required = names(record.get('required'))
    deadline = clock(record['last_input_ms']) if record.get('last_input_ms') is not None else None
    cues = record.get('cues')
    if not isinstance(cues,list):
        raise ValueError('expected cues')
    observations=[]
    for cue in cues:
        if not isinstance(cue,dict) or cue.get('channel') not in CHANNELS:
            raise ValueError('unknown cue channel')
        facts = names(cue.get('facts'))
        if not facts <= required:
            raise ValueError('list only facts relevant to this decision')
        observations.append((cue['channel'], clock(cue.get('at_ms')), facts))
    results={}
    for condition, removed in CONDITIONS.items():
        first={}
        for channel, at, facts in observations:
            if channel in removed:
                continue
            for fact in facts:
                first[fact]=min(first.get(fact,at),at)
        missing=sorted(required-first.keys())
        ready=None if missing else max(first.values())
        margin=None if ready is None or deadline is None else round(deadline-ready,3)
        results[condition]={'missing_facts':missing,'complete_at_ms':ready,'margin_ms':margin}
    return {'basis':record['basis'], 'conditions':results,
            'limits':'Mechanical subtraction only. Recognition, actual alternate-mode behavior, phone usability and emotion remain unknown.'}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record',type=Path)
    args=parser.parse_args()
    print(json.dumps(compare(json.loads(args.record.read_text(encoding='utf8'))), indent=2))
