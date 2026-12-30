# Validation and release

Validate what could make the game fail for players or production. Scale the effort to the change; do not build a testing framework for a reversible cosmetic adjustment. Use existing project gates and preserve observed evidence separately from estimates.

## Contents

- [Choose the proof](#choose-the-proof)
- [Performance and scale](#performance-and-scale)
- [Behavior and content](#behavior-and-content)
- [Build and platform verification](#build-and-platform-verification)
- [Operations and release](#operations-and-release)
- [Production sequencing](#production-sequencing)
- [Sources](#sources)

## Choose the proof

| Risk | Small useful proof | Evidence that is insufficient |
|---|---|---|
| Rules are incorrect | Exercise invariants and representative legal/illegal transitions | Screenshot of a game board |
| Controls feel unreliable | Capture input and response in a repeatable task, then play it | Code compiles |
| Content can softlock | Traverse required paths under actual prerequisites and movement rules | Rooms are visually connected |
| Performance exceeds budget | Profile the relevant workload on target-class hardware/build | Editor FPS in an empty scene |
| Save can lose progress | Restore and migrate real fixtures; interrupt relevant writes | Serialize and immediately parse one object |
| Multiplayer can diverge | Simulate relevant delay/loss/reordering/reconnect conditions | Two clients on one fast local machine |
| Asset import is broken | Clean import plus target export and in-game inspection | Source DCC file looks correct |
| Accessibility path fails | Complete a meaningful journey with the supported input/assistive path | Presence of settings controls |
| Game is confusing or dull | Observe players doing the intended task; identify confusion or absent decisions | Automated bots complete the level |

## Performance and scale

Measure the bottleneck before changing architecture. Separate CPU simulation, rendering submission, GPU work, memory, I/O, audio, network and service latency. These costs can overlap; do not simply add unrelated timings or mistake waiting for productive computation.

Derive the total frame budget from the target refresh rate: `frame_ms = 1000 / target_fps`. Treat this as the whole-frame interval, not a budget granted independently to every subsystem. Assign headroom based on actual hardware and workload. For turn-based or text games, command response, load time and battery use may matter more than continuous high frame rate.

Report distributions and spikes for representative runs, not only average FPS. Record build mode, resolution, quality settings, hardware, workload, duration and profiler overhead. Compare equivalent runs; keep seeds and inputs fixed where reproducibility is possible.

For ordered CSV timing captures, use `scripts/frame_times.py` as described in [Visual quality and performance](visual-performance.md#analyze-captured-frame-times). It reports timing distributions and consecutive budget overruns without adding CPU/GPU measurements. Keep capture semantics and cold/warm phases explicit; the helper does not measure a game or establish causation.

| Technique | Use | Avoid or limit | Check |
|---|---|---|---|
| Profile-driven optimization | Locate dominant cost before redesign | Changing several subsystems at once obscures the cause | Before/after trace under same workload |
| Spatial partitioning | Restrict nearby queries and broad-phase interactions | Wrong cell sizes or stale membership erase gains | Density and motion stress tests with boundary cases |
| Work budgeting | Spread deferrable jobs over frames or turns | Deferring critical authoritative decisions changes rules | Worst-case backlog and latency stay acceptable |
| Simulation LOD | Reduce fidelity/update rate outside relevant regions | Degrading actors changes required outcomes or exploits | Compare important outcomes near transitions |
| Batching and instancing | Reduce repeated submission for compatible content | Large batches can hurt culling or materials can split them | Measure draw submission, visibility and GPU time |
| Pooling | Reuse measured high-churn allocations | Stale state, excess retained memory or premature complexity | Reset every field and compare allocation/lifetime traces |
| Data-oriented storage | Improve measured iteration and memory access | Whole-project ECS rewrites without demonstrated need | Same gameplay, measured relevant scale |
| Async loading and streaming | Reduce main-thread stalls and load only needed content | Race conditions, unbounded queues or missing collision | Traverse boundaries and cancel pending loads |
| Quality tiers | Adapt expensive presentation work to hardware | Low settings remove essential gameplay information | Lowest tier remains readable and functionally correct |
| Shader and asset preparation | Move compilation/import work outside critical play | Cache assumptions differ in a fresh exported build | Cold-start and first-use captures |

Investigate algorithmic growth. An all-pairs interaction may dominate after a population increase even when each operation is cheap. Track workload counts alongside milliseconds. Use representative worst cases, not the theoretical maximum if the game cannot reach it.

For mobile or headsets, repeat enough real play to expose thermal throttling and battery-related behavior when those risks matter. For browsers, inspect long tasks, suspended tabs, asset delivery and graphics-context loss. For servers, include tick overruns, memory growth, connection churn and operating cost at the stated concurrency.

Do not claim performance improvements from changing measurement resolution, disabling work required by the experience, or comparing an optimized build against a debug baseline without saying so.

## Behavior and content

Prefer tests that challenge invariants and boundaries:

- Rules: legal transitions, conservation constraints, order of effects, win/loss/tie conditions and simultaneous actions.
- Progression: prerequisite reachability, reward duplication, resource sinks, runaway strategies and reset behavior.
- Narrative: stable facts, reachable branches, missing text/audio, cancellation and save/load around choices.
- Generation: deterministic replay within the declared environment, playable connectivity, bounded generation time and fallback behavior.
- Physics: fast motion, spawn overlap, moving platforms, scaling and pause/resume according to the implementation.
- Networking: unauthorized commands, duplicate messages, stale state, secret information, reconnection and final result consistency.
- Persistence: old schema versions, missing content, partial writes, cloud conflicts and migration failure recovery.
- Presentation: real camera distances, target resolutions, animation interruptions, effect overlap and audio voice limits.

Use property-based or fuzz testing where input/state combinations are too numerous to enumerate and invariants are meaningful. Use simulation sweeps to find suspicious balance cases; bots are imperfect models of humans. Keep reproducible failing seeds, inputs or state snapshots.

Use screenshot/audio comparisons only for changes where they capture the defect. Tolerate expected nondeterminism rather than approving arbitrary broad differences. Record visual inspection and human playtesting as such.

## Build and platform verification

Inspect the actual export path early. A feature that works in the editor may rely on unavailable resources, unsupported APIs, case-insensitive paths or editor-only code. Include clean checkout/import/build when a change affects the pipeline.

Validate the relevant platform events: suspend/resume, resize/orientation, controller disconnect, lost focus, lost network, storage failure and service outage. Confirm startup is understandable and cancelable when necessary. Check the oldest supported device/browser/driver assumptions against the project's support policy.

Keep secrets and administrative capabilities out of distributed clients. Treat downloaded mods, saves, replay files and player-created content as untrusted inputs; use bounded parsing, validation and appropriate isolation. Avoid collecting personal information unrelated to a concrete operational need.

When packaging or distribution is in scope, verify required content, license notices, save paths, settings defaults and release configuration. Read current official store/SDK requirements; do not infer console certification or permission from a successful desktop build.

## Operations and release

Use these techniques only for games that need them:

| Technique | Purpose | Failure to probe |
|---|---|---|
| Reproducible build pipeline | Produce known artifacts from identified sources and dependencies | Unpinned tools or missing assets change output unexpectedly |
| Feature flags and staged rollout | Limit exposure while measuring a consequential live change | Flag combinations produce untested state or old clients cannot recover |
| Schema and protocol compatibility | Handle existing saves, clients and servers across a release | Rollback requires a database or save state no longer representable |
| Telemetry with a purpose | Observe crashes, progression failures or performance hypotheses | Events leak data, lack context, or optimize a misleading proxy |
| Transaction reconciliation | Repair interrupted purchases/rewards without duplication | Retried external callbacks apply the same effect twice |
| Service degradation | Preserve a useful experience during dependency outage | A cosmetic or generative service blocks core play indefinitely |
| Moderation and abuse controls | Support social/UGC interaction with reporting, rate limits and review paths | User content escapes trust boundaries or reporting cannot reach action |

For a live release, prepare rollback or forward-recovery based on actual compatibility. Backups without demonstrated restoration are incomplete evidence. Do not automatically publish, spend money or change live infrastructure without the task's authorization.

Balance metrics with player intent. Completion, retention, revenue or average session length are proxies, not proof that a game is satisfying. Evaluate meaningful choices, frustration, comprehension and accessibility alongside quantitative evidence. Use fair, clearly communicated purchase/reward systems when monetization is part of the project.

## Production sequencing

Prove the hardest coupled risk with a vertical slice: representative controls/rules, one content path, feedback, target build and required persistence/networking. Use placeholders where fidelity does not affect the uncertainty. Test content production time as well as runtime performance.

Expand only after the loop and pipeline work. A handcrafted level can validate a generator's design targets. A small authored encounter can establish animation and AI requirements. A single end-to-end transaction can expose backend ownership errors.

Keep a short list of accepted limitations and scope cuts. Revisit decisions when evidence or constraints change, not merely when a new technique becomes fashionable. Stop optional test expansion when the identified risk and required gates are resolved.

## Sources

- [Godot: The Profiler](https://docs.godotengine.org/en/stable/tutorials/scripting/debug/the_profiler.html): profiler interpretation, scope and timing concepts; use documentation matching the project version.
- [Godot: CPU optimization](https://docs.godotengine.org/en/stable/tutorials/performance/cpu_optimization.html): bottleneck-led investigation and measurement.
- [MDN: WebGL best practices](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices): graphics resource management, compatibility and context-loss concerns.
- [Microsoft: Xbox Accessibility Guidelines](https://learn.microsoft.com/en-us/gaming/accessibility/guidelines): scoped player-experience checks; not a universal compliance certification.

These workflow recipes are original engineering guidance. Sources checked 2026-11-27; verify current platform-specific requirements when used.
