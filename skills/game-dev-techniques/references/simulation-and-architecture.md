# Simulation and architecture

Choose the smallest architecture that preserves the game's rules under its hardest timing, scale, and content conditions. Treat the probes and thresholds below as project decisions, not universal engine defaults.

## Contents

- [Start with the hardest uncertainty](#start-with-the-hardest-uncertainty)
- [Clocks and the simulation loop](#clocks-and-the-simulation-loop)
- [Collision, movement, and physics](#collision-movement-and-physics)
- [Entity and state architecture](#entity-and-state-architecture)
- [Determinism and reproducibility](#determinism-and-reproducibility)
- [Failure probes and evidence](#failure-probes-and-evidence)
- [Primary sources](#primary-sources)

## Start with the hardest uncertainty

Write the required behavior before choosing an abstraction: player count, moving-body count, world extent, tick budget, input latency, replay needs, and whether exact cross-platform agreement is required.

| Risk | Smallest useful probe | Evidence to retain |
|---|---|---|
| Fast motion crosses thin geometry | Fire the fastest projectile and dash through the thinnest wall at the lowest supported simulation rate | Sweep/contact trace; zero missed required hits |
| A crowded simulation exceeds its tick | Run representative dense contacts, active AI, and spawning together | Tick-time distribution, backlog, allocation count, and overload behavior |
| Replay or rollback cannot reproduce state | Record input, snapshot mid-action, restore, and replay on the intended targets | First divergent tick, canonical state diff, build/configuration identifiers |
| Architecture cannot express content | Build one awkward entity combining movement, inventory, status effects, and destruction | Clear ownership and cancellation; no duplicated authoritative state |
| Huge worlds lose precision | Run the smallest interaction at the farthest intended coordinate | Collision, camera, attachment, and save/load error before and after rebasing |

Do not begin by writing a general engine. Preserve a seam where the demonstrated risk needs substitution: clock, physics adapter, entity storage, or serialization.

## Clocks and the simulation loop

Use named clocks and explicit conversions; a variable called `time` is insufficient once pause, slow motion, network time, and audio coexist.

| Clock / technique | Mechanism and best use | Cost / avoid | Observable proof |
|---|---|---|---|
| Monotonic elapsed clock | Measure durations without calendar corrections; use for frame pacing and timeouts | It need not survive reboot; do not use it as a persistent date | Clock adjustment does not reverse a timeout |
| Integer simulation tick | Advance rules in fixed quanta; derive simulation seconds from tick and step size | Higher rates multiply work; fixed steps alone do not guarantee determinism | Identical command stream yields matching state at each tick |
| Presentation clock | Render between known simulation states; advance cosmetic animation separately | Visual state must not become gameplay truth | Render rate changes leave damage and movement outcomes unchanged |
| Audio/sample clock | Schedule rhythm events against the audio timeline and calibrate input/output latency | Main-thread timers inherit rendering jitter; device changes need recalibration | Measured beat/input offsets remain bounded during frame stalls |
| Wall / service clock | Represent dates and trusted online deadlines; store timezone-independent instants | Local device time is editable; distinguish display time from reward authority | Timezone changes do not grant extra rewards |
| Turn / discrete-event progression | Advance on validated actions or scheduled events; fit board games, tactics, and sparse simulations | Continuous feedback may need a separate presentation loop | Skipping idle time preserves event ordering and game outcome |

For real-time simulation, use a fixed-step accumulator when its stability and replay benefits justify it. Keep catch-up bounded and choose overload behavior explicitly. Fiedler explains the accumulator and runaway catch-up problem [S1].

```text
on_frame(monotonic_now):
    elapsed = bounded_elapsed(monotonic_now - previous_time)
    previous_time = monotonic_now
    enqueue_timestamped_input()            # preserve edge events between ticks
    accumulator += elapsed * simulation_time_scale
    steps = 0
    while accumulator >= fixed_dt and steps < catchup_limit:
        previous_state = current_state
        commands = commands_for_tick(tick) # consume each press/release once
        current_state = simulate(current_state, commands, fixed_dt)
        tick += 1
        accumulator -= fixed_dt
        steps += 1
    handle_overload_if_needed()            # explicit local/server policy
    alpha = clamp(accumulator / fixed_dt, 0, 1)
    present(interpolate(previous_state, current_state, alpha))
```

Treat this as application pseudocode: use an engine's existing fixed update loop rather than nesting a second accumulator inside it.

- Define whether overload means temporary slow motion, reduced optional work, session resynchronization, or a visible failure. Silently dropping authoritative ticks can break lockstep and recorded inputs.
- Reset or bound elapsed time after suspend, debugger pauses, and focus changes according to product behavior; do not simulate hours of physics on resume.
- Interpolation between previous and current states presents approximately one tick behind the latest simulation; account for that in camera and input feel.
- Interpolate orientations with an appropriate rotation interpolation. Reset both visual endpoints on teleports, spawn, snap-to-grid, or origin shifts.
- Timestamp input at acquisition. Decide how multiple button edges within one tick collapse; held state and one-shot events require different handling.
- Keep camera smoothing and cosmetic animation from feeding their interpolated positions back into collision or targeting.
- Budget headroom for the worst required tick. An average tick faster than `fixed_dt` does not prove recovery after bursts.

## Collision, movement, and physics

Select an interaction model per mechanic; an entire game need not share one physical fidelity. Check the chosen solver's version-specific behavior [S2, S3].

| Technique | Mechanism and best use | Cost / avoid | Observable proof |
|---|---|---|---|
| Grid / board occupancy | Resolve moves against cells and explicit rules; fit tactics, puzzles, roguelikes | Continuous rigid bodies add little when adjacency is the real rule | Legal-move oracle agrees across save/replay |
| Kinematic character controller | Sweep an authored shape, resolve penetration, then apply explicit slope/step rules | Moving platforms, corners, one-way surfaces, and stairs need policies | Route test covers ceiling bumps, ledges, slopes, and platform reversal |
| Dynamic rigid bodies | Integrate forces and solve contact/joint constraints; fit emergent pushing and vehicles | Large mass ratios, extreme scales, stacks, and competing transform writers destabilize | Resting stacks settle; energy and penetration stay within game tolerances |
| Semi-implicit Euler | Update velocity before position; useful for simple custom motion at bounded steps | It is not exact or universally stable; stiff systems still need treatment | Known motion and energy drift meet declared tolerances |
| Analytic motion | Evaluate a closed-form trajectory when forces and constraints allow it | Discontinuities and changing collisions need segmented evaluation | Results agree across render rates without accumulated drift |
| Broad phase: grid / spatial hash | Bucket nearby bounds; fit similarly sized objects and local queries | Huge size variation and dense buckets erase gains; track duplicate pairs | Candidate-pair count and bucket occupancy explain observed cost |
| Broad phase: BVH / sweep-and-prune | Prune spatially separated bounds; choose by size distribution and motion coherence | Rebuild/update costs can dominate; do not choose solely from asymptotic labels | Measure update plus query time on actual moving distributions |
| Narrow phase | Use shape-specific overlap/distance/contact tests; prefer simple collision shapes | Visual triangles can be expensive and produce unstable small features | Debug contacts match the intended playable silhouette |
| Sweeps / CCD | Test motion over an interval; fit fast small bodies and thin barriers | Extra work; solver coverage and event timing vary; rotation remains a concern | High-speed corner, glancing-hit, and rotating-body probes pass |
| Substeps / solver iterations | Subdivide integration or repeat constraint solving respectively | These are different controls; both consume CPU and neither fixes every scale error | Tune against a failing joint/stack case, then measure added cost |
| Sensors / queries | Detect overlap or cast without physical response; fit triggers and targeting | Overlap state is not necessarily swept contact; queries can miss fast crossing | Entry/exit and crossing cases fire exactly as designed |
| Physics levels of detail | Sleep, simplify, or replace distant interactions with coarse state | Waking/reentry must conserve gameplay meaning; avoid unfair hidden changes | Transition tests preserve inventory, ownership, and important momentum |

Before increasing solver quality, verify units, collision layers, spawn overlap, scale, timestep, and which system owns transforms.

- Separate hit detection, damage resolution, and visual impact. A contact can persist across multiple ticks; do not apply one-shot damage on every contact callback.
- Decide whether projectiles use hitscan, swept shapes, or simulated bodies from the mechanic's needs; visual bullet speed need not determine hit authority.
- Treat collision callbacks as observations for a controlled phase. Queue structural changes when the engine forbids mutation during a physics step.
- Define contact ordering and damage aggregation when simultaneous hits matter. A callback iteration order should not silently decide a tie.
- Keep gameplay collision simpler than visual geometry when possible; verify the actual collider, not just the rendered mesh.
- For large worlds, choose origin rebasing, regional coordinates, or higher precision from measured interaction errors; update physics, navigation, particles, and serialization coherently.

## Entity and state architecture

Start with clear data ownership and lifecycle rules. Patterns are tools for an observed problem, not a maturity ladder [S4–S7].

| Technique | Mechanism and best use | Cost / avoid | Observable proof |
|---|---|---|---|
| Plain records + functions | Keep authoritative state explicit and transform it through rules; fit small games and deterministic cores | Large unrelated records become coupled; split when access patterns diverge | Rules run headlessly from a compact state fixture |
| Composition / components | Combine capabilities around explicit interfaces; fit entities with varied behavior | Excessive tiny components obscure lifecycle and ownership | Add a new entity variation without subclass explosion |
| Data-driven definitions | Separate immutable authored definitions from per-instance runtime state | Invalid references and unbounded tuning schemas need validation | A content change needs no code edit and reports bad IDs clearly |
| FSM / hierarchical FSM | Encode legal states and transitions; fit actions, rounds, menus, and enemy modes | Flat transition graphs grow rapidly; parallel concerns need separate state axes | Transition trace explains cancellation, death, and simultaneous input |
| Commands | Represent intent as validated data; fit input, AI, undo, replay, and networking | Commands require identity, ordering, and rejection semantics | Replaying the same accepted command log reconstructs state |
| Events / bounded queues | Publish completed facts across phase boundaries; fit sound, UI, achievements | Hidden dependencies, reentrancy, stale handles, and event storms; avoid a global bus by default | Trace producer, tick, consumers, and queue depth for one event |
| ECS / contiguous systems | Iterate matching component sets with explicit read/write dependencies; fit large similar populations | Structural changes, sparse joins, scheduling, and tooling add complexity | Representative workloads improve measured time or simplify required composition |
| Structure-of-arrays | Store fields traversed together contiguously; fit hot numeric loops | Cross-field access and conversions can offset locality gains | Profiler demonstrates useful throughput improvement |
| Object pools | Reuse storage for bursty short-lived objects | Stale state, retained memory, and handle reuse require reset/generation discipline | Reuse stress shows no leaked callbacks or previous-owner data |
| Jobs / task graphs | Parallelize independent work, then commit results at defined boundaries | Synchronization and nondeterministic reductions can cost more than work | Speedup survives small jobs; race and replay probes remain clean |

Keep a stable entity identity separate from memory address, container index, scene path, and render object. Use generation-checked handles for recycled runtime slots and durable IDs for persistence.

Specify phase order explicitly, for example: ingest commands → decide intents → simulate → resolve consequences → apply structural changes → snapshot → publish presentation events.

For each authoritative field, name one writer or a deterministic reduction rule. For each asynchronous task, define cancellation, ownership, and what happens when its target entity disappears.

Keep the simulation able to run without audio, rendering, or live services when replay, servers, batch balancing, or automated checks require it. Do not impose headless purity on a tiny project without those needs.

## Determinism and reproducibility

Distinguish reproducible content, same-binary replay, cross-platform agreement, and rollback restoration. Each is a separate contract [S3, S8].

| Source of divergence | Control | Evidence |
|---|---|---|
| Random consumption changes | Specify PRNG algorithm/state; isolate streams by subsystem or stable entity identity | Cosmetic changes do not alter loot or combat rolls |
| Unstable iteration | Define order for commands, contacts, entity creation, maps, and ties | Shuffled insertion order preserves required outcomes |
| Floating point / compiler | Pin relevant build flags and library behavior; consider fixed point only with proven range/precision | Target-platform replay hashes match; include overflow and rounding tests |
| Thread scheduling | Use deterministic partitions/reductions or ordered commit | Different worker counts reproduce the same authoritative state |
| External time / services | Record responses as inputs or exclude them from the replay core | Recorded sessions replay offline |
| Incomplete restoration | Capture timers, RNG, pending commands, constraints, caches when required, and lifecycle state | Restore at arbitrary ticks, replay, and compare subsequent state |

Hash a canonical serialization of authoritative state; exclude pointers, padding, cosmetic particles, and intentionally variable metadata. On mismatch, report the first field and tick, not only a final checksum.

Do not claim physics determinism from a fixed timestep. Current Box2D documents cross-platform determinism with constraints, but explicitly distinguishes this from application determinism and rollback determinism [S2, S3]. Verify the selected engine/version instead of generalizing that guarantee.

Version recordings with build, rules, content, serialization, PRNG, and platform assumptions. A seed or input log alone cannot preserve behavior across arbitrary updates.

## Failure probes and evidence

| Probe | Failure it exposes | Minimum useful result |
|---|---|---|
| Same input at varied render rates | Frame-dependent movement, duplicated edges, presentation leaking into rules | State agreement at equal simulation ticks |
| Pause, slow motion, resume, focus loss | Mixed clocks, giant catch-up, lost button releases | Declared clock and input behavior for each transition |
| Spawn/despawn during callbacks | Invalid iteration and stale references | Controlled structural phase; no stale target mutation |
| Scene reload / pool reuse | Undetached subscriptions and unreset state | Stable object/event counts after repeated cycles |
| Fast motion + dense contacts | Tunneling and expensive worst cases | Miss rate and tick-cost evidence at intended limits |
| Snapshot/replay through destruction | Missing hidden state and duplicate side effects | State hash agreement; one visible/audible event per accepted occurrence |

Deliver the chosen architecture, rejected alternatives with concrete costs, measured limits, reproducible failing fixtures, and the next unresolved risk. Delegate generic profiling and release gates to the main performance/QA references.

## Primary sources

- **S1 — Fixed stepping and interpolation:** Glenn Fiedler, [Fix Your Timestep!](https://gafferongames.com/post/fix_your_timestep/).
- **S2 — Solver behavior, substeps, queries, and determinism:** [Box2D simulation documentation](https://box2d.org/documentation/md_simulation.html). Check the version in use.
- **S3 — Determinism boundaries:** [Box2D FAQ](https://box2d.org/documentation/md_faq.html).
- **S4 — Composition:** Robert Nystrom, [Component chapter source](https://github.com/munificent/game-programming-patterns/blob/master/book/component.markdown).
- **S5 — State models:** Robert Nystrom, [State chapter source](https://github.com/munificent/game-programming-patterns/blob/master/book/state.markdown).
- **S6 — Event lifetimes:** Robert Nystrom, [Event Queue chapter source](https://github.com/munificent/game-programming-patterns/blob/master/book/event-queue.markdown).
- **S7 — Data layout:** Robert Nystrom, [Data Locality chapter source](https://github.com/munificent/game-programming-patterns/blob/master/book/data-locality.markdown).
- **S8 — Deterministic networking requirements:** Glenn Fiedler, [Deterministic Lockstep](https://gafferongames.com/post/deterministic_lockstep/).
