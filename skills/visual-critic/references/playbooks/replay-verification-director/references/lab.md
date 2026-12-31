# Simulation lab

For a chain of physical events, changing viewpoints or a warning lost under load, use [Consequence Lab](consequence-lab.md). Run the festival crossing to separate a simulation error from a missed opportunity to turn.

When the next specialist or experiment is unclear, compare the four analysis modes with the [Adaptive Lab](adaptive-lab.md). Check the decision again after one observation changes.

For framing, transfers, optical effects and interrupted beats use the [Cinematic Lab](cinematic-lab.md). Inspect the first deviation before scoring the finish.

Test reversible style, recognition, companion choices and memory with the [return lab](return-lab.md).

For lost detail, unstable lighting, visibility and quality tradeoffs, run the [rendering comparisons](render-lab.md).

Compare terrain, visibility, flight and performance in the [descent experiments](descent-lab.md).

For assistance, replay, layout, language, access and visit outcomes run the [Player Experience experiments](player-lab.md).

For composition, touch, progression, movement, teaching and sustained frame pacing use the [SUNDOWN experiments](sundown-lab.md).

Use Node 22 or later. In a writable directory run the packaged scripts/example.mjs with Node. It emits example.json and a filterable example.html. Of 1,200 schedules, all 400 non-reference schedules for the deliberately faulty presentation writer must differ. A green negative control means the experiment cannot see the defect.

## Adapt a real system

Copy simulation-lab.mjs and compare.mjs beside a new adapter. Follow example.mjs for signatures. Import the production update loop. Construct fresh RNG, contact history, timers and pending events per case. Precondition the field with a documented run for return cases. Key input by tick. Include order-dependent collections in snapshot, project engine objects into plain arrays and return named finite numerical outcomes from measure. Include an event trace when two runs might finish in the same place by different routes. A hash cannot restore state. Save the starting snapshot or a deterministic recipe separately.

Pass cases and {tickHz, ticks, interval} to sweep. Supply integer outer rates as the fourth argument. These change presentation grouping. Test a variable step solver separately with actual dt and matched simulated duration. Narrow interval to one near the first mismatched window. Run node compare.mjs prior.json next.json to compare versions. Exit 0 means matched host checkpoints and metrics, 1 means a change, and 2 means invalid or incompatible exports. Schema 2 stores the host digest separately from measured outcomes. A metric change alone leaves `firstMismatch` null and lists the changed metric names in `metricChanges`. Rerun older exports whose final digest mixed both. Give every case a unique nonempty identity, every observation a nonempty host projection and every run at least one finite numeric metric. Keep the baseline until the difference is explained. Record build ID, runtime, hardware, quality, clock and input recipe.

Look at the losing alternative as well as medians. Compare off, fresh, conditioned and recovered states. Distinguish an improved starting surface from improved skill. Batch timing includes instrumentation and excludes rendering. Use device traces for actual frame pacing, memory and startup. Test motivation and comfort with people.

## Compare the same replay in Node and Python

Save the complete JSON array produced by `sweep`. Wrap a single `play` result in an array. The following commands read identical schema 2 exports. The Python reader uses the standard library. The older `compare.py` command remains available for its separate build and checkpoint format.

```sh
node scripts/compare.mjs prior.json next.json
python3 -B scripts/replay_record.py prior.json next.json
```

Each record declares `level` as `fixture`, retains `limits`, and carries a fresh `run_id`. A fixture can establish agreement of supplied traces and outcomes. It cannot certify a physical device, a live deployment or player experience. `input_sha256` covers the case object, presentation rate, tick rate, duration in ticks and checkpoint interval. Both readers reconstruct this digest using sorted object keys and binary64 numbers. Put the seed, ordered inputs or tape identity and reset recipe in the case object.

`adapter_sha256` identifies the adapter function source. `harness_sha256` identifies the bytes of `simulation-lab.mjs`. Pin closed-over values, imports, actual build revisions and external inputs separately. A matching fingerprint cannot authenticate an observation. Keep the adapter fixed across candidate builds. Rerun both builds after a harness or adapter change, or when older records lack provenance.

