"""Optional second-stage experiment. Treat a proposed match and an approved handoff separately."""

import re
from .bridge import read, require, index, family
from .router import advise


# Classify the operation, never the name of a project, asset, or reference.
COPY = re.compile(r"""\b(?:
    renam(?:e|ing)|reword|proofread|copyedit|transcribe|alphabeti[sz]e|capitali[sz]e|typo|spelling|punctuation|
    (?:translate|shorten|rewrite|rephrase|reorder|sort|replace|update|correct|swap|change|edit|use|set|repeat|add|remove|give|print|list|return|provide|show|tell)\b
    [^.;!?]{0,85}\b(?:caption|labels?|wording|word|credits?|headings?|titles?|filenames?|file\s+name|names?|legend|single\s+line|thumbnails?|suffix|prefix|symbol|glyph|text\s+only|button\s+text|path\s+to|static\s+font|menu\s+item|subtitles?|line\s+of\s+text|approved\s+icon)\b|
    (?:round(?=\s+(?:(?:the|these|all)\s+)?(?:\d|values?|numbers?|figures?|prices?|totals?|scores?|amounts?))|spell|pluralize|credit(?!\s+for\b)|transcribe)\b|
    (?:what(?:'s|\s+is)|where(?:'s|\s+is)|give\s+me|list)\b.{0,55}\b(?:file\s+path|exact\s+name|filename|guide\s+path)\b
    )""", re.I|re.X)
CONSEQUENCE = re.compile(r"""\b(?:
    mirrored?|direction|reading\s+order|bidi|right.to.left|rtl|digits?|numerals?|glyphs?\s+(?:overlap|break|join)|
    clips?|overlap\w*|occlu\w*|truncat\w*|misread\w*|confus\w*|illegible|unreadable|readability|
    causes?|broken|lost|disappears?|miss(?:es|ed|ing)|leaks?|revers\w*|can.t|cannot|twice|doubled?|resets?|mislead\w*|
    changes?\s+(?:what|which|how|who|the\s+rules)|should\s+(?:show|teach|adapt|warn|follow|track)|
    (?:diagnose|investigate|redesign|rebalance|reproduce|prove|decide|profile|benchmark|measure|verify|implement|debug|test|design|teach|prevent|why)\b|
    (?:also|separately|and)\s+(?:fix|add|improve|enable|disable|build|create|make|allow|restore|repair|adjust|tune)
    )""",re.I|re.X)
META = re.compile(r"""\b(?:
    what\s+(?:question|assumptions?|decision|information|evidence|would\s+you\s+need)|
    which\s+(?:question|assumptions?|decision|information|evidence)|
    (?:haven.t|have\s+not|before\s+we|yet\s+to)\s+(?:decid\w*|pick\w*|choos\w*)|
    (?:scop\w*|frame|formulate|narrow|choose|ask|name|identify|define|clarify|settle)\s+(?:the\s+|a\s+|one\s+|my\s+|our\s+)?(?:first\s+|actual\s+)?(?:decision|question|problem|brief)|
    how\s+(?:much|deep|far)\s+(?:research|investigation|analysis|should\s+(?:we|i)\s+(?:look|dig|go))|
    (?:don.t|do\s+not|without)\s+(?:diagnos\w*|assign\w*|picking|choosing)|
    (?:no|without)\s+(?:specific|chosen|concrete|clear)\s+(?:outcome|goal|decision|question|task|problem|brief)|
    (?:what|where)\s+(?:should|do|would)\s+(?:we|i|you)\s+(?:start|ask|look\s+at\s+first)
    )""",re.I|re.X)
COMPARISON = re.compile(r'\b(?:compare|comparison|difference|different|both runs|two builds|mismatch|diverg\w+|first difference|parity)\b',re.I)

def halt(result,state,reason,reopen):
    """Withhold all assignments together. No substitution, partial reading or authority."""
    dropped=result['selection']
    result.update(status=state,selection=[],team=[],coordinator=None,implicit=[],chosen=[],held=[],
                  steps={},plan=None,schema_brief=None,action=reason+' '+reopen,
                  review=dict(stage='independent',status='pending',excluded_authors=[]))
    result['context'].update(bytes=0,guides=[],deferred=[])
    result['guard']=dict(decision=state,basis=reason,resume=reopen,withheld=dropped)
    result['timeline']=[dict(after='brief',state=state,mode=result['mode'],selected=[],
                             added=[],retired=[],withdrawn=[],proposed_bytes=0)]
    return result

def guarded(brief,*,max_team=None,project=None):
    # Ranking is local even for a declined handoff. Inspecting a suggestion reads no guide.
    out=advise(brief,method='hybrid',max_team=max_team,project=project,creative=True)
    out['method']='guarded hybrid'
    q=index.without_links(out['question']).replace('’',"'")
    out['guard']=dict(decision='pass',basis='Provisional recommendation only.',withheld=[])
    if out['scope']!='automatic' or brief.get('observations') or out['status'] in ('reconcile','budget'):
        out['guard']['basis']='Retain the named scope, evidence history or blocking condition.'
        return out
    if COPY.search(q) and not CONSEQUENCE.search(q):
        return halt(out,'direct','The operation appears to be a literal edit or lookup.',
                    'Reopen if it changes behavior, legibility, timing or any decision a visitor can make.')
    if META.search(q) or not index.words(q):
        return halt(out,'inspect','The decision is still open.',
                    'Identify one action someone can take and two observations that would change it before choosing a craft.')
    if out['status']=='compare':
        weak=[v['key'] for v in out['chosen'] if not v.get('relation') and not v.get('cue')
              and len(v.get('concepts',[]))<2 and v.get('score',0)<.48]
        if weak:
            out['guard'].update(decision='review',basis='A single weak association needs a comparison before handoff.',
                                resume='Identify the first failing step and match it to one successful run.')
        # Known-fault testing must not contaminate the natural A/B measurement.
        if COMPARISON.search(q) and 'replay' in out['team']:
            for key,p in out['steps'].items():
                if family(key)=='replay':
                    p['vary']='Keep both original runs untouched. Align initial conditions and inputs, then find the first differing state or event. Test the detector on a separate copy only.'
                    p['challenges']='If accepted states agree, compare the first differing displayed frame.'
                    p['alternative']='perception'
                    p['supports']='An earlier state mismatch places the next check upstream of presentation.'
                    p['omitted_case']='Do not use an injected failure in either natural run.'
                    p.pop('follow_up',None)
                    p['hold_fixed']=[*out['protect'],'Unmodified originals, matched input and time base.']
            from .trials import schema_brief
            from .bridge import planner
            out['action']=' '.join(e['vary'] for e in out['steps'].values())
            out['schema_brief']=schema_brief(out['selection'],out['steps'],q,out['protect'])
            out['plan']=planner.plan(brief=out['schema_brief'],mode='audit',project=project)
            out['held']=[dict(key='perception',family='perception',held='Await a clean state comparison.',
                              reopen_if='Inspect the view if the recorded states agree.')] if 'perception' not in out['team'] else []
            out['guard']['basis']='Separate natural divergence from an injected control fault.'
    return out
