"""Independent numerical probes. Synthetic analogs, NOT actual project playtests."""
import math, json

def relief(depth):
    # A section at a 45-degree virtual grazing ray casts a depth-sized shadow.
    # Reference is a hypothetical measured 35 mm depth, not real Persepolis.
    return {"shadow_mm": depth / math.tan(math.pi / 4), "untouched_mm": 0}

def wave(u):
    # A horizontally displaced sheet x=1.25*u, height=.5*u.
    return .5*u

def contact_event(actual_contact, actual_travel, slip):
    return {"footfall": bool(actual_contact and actual_travel > 0),
            "friction": float(actual_contact)*max(0, slip), "control": "unchanged"}

def run():
    # Distinguish good/defective outcomes, not visual quality.
    a,b,again = relief(0), relief(35), relief(0)
    assert a==again and abs(b["shadow_mm"]-35)<1e-8 and b["untouched_mm"]==a["untouched_mm"]
    target=1.; old=wave(target); u=target/1.25; new=wave(u)
    assert abs(1.25*u-target)<1e-12 and abs(new-.4)<1e-12 and abs(old-.5)<1e-12
    blocked=contact_event(False,0,2); rolling=contact_event(True,1,0); sliding=contact_event(True,1,2)
    assert not blocked["footfall"] and blocked["friction"]==0
    assert rolling["footfall"] and rolling["friction"]==0 and sliding["friction"]==2
    return {"scope":"synthetic numerical probes only; no actual site assets, player behavior, audio output, browser or GPU verified",
     "cases":[{"name":"relief side-light positive/control and baseline repeat","status":"PASS","baseline":a,"candidate":b,"repeat":again},
              {"name":"displaced water contact math","status":"PASS","naive_height_m":old,"correct_height_m":new,"residual_m":1.25*u-target},
              {"name":"blocked vs rolling vs sliding event mapping","status":"PASS","blocked":blocked,"rolling":rolling,"sliding":sliding}],
     "actual_world_pilots":[{"name":n,"status":"UNVERIFIED"} for n in ("Persepolis","McBoat","Sandline")]}
if __name__=="__main__":
    print(json.dumps(run(),indent=2))
