---
name: replay-verification-director
description: "Replay & Verification Director. Use for repeatable gameplay tests, recorded input, takeover, checkpoints, regression comparisons and misleading demo outcomes. Separate a simulation replay from proof of rendering, usability or deployment."
---

# Replay & Verification Director

Choose the question first. A camera path proves a framing comparison. A sequence of normalized controls tests simulation. Physical touch, pointer capture, layout and latency still need an input test. A recorded world snapshot can reproduce an image while hiding the very bug under investigation.

## What would a perfect finish hide?

Count automatic rescues and late input separately from completed runs. Force one wedge, then replay with rescue disabled in isolation. If both reports look clean, repair the observation before trusting the sweep.

## Recover a playable baseline

Use World Architect’s production guide for `scripts/playtest.py` with a local driver. Project probes may require the authoring repository. Pick a metric and protected checks before testing, assign a fresh run ID to each scenario, and bind comparisons to visited branches or matched prefixes. When the route diverges, isolate the first reason. For a deliberate rule change, retain the common prefix and compare later decisions as different scenarios. Independently recheck a restored build before recommending release.

## Verify the information that arrived

Record the host event, first available cue per channel, last useful action, committed input and result on one clock. Compare an unchanged input replay with one channel removed, then ask a person to predict the next event before it occurs. An identical outcome proves a narrower claim than a successful prediction. Keep device, human and scripted evidence distinct.

## Can a different world masquerade as better play?

Record the starting field, reset policy and simulation clock alongside input. Compare first and late passes at several presentation schedules. Inspect the earliest divergent state and a near-threshold outcome. Matching final positions alone can conceal a different collision.

## Replay the arrival order separately

Run identical fixed inputs twice with different visual job delays. Compare first contact, effort, position and recovery tick. If physics agrees but the warning arrived late, record a presentation failure separately. For live data preserve the resolved snapshot and age. A seed alone cannot reproduce a changed service response.

Study · [Ikar source archive](https://ikar.xtrslab.com/ikar-izvorna-koda.zip) · src/live.js · 6 and daily.js · 15. This is a design exercise derived from the code.

## Establish the control

Record the smallest trace that crosses the disputed interaction and a familiar route expected to stay unchanged. Use a known start with build, schema, ruleset, content, collision backend, tick convention, relevant options, seed or independent random streams, and input units. Capture edge and held actions in consumption order, missing inputs, pauses and any authoritative external decisions. Never include unrelated device input or account data. A seed alone cannot recover a different event order.

Run the baseline twice. Compare state after the same ticks, independent of display rate. Include transient counters, ordered event identities, timers, queued actions and random positions if they affect future play. Keep cosmetic state separate. Decide tolerances by consequence before observing the result. Exact comparisons suit IDs and discrete actions. Use justified physical tolerances for continuous motion, plus exact boundary events. A tiny numerical drift crossing a contact edge matters.

When long traces drift, locate the first differing tick by comparing short intervals around the first unequal checkpoint. Validate a resumed segment against continuous play. A checkpoint is trustworthy only if it restores hidden scheduling and random state too. Use [the optional comparator](scripts/compare.py) on paired JSON exports when the stored checkpoints are exact. It checks recorded state, never reconstructs missing ticks.

## Separate regression from experiment

For a purely visual change, vary quality, audio, frame pacing and resize while requiring the same authoritative history. A headless substitute for production geometry is a separate condition. Repeat in the intended host before claiming parity. For a changed rule, identify the first intended difference and the outcomes that must remain invariant. Reusing every later action may no longer represent competent play. Compare controls through that decision and test plausible continuations across held-out conditions. Describe one successful branch as an example.

For interactive takeover, stop consuming the tape on a simulation boundary. Keep current state, clear stale edges, reconcile held inputs and reset presentation history where needed. Keep practice separate from ranked outcomes. Reject incompatible or malformed recordings before changing a live run. Test pause, end-of-tape, restart and an interrupted takeover.

Report the observed build, reproducible input, first divergence or last supported tick, unchanged controls, and missing evidence. Pair trace results with matched frames or real input when those are part of the claim. Record deployed build identity separately.

## Optional local comparison

Run `python3 scripts/compare.py baseline.json candidate.json` with Python 3.9+. Each file contains a nonempty `build` string, `conditions` object with matching experiment metadata, and a nonempty `checkpoints` array of objects with strictly increasing integer `tick` and a nonempty `state` object. Include the same input trace identity in conditions. Put profile or build labels under `build` when they are the variable being tested. The tool reports equality only over supplied checkpoints. Exit 0 means equal, 1 indicates a difference, 2 means invalid or incompatible inputs. For tolerant fields, export agreed integer units and keep threshold events.

## Capture the player's meaningful moment without confusing it with proof

A clip around a near miss or fall captures the perceived cause and offers a useful feedback attachment. For debugging, record only game input at authoritative ticks plus the build, start state, cause and first failure event; keep optional video separate. Replaying the same commands and varying one cause should distinguish an actual collision from a stuck camera. A short clip by itself cannot prove control latency, engine design, physics accuracy or multiplayer behavior.

## Run paired experiments

Use the [simulation lab](references/lab.md) for repeatable Node experiments with production adapters. The comparison is only as complete as the state projected by the adapter.

[Optional cases](references/cases.md) · Can the comparison detect a repeated event with an unchanged final position?

## What if the seam lasts a single frame?

Run the [Cinematic Lab](references/cinematic-lab.md) and compare a direct seek with the forward pass at the same sample. Inspect the interval around each splice as well as the endpoint. An event trace can exonerate the host while leaving an optical leak open.

<!-- generated: capabilities -->
## Focused guides

- [Autonomous Playtesting](../../autonomous-playtesting.md) — Reproduce a reported failure through inputs, observations and adverse controls on the same route.
- [Traversal Validation](../../traversal-validation.md) — A plausible route traps bodies, drops a buffered action or permits an unintended crossing.
- [UX Research Lab](references/ux-research-lab.md) — The team needs a fair test of understanding or preference.
- [Player Analytics Director](references/player-analytics-director.md) — Eligibility, skips or missing outcomes could change the interpretation.
- [Rendering Qualification](../../rendering-qualification.md) — A faster candidate passes one visual reference and fails another.
- [Experiment Selection](../../experiment-selection.md) — A comparison must distinguish competing mechanisms at an appropriate evidence level.
- [Routing Evaluation](../../routing-evaluation.md) — We need to judge whether a different choice of expertise improved the outcome.
<!-- end: capabilities -->

## [Descent comparison](../../../../game-director/references/descent.md)

Break one terrain sample deliberately. A passing parity check after that mutation says little about a clean run.
