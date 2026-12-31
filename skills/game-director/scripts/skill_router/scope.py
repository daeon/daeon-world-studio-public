"""Extract obligations conservatively. Direct pins and structured controls remain authoritative."""
import re
from .bridge import index, native

EDITORIAL = re.compile(r'\b(?:summari[sz]e (?:a |the )?corporate|translate (?:these |the )?\w+ sentences?|typos?|spelling|alphabeti[sz]e|proofread|punctuation|reformat|grammar|rename only|correct the spelling|word count|sort alphabetically|copyedit|capitalization|capitalisation|rewrite this (?:sentence|paragraph)|translate (?:this|these|the following) (?:sentence|paragraph|text)|format this|summari[sz]e (?:this |the )?(?:email|meeting|article|text|notes)|draft (?:a |an )?(?:short |brief )?(?:email|letter|note)|resignation|printer|knitting|grocery|invoice)\b', re.I)
PROTECTED = re.compile(
 r"^(?:(?:and |please )?(?:keep|preserve|preserving|protect|ignore|skip|exclude|avoid changing|leave|retain|don't touch|do not|don't|no (?!response|feedback|one|control|longer|confirmation|sound|audio|way|prompts?|indication|warning|cue)|do not touch|do not change|don't change|without (?:changing|touching|altering)|not about|no changes? to|no need (?:for|to)|no new|not (?:the |a |an |physics|audio|camera|lighting|rendering|controls|sound))\b|(?:aim|target|maintain|keep|shoot) (?:for )?(?:a |the )?(?:steady |stable )?\d+\s*fps\b|(?:at |with )?\d+\s*fps(?: on mobile)?$)", re.I)
STABLE = re.compile(r"\b(?:unchanged|already (?:exists?|correct|works?|accurate|fixed|right)|stays? (?:the same|fixed|intact|unchanged)|(?:is|are|looks?|sounds?|remains?|were|seems?) (?:already )?(?:fine|correct|approved|final|fixed|stable|accurate|unchanged|settled|intact|right|locked|sound)|works? (?:fine|correctly|perfectly|as intended))\b",re.I)
SPLIT = re.compile(r'[.;!?\n]+|\s+(?:but|whereas|separately|instead focus on|plus also|and also|also please|in addition|and separately|and then)\s+|,\s+(?=(?:not\b|without|keep|preserv|leav|don.t|do not|only |no |ignore|also |while |then |aim |just |instead |except |with (?:no|the same)|[a-z ]{1,24}unchanged))|\s+(?=without (?:chang|touch|alter)|while (?:keep|preserv|leav)|(?:and |then )(?:whether|ensure|persist|allow|restore|add|build|create|redesign|tune|design|fix|implement|improve|change|compare|test|check|measure|profile|verify|investigate|make|introduce|reduce|raise|give|show|teach|bring|adjust|repair|rework|rebalance|keep|preserve|leave|play|record|explain|decide|choose|provide)\b)', re.I)

# Broad art direction is an intent. A quality adjective alone cannot select a craft.
def _terms(pattern):
    return re.compile(r'\b(?:' + pattern + r')\b', re.I)


_VISUAL = _terms(r'graphics|visuals?|art direction|look and feel|graphical worlds?|scenery|landscapes?')
_CHANGE = _terms(r'overhaul|upgrade|transform|reimagine|redesign|improve|change|create|enhance|revamp|'
                 r'beautify|make|dramatic\w*|exquisite\w*|breathtaking|gorgeous|beautiful\w*')
_LOCAL = _terms(r'settings?|menus?|options?|ui|hud|icons?|buttons?|logos?|labels?|sliders?|preset|cards?|'
                r'drivers?|benchmark\w*|debug\w*|fix|bug|glitch|regression|flicker\w*|crash\w*|typo|only|'
                r'don.t|never|not|avoid|ignore|skip|disable|text|copy|rename|profile|shader|tutorial|'
                r'what is|how does|accessibility|audio|music|sound|onboarding|instructions?|draw calls?|'
                r'typography|poster|wallpaper|capture|trailer|photo|fonts?|gpu|optimi[sz]e|latency|'
                r'physics|performance|test|compare|sales|explain|translate|history|review|reproduce|'
                r'compiler|dialogue|ads|dialog|subtitle|titles?|copywriting|errors?|tyres?|wheels?|clipping')
_PLACE = _terms(r'worlds?|landscapes?|environment|scenery|scene|districts?|islands?|city|valley|desert|mountains?')
_SENSE = _terms(r'immersive|beautiful\w*|gorgeous|breathtaking|exquisite\w*|tactile|taste|tangible|lifelike|stunning|feel real')
_INTRO = _terms(r'yes|okay|ok|great|thanks|thank you|agreed|'
                r'(?:i|we) (?:like|love|agree with) (?:your|this|that|the) (?:idea|suggestion|plan|direction|approach)s?|'
                r'(?:i|we) (?:want to|would like to) make (?:additional|further|some|more) changes')
_WEATHER = _terms(r'feel (?:like (?:ice|snow|a furnace)|(?:so |more |almost )?(?:freezing|frozen|cold|hot|humid|'
                  r'dusty|sun.baked|dry|misty|salty|windswept|icy|sweltering|frigid|muggy|damp|arid))')
