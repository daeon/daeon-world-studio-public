# SUNDOWN experiments

Use Node 22 or later in the Replay & Verification playbook directory. No installation or network access is required. Work in a scratch directory for output. The baseline is an original small model. Every experiment runs a control and a deliberate fault. Both must be discriminated. Exit 1 indicates a failed expectation or pacing target. Exit 2 indicates invalid input. The JSON contains results for each pair and the model fingerprint.

```sh
node scripts/sundown.mjs
node scripts/sundown.mjs --records /tmp/first-route.json
node scripts/sundown.mjs --records /tmp/second-route.json
node scripts/compare.mjs /tmp/first-route.json /tmp/second-route.json
python3 -B scripts/replay_record.py /tmp/first-route.json /tmp/second-route.json
```

Choose fresh output names. See the [replay protocol](lab.md) for evidence boundaries. In the authoring repository use `python3 -B tools/world_studio.py sundown`. The [models](../scripts/sundown-model.mjs) also export the component functions for adapters.

| Experiment | What the fixture checks | What to substitute before deciding |
|---|---|---|
| skyline | Haze over near and far samples at three densities. Clipping destroys the separation from a rival. | Open [Approach study](../scripts/sundown-review.html) locally. Compare matched screenshots at a turn, on return and on a low tier. |
| identity | Three state shapes and linear luminance margins. A repeated silhouette and lost contrast break the cue. | Use actual symbols, two crops and grayscale. Ask a newcomer to locate and interpret the action. |
| traps | 10,000 seeded 11 × 11 cell layouts. An independent search tries to leave the center. Sealing each 97th origin must trap 103. | Substitute swept collision and legal movement with the real capsule, never infer mesh safety from cell reachability. Report rescue use separately. |
| jumps | Seven input tapes at 30/60/90/120 Hz, fixed 120 Hz simulation. Includes a late press, a buffer, cancellation, an impossible gap and a bounded spring. A presentation writer perturbs the root. | Replace the runner adapter with the actual host. Add pursuit, sampled touch and hitches. Keep a clean miss. Inspect body and accessory separately. |
| lesson | A synthetic group includes a dropout. Substituting a prompted completion lowers independent transfer within a minute. | Feed transfer(rows,seconds) unique id, elapsed seconds and result of quit, miss, hint or transfer. Define transfer before testing on a changed route. |
| town | Compare repaired and untouched districts across two hours and repeat loading. A night-only false repair contaminates the control. | Replay real saves, unloaded cells and reversal. Ask which change came from the player with badges hidden. |
| clock | Early, simultaneous, late and absent calls across a save. A cosmetic transition leaves identical offers. | Log opportunity sets at adjacent host ticks, the first usable warning, and a tour with time pressure off. |
| purse | Backward induction over two legs separates two skill estimates. A large fee makes continuing unattractive to both. | Supply decision(legs) with bank, win, salvage, cost and p per leg in a common unit. Compare to observed choices and loss tolerance. |
| endurance | A 20-minute synthetic stream is compared to late degradation. A pooled p95 can hide a bad minute. | Use contiguous presentation intervals on the target device, fixed route and quality. Record temperature separately. |
| touch | Two orientations retain separate accept and cancel targets. Overlap defeats the control. | Use hitTest(width,height,actions,minSize) with CSS pixels inside the usable area. Each action has id, x, y, w and h. Exercise focus, real taps, resize and cancellation manually. |

## A useful counterexample

The paired scene viewer averages linear sRGB luminance around two matching points. A tiny gap can be intentional camouflage. A large gap may belong to an irrelevant sign. Bind each screenshot to build, view, aspect, input tick, quality and exposure. Match the subject before comparing. A mismatched crop, lightning flash or missing asset is reason to recapture. Store the untouched frames and record the observer’s unaided prediction separately.

## Frame intervals from an external capture

Run `node scripts/sundown.mjs --trace capture.json`. Supply a JSON object with nonempty strings build, run, device and quality, numeric targetHz and intervals, an ordered array of positive frame durations in milliseconds. No leading timestamp. A trace shorter than 1,200,000 ms or an interval above one minute is rejected. Do not splice recordings. A foreground interruption warrants a new run and a separate recovery test.

The sample policy assigns each frame to its start minute, including a final partial bucket. It flags a minute with over 5% of intervals above 1.05 times budget or any interval over three budgets. Check p95, p99, worst interval and missed fraction together. These are local review thresholds. Passing cannot demonstrate thermal cause, uninterrupted capture, battery performance or comfort. Compare the same tier and route after warmup before attributing a difference. A studio target of 60 Hz allows roughly 16.67 ms for a displayed frame.
