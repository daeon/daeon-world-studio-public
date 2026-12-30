"""Synthetic paired pilot: deterministic abstract traversal. Not a physical fluid solver."""
from dataclasses import dataclass
import unittest

@dataclass(frozen=True)
class Run:
    x: int
    y: int
    collision: bool
    cause: str | None
    trace: tuple
    cues: tuple

# Integer world units, positions at fixed ticks. A signed one-way current in
# the middle reach; shelter reduces lateral speed, not the player's command.
def field(x, y, strength):
    if x < 2 or x > 5 or abs(y) >= 4:
        return 0
    return strength

def run(strength, steering=0, graphics=True, start_y=0, rock=True):
    x, y = 0, start_y
    hit = False
    cause = None
    trace, cues = [], []
    for tick in range(8):
        flow = field(x, y, strength)
        cues.append(flow if graphics else None)
        # One authoritative update per tick. Rendering only reads flow.
        x += 1
        y += steering + flow
        # At x=4 a small rock clearance is evaluated, not inferred from foam.
        if rock and x == 4 and abs(y - 2) == 0:
            hit, cause = True, "rock-contact"
        trace.append((tick, x, y, flow, cause))
        if hit:
            break
    return Run(x, y, hit, cause, tuple(trace), tuple(cues))

class Pilot(unittest.TestCase):
    def test_calm_control(self):
        self.assertEqual(run(0), run(0))
        self.assertEqual(run(0).y, 0)
        self.assertFalse(run(0).collision)
    def test_flow_changes_decision(self):
        self.assertTrue(run(1).collision)
        self.assertFalse(run(1, steering=-1).collision)
    def test_visual_tier_independent(self):
        a,b=run(1),run(1,graphics=False)
        self.assertEqual(a.trace,b.trace)
        self.assertEqual(a.cause,b.cause)
        self.assertTrue(all(c is None for c in b.cues))
    def test_direction_reversal(self):
        a,b=run(1,rock=False),run(-1,rock=False)
        self.assertEqual(a.y,-b.y)
        self.assertEqual(a.cues,tuple(-c for c in b.cues))
    def test_sheltered_control(self):
        self.assertEqual(run(1,start_y=4),run(-1,start_y=4))
    def test_near_miss(self):
        self.assertEqual(run(1).cause,"rock-contact")
        self.assertIsNone(run(1,steering=-1).cause)
    def test_cue_is_field(self):
        a=run(1)
        self.assertEqual(a.cues,tuple(t[3] for t in a.trace))
    def test_restart_has_no_residue(self):
        a=run(1);run(-1);self.assertEqual(a,run(1))
if __name__=="__main__":
    unittest.main()
