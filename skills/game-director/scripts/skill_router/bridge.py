"""Use the shipped compiler, planner and actual resource sizes."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
REF = ROOT
sys.path.insert(0, str(REF / 'scripts'))
import adaptive
import analysis_index as index
import catalog
import plan as planner
import route as native
import route_review
from check import unique_map

def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'), object_pairs_hook=unique_map)

CAT = native.CATALOG
CAPS = native.CAPABILITY_DEFS
REG = native.REG
DIRECTOR = native.DIRECTOR
require = native.require
family = index.family
canonical = index.canonical

baseline = adaptive.analyze

def cost(resources):
    return sum((ROOT.parent / path).stat().st_size for path in {r['path'] for r in resources})
