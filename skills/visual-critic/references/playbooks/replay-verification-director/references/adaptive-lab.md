# Adaptive Lab

Test a choice of expertise by changing one observation and keeping the question fixed. This extension to Simulation Lab uses Python 3.10 or later and the packaged advisor. It needs no network, credentials or game runtime.

From the replay-verification-director playbook directory run the following commands.

```sh
python3 -B scripts/adaptive_lab.py
python3 -B scripts/adaptive_lab.py --details
python3 -B scripts/adaptive_lab.py --html comparison.html
```

The last command writes a new standalone comparison. Pick a case, switch between the original question and the added evidence, then compare the four modes. Existing files are protected.

Each of 16 questions runs in Quick, Deep, Exploratory and Adversarial. A clean request establishes the first choice. One unsigned synthetic observation changes which comparison is worth doing. A second clean request must reproduce the first result exactly. The 64 pairs cover changes in steering, contact, sound, thermal behavior, sightlines, temporal reconstruction, occupancy, learning, lens, touch, motivation, footsteps, residency, atmosphere, procedural film and access. Each expected result is specified outside the selector. A failed expectation produces a nonzero exit code. This is a deterministic regression suite. It cannot estimate native invocation or real-world improvement.

To investigate a miss, locate the first change in the selected decision. Ask whether the evidence really discriminates before tuning any cue. Keep a separate, unseen example using different words and a neighboring case where a switch would be wrong. Unrelated guides raise reading cost. Prematurely excluding an upstream owner can be much worse. Preserve the case where both explanations survive.

For a manually reviewed case use the game-director package and scripts/adaptive.py with references/analysis-example.json. Delete only the last observation in a working copy to see the first handoff. Restore it without supersedes to see conflicting evidence pause the verdict. Set max_bytes to zero to check that an incomplete reading bundle cannot pass.

## Independent comparison

From game-director run `python3 -B scripts/route_review.py pairs.json` on recorded, previously blinded reviews after labels are revealed. To try the data format, use the synthetic pair below. Its declarations are illustrative. Do not count it in a real review.

```json
[
  {
    "case": "illustrative-turn",
    "rubric": "actionability-v1",
    "blind": true,
    "holdout": true,
    "reviewer": "reviewer-C",
    "baseline": {
      "author": "A", "evidence": "same-tape-01", "control": "normal turn",
      "decision": "Reduce damping", "preserved": true,
      "budget": 12000, "guide_bytes": 4800, "useful": 2
    },
    "adaptive": {
      "author": "B", "evidence": "same-tape-01", "control": "normal turn",
      "decision": "Check accepted yaw on release before changing damping", "preserved": true,
      "budget": 12000, "guide_bytes": 6300, "useful": 3
    }
  }
]
```

Predeclare the same rubric, case, build, immutable evidence set, budget and control. Grade 0 for unsupported advice, 1 for a plausible observation, 2 for a proposed action, 3 for an action grounded in a discriminating test and 4 when a verified outcome also survives a counterexample. Record actual guide bytes read. A lost control dominates the grade. Exclude unobserved or double-failed controls. Report extra cost alongside wins, losses and ties. Any excluded pair yields exit 1. Missing or duplicate case sets are invalid. Inspect provenance separately. Do not tune the selector on the holdout or infer a population effect from a few pairs.
