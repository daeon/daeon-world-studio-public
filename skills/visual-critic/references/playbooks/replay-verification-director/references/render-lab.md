# Rendering comparisons

Run `node scripts/render-lab.mjs` from the replay verification playbook with Node 22+. Append a writable output prefix for the shared HTML viewer and JSON records. In a source checkout use `python3 -B tools/world_studio.py render-lab`. Filter by name because residuals have different units. The limit applies only to its fixture.

Each control and injected fault is evaluated alongside a 240-tick host replay presented at 30, 60, 90 and 120 Hz. Each residual is a deterministic analytic probe measured at the end, independent of cadence. The four schedules check host isolation, not four independent GPU measurements. The 128 paired records should have identical checkpoints with 64 rejected residuals. Four extra records deliberately write from presentation. Three should diverge from the 30 Hz control.

| Probe | Fault | Retest in a real build |
|---|---|---|
| Razor Ridge | Stale lens selects coarse geometry | Pan across a crest and measure outline drift |
| Lantern Field | Centre sampling drops energy | Integrate pre-bloom colour at many phases |
| Rooftop Reveal | Old depth hides the new view | Compare occlusion disabled after a turn |
| Solar Sweep | Angle threshold ignores long shadows | Track the receiver edge at dusk |
| Whiteout | Display clipping erases texture | Compare unclipped radiance with final output |
| Glass River | Mirror inherits eye visibility | Rotate away from the bridge |
| Rapid Banking | Wrong previous depth admits history | Inspect exposed pixels in motion |
| Warp Exit | Old epoch survives travel | Inspect the first new view |
| Thermal Descent | Sustained 25 ms misses are ignored | Record warm device telemetry separately |
| Crowded Bazaar | Ineffective pixel cut retained | Measure submission under the same load |
| Memory Squeeze | Stale capacity selects oversized path | Refuse allocation during a switch |
| Twilight Alley | Probe crosses a wall | Move a blocker with exposure fixed |
| Thin Wire | Centre test breaks continuity | Inspect connected edges under motion |
| Camera Cut | View and cut invalidation omitted | Switch targets and measure recovery |
| Broken Adapter | Fallback status misreported | Verify actual path and guidance |
| Reference Disagreement | Second opinion replaced by first | Inspect independent references before approval |

## Supply measurements

Run `node scripts/render-lab.mjs --trace trace.json` with an object like the following. Supply at least one window of visible intervals to see decisions. Partial windows contribute to overall statistics only.

```json
{"options":{"hz":60,"window":60},"frames":[{"dt":16.7,"workMs":12},{"dt":300,"hidden":true},{"dt":25,"cause":"pixels"}]}
```

All times are milliseconds. Label a background span only with direct evidence. Causes come from instrumentation and may be pixels, shadows, poses, uploads or residency. Omit an uncertain cause. The suggested actions replay a policy on supplied observations. They cannot predict how the device would have responded. Compare matched intervention windows with `trial` from scripts/render-policy.mjs before retaining any cut. Check host and cues independently. Preserve raw input, build, device, rendering path, view, seed, and elapsed warm time.

Use the exported coverage, passes, reuse, drift, pathFor and firstLoss helpers on host-provided samples. They do not read a GPU. For qualify, supply absolute errors from distinct aligned references under a predeclared common limit. The caller must verify provenance. Eligible means a candidate for review, never automatic deployment.