The readers reject duplicate run IDs within one export, duplicate cases, missing observations, incorrect scope, changed source fingerprints or incomplete traces with exit 2. Matched records exit 0 even when batch timing and fresh run IDs differ. A changed host or metric exits 1. Inspect `firstHostCheckpoint` and the changed metric names separately. Timing and run identity stay outside host comparisons.

## One landing across three clocks

From this playbook run the following commands in Node 22 or later. The optional final path writes an HTML comparison and its JSON traces. Omit it for a read-only run.

```sh
node scripts/field-lab.mjs /tmp/landing
node scripts/check-stack.mjs /path/to/package-lock.json webgl
```

[Field lab](../scripts/field-lab.mjs) challenges each control with a known failure. A stationary shift, disabled emission, airborne motion, overlapping cloud layers, image order and depth, history invalidation, highlight range, listener transforms, admission, expiry, repeat delivery, scene cleanup, invalid poses and time rewind are separate observations. Look for zero divergence among the three healthy 30/60/120 Hz groups and two mismatches in the deliberately broken group. The HTML shows the clock sweep. Standard output lists the individual fault observations.

[Adapters](../scripts/field-adapters.mjs) expose the following choices. Import only the boundary under test.

- Sample a loaded wheel after the Rapier controller runs. Keep the host event ID separate from the slip stream. Build one `trail` per source, provide a frame revision and reset on discontinuous motion. The default excludes mixed support intervals. Supply a measured eligible fraction when known.
- `linkClouds` binds Takram overlay and shadow inputs. `effectPasses` accepts the pmndrs constructor and descriptors with name, effect, and optional input, convolution or uv flags. They describe the dependency, not a complete GPU graph. Keep the resulting passes in the caller’s composer. Check actual internal sorting, depth format and display transform with a moving shot.
- `attachParticles` registers a fresh Quarks emitter in a shared batch. Its cleanup detaches the system. The caller still owns disposal and the particle budget. Distinguish camera and origin continuity from a seek.
- `voices` expects one ordered event stream per playback bus. Supply `howlerPlayback` with a selector returning a loaded, unlocked Howl, sprite, optional relative position and loop flag. An ID is unique within an epoch. Advance once per tick, cancel before suspension, seek on a new epoch and reconcile loops under fresh identities. Admission counts handles, not fading physical nodes. Include road, ambience and synthesizer voices when setting the whole-scene budget.

[Stack check](../scripts/check-stack.mjs) inspects npm lockfiles against the five studies without network calls. Pass `webgl`, `webgpu` or `node-webgl`. A flag asks for an explicit compatibility check. Missing optional packages are fine. For vendored engines identify the actual revision in the shipped bundle.

### Transfer to a production case

Replace the fixture adapter with a factory importing the host step, retaining `sweep`. Construct fresh state for each variant. Override only observation sinks. Include velocity, contacts, event sequence, material memory and scheduler state in the snapshot where relevant. Compare the first divergent tick and check that outcomes survive independently disabling an effect. Keep game-specific traces out of the plugin.

A shader model or stub voice cannot certify depth on a GPU or speech on a phone. Record the exact candidate, physical device, drawable size, warm-up, repeated route, P50/P95/P99 intervals, over-budget count and sustained resource growth separately. Report unavailable measurements explicitly.
## Ridge crossing

The [offline suite](../scripts/crossing-lab.mjs) needs Node 22+. Run from this playbook directory. Each case must pass its control and detect the matching injected failure. A failed assertion exits nonzero. The optional report path must be new.

```sh
node scripts/crossing-lab.mjs
python3 -m http.server 8080 --bind 127.0.0.1 --directory scripts
```

