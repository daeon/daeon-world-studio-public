"""Local retrieval over the studio catalog. Suggestions are hypotheses, never source reads."""
from collections import Counter
import json
from math import log
import re
from unicodedata import normalize

from route import (BY_ID, CAPABILITY_DEFS as CAPS, DIRECTOR, REG, ROLES, ROOT,
                   resolve, resolve_capability)

PROFILES = json.loads((ROOT / 'references/analysis-map.json').read_text(encoding='utf8'))
METHODS = frozenset('''semantic-discovery expertise-ranking dynamic-routing blind-spot-detection
dialectical-analysis adaptive-depth context-management experiment-selection routing-evaluation
analysis-synthesis'''.split())
STOP = set('''a an and are as at be but by can change changed could director do does down
for from game has have how i if in into is it its me more my need new of on one only or our
out over should so some that the their them then this to up use we what when where which who
why with world would you your analysis analyse analyze player players first after before just
make through about project feel feels'''.split())


def canonical(name):
    owner = resolve(name)
    return resolve_capability(name) or (DIRECTOR if owner == DIRECTOR else BY_ID[owner])


def family(key):
    return BY_ID.get(resolve(key), DIRECTOR)


def words(text):
    return ' '.join(re.findall(r'[^\W_]+', normalize('NFKC', text).casefold()))


def terms(text):
    return {w for w in words(text).split() if len(w) > 2 and w not in STOP}


def without_links(text):
    return re.sub(r'(?:https?://|www\.)\S+', ' ', text, flags=re.I)


def record(key):
    if key in REG:
        row = ROLES[REG[key][0]]
        return row['title'], row['when'], row['skip'], row.get('aliases', [])
    row = CAPS[key]
    return row['title'], row['trigger'], row['exclude'], row.get('aliases', [])


def make_index():
    docs = {}
    frequencies = Counter()
    # Analysis methods are tools for examining a subject. Matching them to their
    # own descriptions would manufacture demand for another analysis.
    for key in [*REG, *(k for k in CAPS if k not in METHODS)]:
        title, trigger, _, aliases = record(key)
        names = {words(x) for x in [title, key, *aliases] if len(words(x).split()) > 1}
        cues = PROFILES.get(key, {}).get('cues', [])
        vocab = terms(' '.join([title, trigger, *aliases]))
        frequencies.update(vocab)
        docs[key] = (sorted(names), sorted(set(cues)), vocab)
    return docs, {w: log((1 + len(docs)) / (1 + n)) for w, n in frequencies.items()}


DOCS, IDF = make_index()


def hits(text):
    """Match relationships, multiple rare terms or named subjects. Abstain on weak overlap."""
    raw = without_links(text)
    raw = re.sub(r"\b(?:not about|ignore|skip|exclude|excluding|unrelated to|avoid|not the|not a|not an|not)\s+"
                 r"(?!fun\b|working\b|responding\b)[^,.;!?\n]*?(?=\s+(?:but|instead|and focus)\b|[,.;!?\n]|$)",
                 ' ', raw, flags=re.I)
    line = ' ' + words(raw) + ' '
    query = terms(raw)
    for key, (names, cues, vocab) in DOCS.items():
        phrases = [p for p in names + cues if ' ' + p + ' ' in line]
        # Two concepts may be separated by a clause, appear in either order,
        # or describe an effect without naming its implementation.
        links = PROFILES.get(key, {}).get('relations', [])
        for subjects, effects in links:
            a, b = (next((s for s in group if ' ' + s + ' ' in line), None)
                    for group in (subjects, effects))
            if a and b:
                yield key, 10, a + ' / ' + b
                break
        if phrases:
            phrase = max(phrases, key=lambda x: (len(x.split()), len(x), x))
            score = 6 + min(6, 2 * (len(phrase.split()) - 1)) + (2 if phrase in names else 0)
            # A complaint about legibility is weaker than an identified
            # projection or mechanism. Keep it visible as an alternative.
            if phrase in ('unreadable', 'illegible', 'blur', 'blurry', 'dizziness', 'silent'):
                score -= 1
            yield key, score, phrase
            continue
        overlap = sorted(query & vocab, key=lambda w: (-IDF[w], w))[:3]
        rarity = sum(IDF[w] for w in overlap)
        if len(overlap) >= 2 and rarity >= 7.0:
            yield key, min(5, int(rarity / 2)), ' + '.join(overlap)


def shortlist(question, observations):
    # Judge scope first. Support against a capability rejects that particular
    # mechanism. A rejected decision excludes its whole family for this pass.
    ranks, against, support = {}, {}, {}
    def put(key, weight, origin, hint):
        if key not in ranks or weight > ranks[key][0]:
            ranks[key] = (weight, origin, hint)

    for key, value, reason in hits(question):
        put(key, value, 'brief', reason)
    for event in observations:
        for key in event['against']:
            against.setdefault(key, []).append(event['id'])
        for key in event['supports']:
            support.setdefault(key, []).append(event['id'])
            put(key, 40, event['id'], 'explicitly relevant observation')
        # Avoid turning a discarded explanation mentioned in a signed result
        # into an independent vote in its favor.
        if not event['supports'] and not event['against']:
            for key, value, reason in hits(event['text']):
                put(key, 16 + value, event['id'], reason)
    result, conflicts, excluded = [], [], []
    for key, (weight, origin, hint) in sorted(ranks.items(), key=lambda item: (-item[1][0], item[0])):
        veto = sorted({eid for k in {key, family(key)} for eid in against.get(k, [])})
        if veto:
            if key in support:
                conflicts.append(dict(key=key, supports=support[key], against=veto))
            excluded.append(dict(key=key, against=veto))
            continue
        title, when, skip, _ = record(key)
        result.append(dict(key=key, specialist=resolve(key), title=title, basis=origin, signal=hint,
                           fit=when, reconsider_if=skip, priority=weight))
    return result, conflicts, excluded