_PHYSICAL = _terms(r'hands?|body|skin|controller|phone|device|motor|engine|temperature sensor|haptics?|keys?|'
                   r'vibration|weapons?|fingers?|startup|battery|food|recipe|coffee|drink|characters?|avatar|npc|person')


def world_upgrade(parts):
    """Limit this override to a single broad ask, leaving mixed work to the planner."""
    candidates = []
    for part in parts:
        if _INTRO.fullmatch(part):
            continue
        if re.fullmatch(r'(?:(?:all of it|it|this|that|the last change) (?:was|is) )?too subtle', part, re.I):
            continue
        candidates.append(part)
    if len(candidates) != 1:
        return False
    q = candidates[0]
    if _LOCAL.search(q) or EDITORIAL.search(q):
        return False
    if _WEATHER.search(q) and not _PHYSICAL.search(q):
        # A capitalized subject is a tentative place cue, never a factual identification.
        if _PLACE.search(q) or re.search(r'(?i:\bmake) [A-Z][\w-]+(?: [A-Z][\w-]+){0,3} feel\b', q):
            return True
    if _VISUAL.search(q) and re.search(r'\bwhat about\b.*\b(?:look|world|game|scene)\b', q, re.I):
        return True
    return bool(_CHANGE.search(q) and (_VISUAL.search(q) or (_PLACE.search(q) and _SENSE.search(q))))


def selectors(text):
    """Recognize a whole name, @mention, or an explicit use/ask/only directive, never a URL."""
    plain = index.without_links(text).strip().rstrip('?.!')
    if not plain:
        return []
    norm = native.normalized(plain)
    if norm in native.NAMES or norm in native.AMBIGUOUS_INDEX:
        return [plain]
    found = []
    for match in re.finditer(r'(?:^|\s)(?:[@$]|(?:use only|use|ask|consult|route to|only use)\s+[@$]?)', plain, re.I):
        rest = plain[match.end():].strip()
        if not rest or re.search(r"(?:don.t|do not|never|not)\s*$",plain[:match.start()], re.I):
            continue
        words = rest.split()
        for n in range(min(len(words),8),0,-1):
            label = ' '.join(words[:n]).rstrip(',:.?!')
            if not label:
                continue
            normalized = native.normalized(label)
            # Ordinary verbs like "use sound" are not implicit specialist pins.
            if normalized in native.NAMES or normalized in native.AMBIGUOUS_INDEX:
                if ('@' in match.group() or '$' in match.group() or '-' in label or
                    re.search(r'\b(director|architect|studio|critic|lab|engineer|designer)\b',label,re.I)):
                    found.append(label)
                break
    return list(dict.fromkeys(found))

def clauses(question):
    q = index.without_links(question).replace('’',"'")
    q = re.sub(r'\b(?:and |, )?(?:while |but )?(?=(?:do not|don.t|keep|leave|preserve|retain|without (?:changing|altering))\b)', ';', q, flags=re.I)
    q = re.sub(r'\b(?:as|with|targeting|aiming for|aim for) (?:a )?(?:steady |stable )?\d+\s*fps(?: on mobile)?\b',
               lambda m: ';'+m.group(0)+';', q, flags=re.I)
    q = re.sub(r'\b(?:and|,)?\s*(?:with )?(?:no|without) (?:new )?(?:tweaks?|changes?|edits?|fixes?)\s+to\s+', ';no changes to ',q, flags=re.I)
    q = re.sub(r'\b(?:and |plus )(?=(?:the |a |an )?(?:hud|follow camera|chase camera|audio mix|sound mix|skill tree|saved lap|gpu execution|user interface|controls|bird calls?|weather|tutorial|lighting|enemy|menu|ui|touch controls)\b)', ';also ', q, flags=re.I) if re.search(r'\b(?:both|also|separate|independent|add|design|build|create|upgrade|improve|implement|tune|rework)\b',q,re.I) else q
    work, fixed = [], []
    for part in SPLIT.split(q):
        s = re.sub(r'^(?:(?:and|while|then|also|with|please|instead)\s+)+','',part.strip(' ,:'),flags=re.I)
        if not s:
            continue
        if ',' in s and STABLE.search(s.split(',')[-1]):
            s, old = s.rsplit(',',1)
            fixed.append(old.strip())
        scope = PROTECTED.search(s) or STABLE.search(s)
        # Keep a positive decision when a sentence ends with a protected clause.
        pair = re.split(r"\s+(?:while keeping|while preserving|leaving|without altering|without affecting|without modifying|without touching|preserving|and not|not changing|rather than|not the|not a)\s+",s,1,flags=re.I)
        if len(pair)==2 and not PROTECTED.search(s):
            fixed.append(pair[1])
            s,scope = pair[0], STABLE.search(pair[0])
        if scope and not re.search(r'^keep (?:me |it |players? )?(?:fac|follow|track|center|orient|from |coming |playing|exploring|returning|losing|flying|running|moving)',s,re.I):
            fixed.append(s)
        else:
            work.append(s)
    return list(dict.fromkeys(w for w in work if w)), list(dict.fromkeys(fixed))