Open [Ridge crossing](http://127.0.0.1:8080/ridge.html) locally. Use Play, the route scrubber, the reverse and elevated views, weather and detail. The [reference page](../scripts/ridge.html) uses [this renderer](../scripts/ridge.mjs). The WebGPU path compiles WGSL, updates weather and geometry buffers and tests depth. The optional Canvas path sorts triangles and approximates shading. Expect occlusion differences. An approximate distant mountain is appropriate for a path and fails for free flight. Wetness integrates incoming rain without runoff in this example.

### Capture an observed route

The [runner](../scripts/observe.mjs) loads Playwright from the calling project. Use an existing installation or install Playwright and its Chromium browser in an isolated test project. Set CHROMIUM to a browser path when needed. DAEON_SOFTWARE=1 requests a software graphics path for the local example. Leave it unset for ordinary hardware runs. The runner serves the four bundled files internally when no URL is supplied.

```sh
node scripts/observe.mjs inspect
node scripts/observe.mjs capture --backend webgpu --out /tmp/ridge-high
node scripts/observe.mjs play --quality low --out /tmp/ridge-low
node scripts/observe.mjs compare /tmp/ridge-high/report.json /tmp/ridge-low/report.json
node scripts/observe.mjs validate /tmp/ridge-low/report.json
node scripts/observe.mjs measure --frames 240 --machine bench-A --out /tmp/ridge-pace
node scripts/observe.mjs capture --backend canvas --out /tmp/ridge-canvas
```

Each output directory must be new. Capture and play use the same scripted steps. Inspect defaults to the initial step. Compare returns nonzero on declared errors or a different recorded host state. Mean and contrast deltas only flag observations to inspect. Read the PNGs before judging a change. The runner samples every sixth pixel in each direction. Thin features can be missed. CPU generation and submit times are separate from GPU execution, which remains unknown without timestamps. Measure uses 15 warm-up frames, resets the host and plays the complete recorded route without screenshots or explicit fences. `--frames` is the minimum sample count. The runner finishes whole cycles and checks each endpoint against the captured host, build, tick, backend and quality. Resets and endpoint checks occur outside sampled intervals.

Use `--against` with a prior report or compare two reports. Supply the same non-identifying `--machine` label on the same test device. Keep hardware and power settings fixed. A missing label or mismatched timing conditions withhold the delta and return status 2 for two timed reports. The comparison checks browser, backend and fallback, software rendering request, viewport, pixel ratio, drawable and capture dimensions, sample count, target cadence, recipe, host history and quality. `--vary-quality` explicitly permits a quality change with all other conditions still matched. A host mismatch returns status 1. Machine labels are operator declarations.

### Adapt a game

Use --url for a trusted isolated build and --recipe for a local JSON file. Supply a stable selector, immutable setup and absolute checkpoint ticks. For example,

```json
{"seed":42,"canvas":"canvas","initial":{"view":"trail"},"steps":[{"tick":0},{"tick":90,"held":["left"]},{"tick":180,"held":[]},{"tick":240,"view":"reverse"}],"hz":60}
```

Expose window.daeonLab only in the test build. Implement reset(options), step(frame, settle) and inspect(). Reset with the requested seed and quality and clear presentation caches. Step must consume the owned input schedule through the requested tick. Settle true means present a capturable image. False means normal timed play. The ridge example applies left and right to each intervening tick through the checkpoint, retains the traveler’s lane at each gate and resets the traveler when time moves backward. Use a fresh reset and replay the same prefix to restore the full history. For an actual input replay exercise the production loop. The runner expands held actions through every intervening tick for both capture and measurement. One-shot actions and view changes occur only at the specified step. A legacy `timingSteps` array is accepted only if it exactly equals that expanded tape. Use a separate recipe to test a different workload.

Return a plain clone with build, backend, quality, tick, host, objects and graph. Include ordered events, contact state and relevant timers in host. Keep ordering stable for exact comparison. Use explicit object IDs, visible for critical cues, and foot, surface and tolerance in metres for supported contacts. Use cameraBlocked for a verified obstruction. Optional weather fields use seconds, metres, m/s and mm/h. The [observations module](../scripts/observations.mjs) lists the checks and pass requirements. A pass needs a unique name. Specify reads, writes, needs, excludes, temporal, compute or singleSample when applicable. Mark the final presentation output. Supply features, samples, history, cut and reset on graph. Log the active variant and fallback reason. Missing optional fields leave those claims untested.

### Use the policies independently

[Budget policies](../scripts/budgets.mjs) expose timings, governor, stream, detail and crowd. See the offline suite for tested calls. Supply bytes, absolute IDs, generations and real upload completions to the cache. The example uses logical slots with immediate completion. The pose scheduler prioritizes critical contacts, tolerates budget overruns for them, and marks GPU eligibility using the supplied byte ceiling. It does no skeletal skinning. Use a fresh scheduler after a seek or a rig change. Keep a cheap pose for an actor awaiting its first sample. The governor requires measured attribution. Its synthetic load is separate from the fixed quality comparisons.

Retain a matching baseline, inspect the failed interval, then repeat under a variant that should leave the decision unchanged. Treat offline controls, captured frames, real device traces and independent human review as separate evidence.

## Passage experiments

Run `node scripts/passage-lab.mjs /tmp/passage` from this playbook. Omit the output prefix for assertions only. Each two-second experiment repeats at 30, 60 and 120 presentation Hz on a 90 Hz simulation. Checkpoints occur every tenth of a second. Filter the report by one trial since the error units differ.

| Trial | Deliberate fault | Measured error | Follow-up on the host |
|---|---|---|---|
| The Flyby | Play at emission | Arrival error in seconds | Record onset with a moving ear and a ridge |
| The Wake | Attach mist to source | Centroid error in metres | Return after expiry and reverse wind |
| Into the Cloud | Skip direct attenuation | Transmission difference | Compare subject and background through the boundary |
| The Observer | Snap roll | Excess angular rate in rad/s | Check portrait framing and control latency |
| The Sand Curtain | Round down age | Height error in metres | Compare particle and analytical coverage at equal fill cost |
| The Time Machine | Accelerate walker with vehicle | Clock drift in seconds | Pause, seek and compare independent actors |

A repeatable faulty run should remain repeatable. The physical comparison must reject it independently of the replay hash. The tolerances detect synthetic faults only. For host work record identical inputs, camera, quality and device, capture entry and recovery, and report GPU time separately when supported.

## Ecology · eight paired probes

Run `node scripts/ecology/run.mjs` from this playbook directory. The fixture includes the Damavand 16.0.0 ecology model and its direct sound path calculation. For a changed game, import its current modules and recheck the adapter. Run the game's separate qa/hunt.mjs for actual terrain and controls.

| Probe | Variable | What would change the decision |
|---|---|---|
| Pursuit | Leave and return before and after refuge expires | Immediate recapture suggests lost state |
| Perception | Add a ridge | A marker through cover implicates visibility |
| Scale | Move the eye from 8 cm to 1.7 m to 60 m | Identical results warrant checking the ray against the crest |
| Collective response | Disconnect a neighbour | An isolated listener fleeing suggests global knowledge |
| Vegetation | Low pass then departure | Residual bend after recovery suggests stale contact |
| Tension | Stay in line or bank out | Identical penalties suggest an unavoidable pass |
| Sound | Mirror the source and add cover | Compare signed pan and attenuation before changing the mix |
| Survival | Storm, fast flight and tour | Challenge time leaking into scenic travel breaks the mode boundary |

Eight seeds compare five presentation groupings per seed. An injected one-unit energy error must be detected for every seed. This measures selected state and event order. Use a separate listener check for localization, a rendered approach for legibility, and device timing for performance.

## Lake Orsa · eight comparisons across a return journey

Use [Lake Orsa](orsa.md) when a convincing final frame could hide an impossible crossing, misplaced growth, lost relationship, duplicated transfer, inherited stain, missed landmark or obsolete upload. From this playbook run `node scripts/orsa/run.mjs` for assertions, or append a writable file prefix for a self-contained explorer and JSON traces. Compare a working intervention with a deliberate fault and check the unaffected witness.
