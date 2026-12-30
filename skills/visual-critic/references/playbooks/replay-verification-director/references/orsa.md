# Simulation Lab · Lake Orsa

Ask what should change, what should remain stable and which wrong answer might look equally convincing. These eight small models explore design hypotheses. The study uses the visible relationships in a preview. No game source, assets, physical calibration or live observations enter the fixtures.

## Run a comparison

Use Node 22+ from the Replay & Verification playbook directory. The first command only checks. The second writes an HTML explorer and JSON traces to a writable prefix of your choice.

```sh
node scripts/orsa/run.mjs
node scripts/orsa/run.mjs /tmp/orsa
```

Choose a trial, compare control and change, then inspect the deliberately faulty version of the same change. The slider starts at the first primary signal difference between change and fault. Select Secondary for an additional observation. Overlaid lines can agree exactly. Numeric values at the cursor disambiguate them. Change the seed to challenge the explanation. The summary always refers to the entire sweep. The three headline values for each trial summarize complete runs.

For example, choose Discovery with seed 5 and then seed 43. The same seated approach misses the deadline under the first wall height and clears it narrowly under the second. Both are correct results of the fixture. A check that always demanded a visible landmark would reject useful evidence. The deliberate fault pretends a standing eye is still available. Confirm the bearing with visitors before moving a real landmark.

## What each comparison can tell you

| Experiment | Variable and protected control | Deliberate error | Next observation |
|---|---|---|---|
| Lake | Vary optical angle over a shoal with identical vertical draft | Use optical distance for grounding | Check boat contact separately from reflected and transmitted light |
| Shoreline | Seal the inlet while the channel still rises and falls | Flood disconnected cells by height | Compare a culvert and a closed basin before adding flow |
| Forest | End traffic at day 120 with six sites still unsuitable | Substitute calendar age for growing time | Inspect earliest maturity and an untouched patch |
| Wildlife | Add a dependency with an unrelated neighbour at fixed pace | Wait for the closest animal | Exchange IDs, interrupt sight and inspect safe reunion |
| Human activity | Leave and return after the buyer receives the same parcel | Recommit the handoff after re-entry | Interrupt before release and check motion beside the ordered log |
| Material aging | Replace one dry board after a flood and keep its neighbour | Copy the old stain to the replacement | Inspect repair seams in moving light and at low detail |
| Discovery | Lower the eye on departure as a tall bearing remains available | Reuse the standing view | Compare the first useful sightline with the last legal turn |
| Streaming | Revisit under a new revision before an old job finishes | Publish a result the cache refused | Measure cold bytes and tail frame times in a real build |

[Models](../scripts/orsa/models.mjs) use a fixed 360 steps. An outer scheduling sweep groups 90 steps per second at 30, 60 and 120 presentation Hz. A forest step represents an illustrative day. The scheduling clock has no biological meaning. The eight seeds vary draft, inlet height, establishment delays, pace, transfer time, board height, wall height or completion lag. These parameters are deliberately chosen to expose decisions. They are unsuitable as universal thresholds.

The [runner](../scripts/orsa/run.mjs) reuses [Simulation Lab](../scripts/simulation-lab.mjs) and the production toolkit’s [cache policy](../scripts/budgets.mjs). Eight trials × eight seeds × three variants × three groupings yield 576 runs, 384 comparisons against each condition’s first cadence and 192 fault challenges. [Outcome checks](../scripts/orsa/checks.mjs) use a separate physical or behavioural condition for each intervention. A perfectly repeatable mistake must still be rejected. Exit is nonzero on disagreement, an inert intervention, a rejected healthy control or a missed fault. No new report is written on failure. Use fresh paths for each run.

## Transfer to a real project

Keep the baseline under a separate prefix and use `node scripts/compare.mjs /tmp/orsa.json /tmp/next.json` with the same conditions to locate the first changed checkpoint. The JSON preserves all schedules, snapshots as digests every ten ticks, named metrics and both plotted signals on every tick. Plot precision is limited to five decimals. The local CPU batch times include instrumentation and are excluded from identity. A first unequal checkpoint bounds the interval. Replay with interval one to locate the exact step.

Replace only the model under test with a fresh host adapter. Feed the same seed, initial state, clock and ordered inputs. Include hidden timers, reservations, pending jobs and active revision IDs when projecting a host. Keep the same meaningful fault and an unaffected witness. A renderer should consume the event without deciding it. If an intentional rule changes, compare only through the common prefix and evaluate the alternative consequences separately.

The fixtures cover sampled signals and selected histories. They omit full fluid transport, calibrated species dynamics, actual light transport, collisions along real routes, GPU time, network and device performance. Record those with the relevant build and measurement tools. Keep independent observer evidence separate for visual quality, comprehension and comfort.
