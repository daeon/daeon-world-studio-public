"""Compare two JSON arrays of {tick,id,receiver,effect,value} one-shot outcomes.
Use stable string identifiers and integer ticks. Quantize value in the producer.
"""
import json, sys, math

def ledger(rows):
    out = {}
    last = -1
    if not isinstance(rows, list):
        raise ValueError("expected a trace array")
    for row in rows:
        key = tuple(row[k] for k in ("id", "receiver", "effect"))
        if not all(isinstance(k, str) and k.strip() for k in key):
            raise ValueError("missing identity")
        if key in out:
            raise ValueError(f"duplicate {key}")
        tick, value = row["tick"], row["value"]
        if type(tick) is not int or tick < 0 or tick < last:
            raise ValueError("invalid tick order")
        if type(value) not in (float, int) or not math.isfinite(value):
            raise ValueError("non-finite outcome")
        out[key] = (tick, value)
        last = tick
    return out

def compare(a, b):
    x, y = ledger(a), ledger(b)
    for k in sorted(x.keys() | y.keys(), key=lambda k: (min(x.get(k,(math.inf,)),y.get(k,(math.inf,))), k)):
        if x.get(k) != y.get(k):
            raise ValueError(f"{k}: {x.get(k)} vs {y.get(k)}")
    return len(x)

if __name__ == "__main__":
    if len(sys.argv) == 1:
        r = dict(tick=1,id="rain1",receiver="field1",effect="wet",value=20)
        assert compare([r], [r]) == 1
        for bad in ([r,r], [], [dict(r,value=2)], [dict(r,tick=-1)]):
            try:
                compare([r], bad)
            except ValueError:
                continue
            raise AssertionError("bad trace accepted")
        print("Synthetic replay and rejection cases passed")
    elif len(sys.argv) == 3:
        from pathlib import Path
        print(compare(*(json.loads(Path(p).read_text()) for p in sys.argv[1:])), "matched outcomes")
    else:
        sys.exit("check.py [baseline.json candidate.json]")
