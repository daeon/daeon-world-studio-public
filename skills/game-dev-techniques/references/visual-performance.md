# Visual Quality and Performance

Preserve the game's intended visual information and responsiveness within measured constraints. Load only the sections relevant to the problem; do not make every effect run through a full audit.

## Contents

- [Define the outcome](#define-the-outcome)
- [Measure the limiting resource](#measure-the-limiting-resource)
- [Write an approximation contract](#write-an-approximation-contract)
- [Validate temporal reuse](#validate-temporal-reuse)
- [Compose hybrid techniques](#compose-hybrid-techniques)
- [Falsify the diagnosis](#falsify-the-diagnosis)
- [Design quality tiers](#design-quality-tiers)
- [Compare and decide](#compare-and-decide)
- [Analyze captured frame times](#analyze-captured-frame-times)
- [Adapt to the actual renderer](#adapt-to-the-actual-renderer)
- [Deliver the decision](#deliver-the-decision)
- [Sources and evidence boundaries](#sources-and-evidence-boundaries)

## Define the outcome

1. Inspect the actual project, engine/version, renderer, camera, export targets and baseline. Preserve the chosen style. Do not equate quality with realism, ray tracing, detail count or additional effects.
2. State what players must perceive: a buildable terrain edge, an enemy wind-up, a readable card, material identity, spatial depth or another concrete outcome. Identify what must survive the lowest quality setting.
3. Record relevant constraints: hardware, output/internal resolutions, frame-rate target, input responsiveness, memory, sustained mobile/XR behavior, production time and maintenance burden. Label inferred constraints as assumptions.
4. Select a representative scene and the most likely failure case. Compare a few credible approaches, including the existing or simplest adequate baseline. Rank expected benefit qualitatively until measurements exist.
5. Separate **documented capability**, **measured result**, **visual observation**, **inference** and **proposal**. Attach device/build/workload context to measurements. Never convert a screenshot, another game's estimate or a subjective confidence percentage into benchmark evidence.

Consider projected size, contrast, duration, motion and relevance to interaction when deciding where accuracy matters. Small text or a tiny threat can be more important than a large decorative surface. Check the player's camera rather than an artist's inspection close-up.

For text, board or audio-first games, scope this workflow to relevant presentation such as glyph sharpness, compositing, response time or optional illustration. Do not add a 3D pipeline to make the workflow applicable.

## Measure the limiting resource

Calculate `frame_interval_ms = 1000 / target_fps`: 30 FPS gives about 33.33 ms; 60 gives 16.67 ms; 120 gives 8.33 ms. This is an interval target, not an independent allowance for each subsystem or a promise about input latency.

Capture CPU simulation/submission, GPU execution, synchronization/waits, memory/residency, loading and presentation as available. CPU and GPU work can overlap; GPU passes can overlap too. Do not sum these timers, add their percentiles, or subtract a GPU pass from an interval and call the remainder a CPU budget. Use a timeline to identify dependencies and the limiting path [V1]. Avoid fixed budget percentages without project evidence.

Record timer definitions. A main-loop delta, GPU duration, submission duration and displayed-frame interval are different measurements. Unaligned CPU/GPU rows do not establish a per-frame critical path. Higher throughput does not prove lower input-to-display latency.

Match device, power state, build, engine version, scene/seed, camera route, workload, resolution, settings, duration, frame cap, VSync and capture overhead before comparing. Measure first-use hitches separately from warmed steady state, retaining both when they affect play. Change frame caps only for a diagnostic experiment; restore production pacing for acceptance.

Report median, relevant high percentiles, worst frames and over-budget runs alongside mean frame time. Keep a trace for spike diagnosis; percentiles discard event order. No universal sample count establishes representative coverage or statistical significance. Use matched repeat runs when normal variation could reverse the decision.

Track the resource a change could actually save. Scaling internal width and height by `s` scales pixel count by `s*s`; frame time does not generally follow that factor. Geometry, scripting, submission, reconstruction and fixed costs may remain. Include history/render-target memory and bandwidth as well as obvious shader work.

## Write an approximation contract

For a consequential approximation, record: **intended contribution; work/data omitted; validity conditions; visible failure; invalidation or transition; fallback; acceptance evidence**. A short table row is sufficient. Define rejection conditions before tuning.

| Approximation | Work avoided | Assumption to challenge | Failure probe |
|---|---|---|---|
| Bake or precompute | Repeated runtime work | Geometry, light or content stays compatible with the bake | Change an assumed-static contributor; inspect stale shadows, light or layout |
| Spatial simplification | Fine geometry, shading, samples or resolution | Lost detail is not essential at the actual view | Inspect silhouettes, text, thin edges and threshold transitions in motion |
| Temporal reuse | Recomputing stable information | History still describes the current surface and signal | Reveal hidden surfaces, change light, cut the camera or animate transparency |
| Less frequent updates | Work every frame | Allowed staleness exceeds the delay | Trigger an important sudden change; measure recovery and backlog |
| Visibility-based omission | Work for irrelevant regions | Omitted data has no remaining dependency | Check reflections, shadows, interaction and offscreen authoritative state |
| Alternate representation | Expensive simulation or geometry | The substitute preserves required cues | Inspect parallax/contact, rotate through the valid range and test interactions |

Prefer removing redundant work or fixing incoherent material/color/camera inputs before increasing fidelity. Account for authoring, baking, invalidation, extra buffers and transition code; approximations are not free.

Keep cosmetic approximation separate from authoritative state. Hiding a unit must not stop required game logic; visual terrain LOD must not change build placement or collision. Read the simulation reference when simulation fidelity is actually in scope.

## Validate temporal reuse

Treat temporal rendering as a cache with correspondence and validity rules. Prefer the engine's supported implementation before custom history buffers.

1. Identify the reused signal and relevant dependencies: previous camera/projection, jitter, depth, motion, exposure, object/material changes, resolution and buffer lifetime.
2. Verify the integration's motion-vector and depth conventions; do not transplant another upscaler's settings. Include animated/deformed objects and camera motion where required.
3. Distinguish newly revealed surfaces from valid history; reject or reduce stale contributions. Balance stability against responsiveness.
4. Handle transparent, emissive and animated content through documented mechanisms. AMD FSR2 provides reactive/composition masks; this does not imply that every engine exposes them [V2].
5. Define lifecycle handling for camera cuts, teleports, scene changes and buffer recreation. Use the algorithm's reset/resize protocol; resetting every frame destroys useful accumulation.
6. Inspect relevant slow/rapid pans, thin moving detail, revealed backgrounds, changing exposure, particles and abrupt cuts. Examine recovery frames as well as the settled image.
7. Compare with temporal reuse disabled or a suitable spatial baseline. Preserve intentional pixel-art sampling and readable UI. Reject nominal speed or still-image gains if motion errors violate the visual contract.

Apply the same validity logic to cached UI layers, thumbnails or infrequently updated probes using appropriate invalidation, without unnecessary motion-vector machinery.

## Compose hybrid techniques

Combine methods only for a demonstrated coverage or cost problem. Additional methods create seams, memory use, update paths and debugging work.

Record each relevant stage's inputs, output, coordinate/color space, update frequency, owner and fallback. Draw a dependency graph when ordering/shared data is the risk. Do not impose a universal pass order.

Define which result owns each region or signal, how validity is determined, and how fallback/blending works. Check duplicate light/occlusion contributions, exposure mismatch, incompatible normals and abrupt transitions. Reuse the engine's established composition where available.

For reflections, screen-space data cannot supply an unseen surface. A probe or another supported method may fill the gap with its own parallax/update limits. Test a reflected object moving offscreen, a camera crossing a coverage boundary, rough/smooth materials and a dynamic scene change. Combining methods does not automatically hide errors.

For 2D, a cached background plus live sprites requires compatible transforms, scale, ordering and invalidation. Test animated objects entering/leaving cached regions and changes to background content.

## Falsify the diagnosis

Treat symptoms as clues with competing explanations. An artifact seldom proves which algorithm a proprietary engine uses.

| Observation | Controlled probe | Interpretation to verify |
|---|---|---|
| Cost seems sensitive to screen size | Reduce internal pixels with the same scene; account for caps and GPU clocks | A large gain supports pixel-dependent cost; inspect shaders, transparency, post-processing and bandwidth [V3] |
| Lower resolution barely helps | Compare timelines; selectively reduce submission or simulation | Suspect a non-pixel or capped bottleneck; do not conclude all GPU work is cheap |
| Effect bursts hitch | Separate compilation/loading, spawn work and transparent coverage | Fix the demonstrated cause; particle count alone is insufficient |
| Temporal smears appear | Compare a non-temporal path; inspect correspondence and invalidation | Distinguish bad history from animation, motion blur or capture compression |
| Light/reflections leak or pop | Change one bake, visibility or fallback assumption at a time | Locate coverage/depth/transition errors before adding samples |
| Scene looks flat or washed out | Inspect neutral materials, exposure, color interpretation and light direction without grading | Test input coherence before adding GI, bloom or geometry |
| Low settings hide a needed cue | Perform the same task with optional effects disabled | Restore a stable semantic cue before accepting the tier |

Change one causal variable at a time during diagnosis. If several changes require joint integration, document the dependency and avoid attributing the combined result to one component.

## Design quality tiers

Specify a minimum viable visual identity and supported capability baseline. Distinguish support from affordability: exposing a feature does not mean a device runs it well.

Choose degradation by the measured bottleneck and importance of information. Candidates include cosmetic coverage, shadow distance/resolution, lighting update frequency, reflection detail, distant geometry and internal resolution. Avoid a universal order; lower pixel count may not help CPU submission.

Preserve navigation, terrain affordances, threat/selection cues, semantic colors and readable text. Check those cues with optional effects disabled; provide reduced-motion/effects alternatives where relevant.

For justified adaptive quality, use bounded changes, hysteresis/cooldown and explicit recovery. Inspect oscillation, resolution pumping, LOD popping and changes during interaction. Use static tiers when adequate.

Test the weakest supported target early, including sustained play and lifecycle events where relevant. A desktop screenshot does not establish a mobile/web fallback. Include renderer-switching regressions in the cost.

## Compare and decide

Run the smallest representative experiment that could reject the preferred approach. Include the baseline and failure cases connected to this change, not an exhaustive generic checklist.

Use matched stills for composition/materials and moving footage for temporal quality. Include ordinary play and relevant stress density. Check the lowest tier, unsupported enhancement path or transitions when affected.

Answer three separate questions:

- **Experience:** Does the intended cue, style or interaction improve at gameplay scale?
- **Resources:** Does the measured limiting cost improve, or is added cost acceptable? Check relevant pacing, memory and response limits.
- **Robustness:** Do the chosen failure probes and fallback pass?

State acceptance thresholds as requirements or provisional assumptions. A p99 target is not a hard worst-frame guarantee. Keep, revise or reject using all three questions; stop when the goal and required checks pass.

If hardware/build access is absent, deliver the implementation/design and capture procedure that are possible. Mark target performance and visual acceptance unverified. Never manufacture before/after results or expand a polish task into a renderer rewrite.

## Analyze captured frame times

Use `scripts/frame_times.py` with Python 3.9+ to summarize an existing CSV without third-party dependencies. It does not capture frames, infer bottlenecks or certify optimization. If execution is unavailable, inspect available trace data and explain the limits.

```bash
python3 <skill-root>/scripts/frame_times.py capture.csv --target-fps 60
python3 <skill-root>/scripts/frame_times.py capture.csv --target-fps 60 --columns frame_ms,cpu_ms,gpu_ms --skip-first 120 --json
```

Provide ordered consecutive observations and a header. Use `frame_ms` for the chosen whole-frame interval, preserving its measurement definition alongside the capture. Selected columns must contain finite milliseconds; `frame_ms` must be positive, while other durations can be zero. Only `frame_ms` is selected by default; select CPU/GPU/custom columns explicitly. Extra columns may contain labels or other data.

Each selected series receives its own mean, median, nearest-rank p95/p99 and maximum. For `frame_ms`, the helper also reports interval-derived throughput (`1000 / mean_ms`), over-budget count/percentage and longest consecutive over-budget run. These are not mean instantaneous FPS, input latency, missed-refresh count or a significance test.

Use `--skip-first` only for declared warm-up analysis; preserve cold results when relevant. Do not silently discard inconvenient frames. Invalid selected values or malformed rows are errors. A small-sample warning does not establish that larger samples are representative.

## Adapt to the actual renderer

Verify support against the pinned engine version and export targets. Use current primary documentation for unresolved APIs; a broad feature name does not prove a specific implementation. Resolve conflicting documentation with version-specific source or maintainer guidance, and label unresolved support instead of guessing.

For Godot, inspect `project.godot`, the runtime version, renderer and export presets. The stable matrix checked on 2026-11-28 lists SSR, volumetric fog, VoxelGI and SDFGI under Forward+; ordinary fog, reflection probes and baked LightmapGI rendering have broader support. Baking and rendering requirements differ. Recheck the actual version [V4].

| Context | Candidates to evaluate | Critical constraint |
|---|---|---|
| Stylized terrain/strategy | Cohesive materials, clear terrain silhouette, water/selection cues, projected-size LOD and measured instancing | Build placement/collision remain authoritative; zoom transitions stay understandable |
| Pixel art/2D | Logical resolution, sampling, layer order, cached backgrounds and bounded effects | Stable pixels, crisp labels and readable foreground/background separation |
| Realistic dynamic 3D | Correct material/color inputs, compatible lighting, then justified GI/reflection/temporal enhancements | Renderer support, motion stability, dynamic coverage, memory and pacing |
| Browser/mobile | Supported baseline, measured draw/coverage costs and optional enhancements | Device variation, sustained performance, loading and lifecycle recovery |

These are experiments, not preset stacks or rankings. Apply equivalent checks in other engines without requiring a particular editor, MCP integration or proprietary tool.

## Deliver the decision

Return a record proportional to the change:

| Field | Content |
|---|---|
| Goal and constraints | Player-visible result, style, device/build/resolution and budget |
| Evidence | Baseline observations, sourced capabilities and unknowns |
| Alternatives | Baseline plus credible candidates; why the choice fits |
| Approximation contract | Lost information, validity, failure, transition/invalidation and fallback |
| Change | Actual implementation/configuration or labeled proposal |
| Validation | Comparable performance and visual/interaction evidence; relevant failure probes |
| Decision | Keep/revise/reject, reason and remaining unverified target |

Show a useful comparison table, capture or timing plot. Label synthetic examples and subjective judgments. Keep units/evidence visible. Never assign fabricated beauty scores or claim a game was profiled because the CSV helper ran.

## Sources and evidence boundaries

This workflow is independently authored engineering guidance. Match primary documentation to the project when used.

- **[V1] Khronos, Vulkan Guide: Profiling:** https://docs.vulkan.org/guide/latest/profiling.html — asynchronous execution, synchronization and timing context. Vulkan APIs are optional implementation details.
- **[V2] AMD GPUOpen, FidelityFX Super Resolution 2 manual:** https://gpuopen.com/manuals/fidelityfx_sdk/techniques/super-resolution-temporal/ — a concrete temporal integration, including motion/depth, reactive masks, disocclusion and camera-cut handling. Do not transfer FSR2 settings into unrelated algorithms.
- **[V3] Godot, GPU optimization:** https://docs.godotengine.org/en/stable/tutorials/performance/gpu_optimization.html — resource-specific diagnosis, pixel-cost experiments, batching/culling tradeoffs and transparency.
- **[V4] Godot, Overview of renderers:** https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html — renderer/target feature availability. The stable URL can change; match the engine version.
- **Motivating article:** Ben Houston, https://ben3d.ca/blog/gta-6-graphics-rendering-what-we-know-so-far — a source of questions about architecture. Proprietary pass orders, timing estimates and implementation hypotheses are not verified defaults. The original page could not be retrieved during this update; the workflow requires no Rockstar-specific claim.

Primary implementation documentation checked on 2026-11-28. Verify individual terms before copying source code/assets. Keep established mechanisms separate from implementation guesses and observations from other devices.
