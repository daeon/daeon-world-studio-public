"""Summarize a JSON array of active presentation intervals in ms. Exclude hidden time at source."""
import json, math, sys
from pathlib import Path

def summary(values, budget):
    if not isinstance(values,list) or not values or not math.isfinite(budget) or budget<=0:
        raise ValueError("supply samples and a positive budget")
    if any(type(v) not in (float,int) or not math.isfinite(v) or v<=0 for v in values):
        raise ValueError("invalid frame interval")
    ordered = sorted(values)
    run = longest = misses = 0
    for v in values:
        run = run+1 if v>budget else 0
        longest = max(longest,run)
        misses += v>budget
    return dict(count=len(values),budget_ms=budget,misses=misses,worst_run=longest,
                stalls_over_100ms=sum(v>100 for v in values),maximum_ms=max(values),
                **{f"p{p}_ms":ordered[math.ceil(len(ordered)*p/100)-1] for p in (50,95,99)})

if __name__ == "__main__":
    if len(sys.argv)==1:
        s = summary([16]*94+[40,40,17,90,105,130],20)
        assert (s["p95_ms"],s["p99_ms"],s["worst_run"],s["misses"]) == (17,105,3,5)
        print("Synthetic tail and stall checks passed")
    elif len(sys.argv) in (2,3):
        print(json.dumps(summary(json.loads(Path(sys.argv[1]).read_text()),float(sys.argv[2]) if len(sys.argv)==3 else 1000/60)))
    else:
        sys.exit("frames.py [trace.json [budget_ms]]")
