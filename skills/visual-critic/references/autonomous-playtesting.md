# Autonomous Playtesting

Use with Replay & Verification to investigate a failure a script can reproduce. Work on an isolated candidate. Capture a fresh run ID, exact build, camera, input recipe, clock and instrumentation. Leave the production build untouched.

## Pick the least misleading experiment

| Claim | Control | What could still fool it |
|---|---|---|
| Contact survives a quality change | Replay normalized inputs and compare ordered snapshots | An omitted timer or a precomputed path |
| A turn became legible | Capture before, during and after the decision, including a reverse view | A histogram misses a small hidden cue |
| A crowd is cheaper | Use a separate timing pass without capture | A lower actor count or a skipped turn |
| A gesture works | Deliver the gesture through the real input surface | Injecting an action bypasses hit testing |

Use [the browser runner](playbooks/replay-verification-director/scripts/observe.mjs) and [adapter contract](playbooks/replay-verification-director/references/lab.md#ridge-crossing). Start with a clean control twice, then add a fault that the proposed check must see. Keep a known dark shot to test false alarms. Stop on mismatched checkpoints or missing data. Preserve a failed trace before narrowing the first interval and replaying the common prefix.

Compare source state, delivery and actual pixels separately. Require an observed backend before claiming its path. A scheduled cue proves neither audible output nor recognition. Distinguish a profile captured in software from a hardware run. If the test can see a defect, send the smallest reproducible case to its owner and repeat with the original control unchanged. Leave release acceptance to an independent reviewer with bound receipts.
