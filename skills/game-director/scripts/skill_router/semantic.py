"""Offline explicit semantic analysis. Terms project onto catalog concepts, not API embeddings."""
import math
import re
import unicodedata
from collections import Counter, defaultdict
from .bridge import ROOT, index, REG, family, require

STOP = set("""a about above across actually after again against all already also am an and any are as at
be been before behind between both build by can cannot change check compare could current did different
do does doing each else enough even existing everything feel feels fine first fix for from game give go
going had has have help here how i if in into is it its just keep know last learn leave like look
make makes me more most much my need new next no not of old on once one only or other our out over
play player players please really same see set should show so some still than that the their them then
there these they this those through time to too try under until up us use using very want was way we well
what when where which while who why will with without works world would you your design right wrong
question analyze analyse issue investigate idea change choose decide cause actual studio director
earlier later instead need off problem now maybe nothing whether really nobody anything something
already correctly correctly correct clearly request possible asks feature actual specific tell list name summary summarize textually only focus examples findings improvements idea seem seems possible explain ideas possible few best learn lessons benefit inspired borrow could similar better useful evidence given reading file files here link url website repository notes read proposal analyse research references things proposed general something method single brief narrowly question about challenge unrelated analysis suggest help unseen hypothetical discussion simply request asking examples saying assume our i d s t ll ve m re
could might unrelated project build broken names games task research lessons called available default""".split())

# Morphology only. The semantic channel does not import the stock phrase/cue rules.
def root(word):
    if word.endswith('ies') and len(word)>4:
        return word[:-3]+'y'
    if len(word)>5 and word.endswith('ing'):
        word = word[:-3]
        if word[-1] == word[-2] and word[-1] not in 'ls':
            word = word[:-1]
    elif len(word)>4 and word.endswith('ed'):
        word = word[:-2]
    elif len(word)>4 and word.endswith(('shes','ches','sses','xes')):
        word = word[:-2]
    elif len(word)>3 and word.endswith('s') and not word.endswith(('ss','us','is','fps')):
        word = word[:-1]
    if word.endswith('e') and len(word)>4 and not word.endswith('ee'):
        word = word[:-1]
    return word

def features(text):
    tokens = [root(t) for t in re.findall(r'[^\W_]+', unicodedata.normalize('NFKC',text).casefold())
              if len(t)>1 and t not in STOP and not t.isnumeric()]
    return set(tokens) | {' '.join(x) for x in zip(tokens, tokens[1:])}

def dot(x, y):
    return math.fsum(w*y.get(t,0) for t,w in x.items())

def unit(vec):
    denom = math.sqrt(dot(vec,vec)) or 1
    return {t:w/denom for t,w in vec.items()}

class Space:
    def __init__(self):
        lines = (ROOT/'references/routing-concepts.txt').read_text('utf8').splitlines()
        corpus = dict(s.split('|',1) for s in lines if s and not s.startswith('#'))
        require(len(corpus) == len(index.DOCS) and corpus.keys()==index.DOCS.keys(),'concept drift')
        fields = {}
        df = Counter()
        self.labels = {}
        for key, examples in corpus.items():
            title, trigger, _, aliases = index.record(key)
            official = ' '.join([title, trigger, *aliases, REG[key][2] if key in REG else ''])
            # Learn the term-concept matrix from descriptions and multiple example contexts.
            # Avoid accidental ngrams between author-supplied contexts.
            doc = {f:.61 for f in features(official)}
            for ex in examples.split(' / '):
                for feat in features(ex):
                    doc[feat] = max(1,doc.get(feat,0))
            self.labels[key] = title
            fields[key] = dict(sorted(doc.items()))
            df.update(doc.keys())
        self.idf = {t:math.log((len(fields)+1)/(n+.5))**.84 for t,n in df.items()}
        self.columns = defaultdict(dict)
        self.prototypes = {}
        for key, doc in fields.items():
            # Pivoted length normalization prevents very short profiles dominating a single hit.
            pivot = (len(doc)/45)**.21
            for t,tf in doc.items():
                self.columns[t][key] = tf/pivot
        # Second-order similarity. Each prototype is the concept vector of its descriptions
        # with an identity anchor. Words absent from a profile can activate it via neighbors.
        for key, doc in fields.items():
            center = self.project(doc)
            center[key] = center.get(key,0)+1.2
            self.prototypes[key] = unit(center)

    def project(self, weights):
        result = Counter()
        for term, tf in sorted(weights.items()):
            if term not in self.columns:
                continue
            mass = self.idf[term]*tf*(1.38 if ' ' in term else 1)
            for key, strength in self.columns[term].items():
                result[key] += mass*strength
        return unit(result)

    def query(self, text):
        feats = sorted(features(text) & self.columns.keys())
        vec = self.project(dict.fromkeys(feats, 1.0))
        if not vec:
            return {}
        out = {}
        for k,center in self.prototypes.items():
            cos = max(0, dot(vec,center))
            if cos < .025:
                continue
            hits = [t for t in feats if k in self.columns[t]]
            # A singleton from broad official prose remains weak even at high cosine.
            strength = math.fsum(self.idf[t]*self.columns[t][k]*(1.38 if ' ' in t else 1) for t in hits)
            reliability = min(1., strength/4.5)
            score = cos*(.50+.50*reliability)
            order = sorted(hits,key=lambda t:(-self.idf[t]*self.columns[t][k],t))
            out[k] = dict(score=round(score,6), cosine=round(cos,6), mass=round(strength,4), terms=order[:6])
        return out

SPACE = Space()
