# AI and procedural generation

Choose algorithms from the required player experience, authoring workflow, and measurable constraints. An intelligent-looking agent needs readable intent; a varied generator needs guaranteed playable structure.

## Contents

- [Probe the hardest claim first](#probe-the-hardest-claim-first)
- [Decision systems](#decision-systems)
- [Perception, navigation, and coordination](#perception-navigation-and-coordination)
- [Generation techniques](#generation-techniques)
- [Space colonization](#space-colonization)
- [Reaction-diffusion](#reaction-diffusion)
- [Build a constrained generation pipeline](#build-a-constrained-generation-pipeline)
- [Seeds, versions, and incremental worlds](#seeds-versions-and-incremental-worlds)
- [Proof and failure diagnosis](#proof-and-failure-diagnosis)
- [Primary sources](#primary-sources)

## Probe the hardest claim first

Record the number of simultaneously active agents, decision latency, world mutability, generated content size, and whether generation is offline, at load, streamed, or per frame.

| Risk | Early probe | Observable result |
|---|---|---|
| AI seems clever only in the showcase room | Place it in an unseen layout with a blocked goal and interrupted action | Trace shows recovery and a readable reason for the next action |
| Navigation fails under crowding | Send the expected crowd through the narrowest required passage in both directions | Completion, waiting time, deadlock frequency, and CPU cost |
| Procedural output is attractive but unplayable | Generate a seed corpus and run traversal/progression validators | Invalid-seed rate, repair rate, and a retained failing seed |
| Endless world depends on visit order | Generate neighboring chunks in different orders and after restart | Identical shared boundaries and stable persistent IDs |
| Destruction invalidates the world | Destroy the most connected structure while actors and objectives depend on it | Correct navigation, collision, persistence, and bounded debris work |

Choose one difficult representative fixture before expanding the content set. Treat numerical probe sizes as explicit project assumptions.

## Decision systems

Separate sensing, memory, action selection, execution, and presentation. Author what the player can infer: reaction delay, commitment, telegraph, success, failure, and recovery.

| Technique | Mechanism and best use | Avoid / cost | Observable proof |
|---|---|---|---|
| FSM | Explicit state, guarded transitions, entry/exit actions; fit small enemies and simple modes | Many cross-cutting states multiply transitions | State/transition trace explains every action and interruption |
| Hierarchical / parallel FSM | Share parent behavior and separate independent state axes; fit locomotion plus combat modes | Implicit ancestor transitions and inconsistent cancellation become difficult to reason about | Death/stun/pause correctly interrupts each leaf state |
| Behavior tree | Compose success/failure/running tasks with selectors and sequences; fit reusable reactive behavior [A1] | Tick policy, memory, abort semantics, and side effects must be explicit | Active branch and abort reason explain a blocked or canceled action |
| Utility selection | Score candidate actions with normalized response curves; fit needs, tactics, and competing goals [A2] | Score scales can dominate; reevaluating every frame causes oscillation | Display candidate scores; hysteresis produces stable yet responsive choices |
| GOAP | Search action preconditions/effects/costs to satisfy a goal; fit recombinable actions and changing obstacles [A3] | Search cost, stale symbolic facts, and execution failure require budgets and replanning | Plan trace includes rejected actions, expansion count, and recovery |
| HTN / authored task decomposition | Expand high-level tasks into context-dependent subtasks; fit authored squad routines and strategic scripts | More authoring and less unplanned recombination than open-ended planning | A task can explain its decomposition and fail into an intentional fallback |
| Minimax / alpha-beta | Search adversarial moves with evaluation; fit small deterministic turn games | Branching, horizon effects, and imperfect information limit naïve use | Compare against legal-move oracle and known tactical positions |
| Monte Carlo tree search | Allocate simulations using exploration/exploitation; fit large turn decision spaces with useful rollouts | Rollout quality, stochastic variance, and hidden information need care | Fixed-budget strength improves against baselines without illegal knowledge |
| Learned policy | Execute a trained mapping under constrained observations/actions; use when training and evaluation are justified | Dataset shift, explainability, runtime cost, and reproducibility | Unseen-scenario suite beats a simpler baseline and has a safe fallback |
| Language-model dialogue / planning | Generate bounded dialogue or candidate high-level actions, then validate against game rules | Latency, cost, outages, nondeterminism, and prompt injection; never make free text authoritative | Invalid actions are rejected; offline fallback preserves game progress |

Use a hybrid only where responsibilities remain clear: utility picks a goal, a tree/FSM executes it, and navigation computes motion. More layers do not automatically improve behavior.

- Make action execution transactional at the game-rule level: reserve required objects, validate on use, release reservations on cancel/death, and avoid granting rewards twice.
- Give actions a maximum duration or progress condition; a permanently running task can silently stall an agent.
- Reconsider decisions on relevant changes and scheduled intervals; do not rescan the whole world every render frame.
- Expose a reason for every decision: observed fact, memory age, candidate score, selected plan, and failure code.
- Implement difficulty through perception, reaction, accuracy, coordination, resources, or planning budget; make any privileged information an explicit design choice.
- Define tie-breaking deterministically when replays require it; randomized choices need owned PRNG streams.

## Perception, navigation, and coordination

Treat perception as a bounded query pipeline: cheap range/category filter → visibility/hearing tests → confidence and memory update → decision notification.
Maintain last-known information separately from current truth. Test occlusion, forgetfulness, noise, and false alarms rather than granting all agents global knowledge.

| Technique | Mechanism and best use | Avoid / cost | Observable proof |
|---|---|---|---|
| BFS / Dijkstra / A* | Search a graph with uniform cost, weighted cost, or a heuristic respectively; fit grid/waypoint/navmesh paths [A4] | A* optimality needs suitable heuristic/search conditions; dynamic costs invalidate cached routes | Compare small cases with Dijkstra and inspect expansion count |
| Navigation mesh | Search walkable polygons, then refine a corridor; fit continuous traversable surfaces [A5] | Agent radius/height and movement abilities affect walkability; a path is not collision geometry | Draw mesh, corridor, clearance, and rejected links for failing routes |
| Hierarchical / tiled navigation | Search coarse regions and refine locally; fit large or streamed worlds | Boundary stitching and stale tiles need lifecycle/version handling | Long routes survive chunk unload/reload and local changes |
| Flow / distance field | Build cost-to-go from a shared destination and descend its gradient; fit many agents with common goals [A6] | Rebuilds, distinct goals, agent sizes, and crowd avoidance add work | Field amortizes cost and reaches goals without invalid corner cutting |
| Incremental replanning | Repair affected search regions after changes; fit frequently edited maps | Bookkeeping may exceed full search on small maps | Obstacle-edit benchmarks improve total work and retain correct paths |
| Steering / local avoidance | Choose near-term velocities using neighbors and obstacles; fit smooth crowd motion | Local methods can deadlock and cannot prove global reachability | Head-on, doorway, and concave-obstacle tests have explicit recovery |
| Space-time reservations | Reserve cells/edges or occupancy windows; fit tactical grids and tightly controlled multiagent routes | Time horizon and agent ordering affect throughput and fairness | Agents never swap through the same edge illegally or starve indefinitely |
| Smart links / traversal actions | Attach climb, jump, door, ladder, elevator actions to graph edges | Link execution may fail after path creation; reserve and revalidate | Agent resumes, replans, or reports failure after a blocked link |

For groups, coordinate intent separately from motion:

- Assign roles, targets, or slots with explicit ownership; avoid every ally selecting the same cover point.
- Lease reservations with expiry and cancellation; a dead agent must not hold a doorway or resource forever.
- Budget perception, decisions, replanning, and steering independently; their useful update rates differ.
- Stagger scheduled work to avoid a simultaneous think/replan spike; account for the resulting reaction delay.
- Use spatial indexes and bounded neighbor sets for crowds. All-pairs neighbor search grows quadratically; a spatial partition helps only when occupancy remains controlled.
- Represent offscreen agents more coarsely only when the player-facing rules tolerate it; reconcile resource use and travel on reentry.
- Keep a deadlock recovery policy: wait priority, retreat, alternate route, reservation reassignment, or an intentional fail state.

## Generation techniques

Use these as composable mechanisms. The PCG textbook covers constructive methods, grammars, search, and evaluation; select chapters for the technique actually needed [A7].

| Technique | Mechanism and best use | Avoid / cost | Observable proof |
|---|---|---|---|
| Mission / dependency graph | Generate objectives, keys, locks, and dependencies before geometry | Cycles can softlock; geometry embedding may fail | Reachability with acquired abilities proves a completion path |
| Graph grammar | Rewrite nodes/edges using authored productions; fit missions, roads, and progression | Rules interact globally; termination and growth need bounds | Derivation trace and structural invariants explain each output |
| Shape grammar / L-system | Apply geometric or symbolic production rules; fit buildings, plants, patterned levels | Self-intersection, runaway growth, and repetition require constraints | Size bounds and collision checks pass across a seed corpus |
| BSP / room-and-corridor | Partition space or place rooms, then connect them; fit readable dungeons | Rectilinear sameness and awkward connections need controls | Every required room is reachable with intended route lengths |
| Cellular automata | Repeated local neighborhood updates; fit caves and organic masks | Local smoothing can isolate regions and erase passages | Flood-fill and clearance validators pass after repair |
| Wave Function Collapse | Collapse weighted tile/pattern choices and propagate adjacency constraints [A8] | Contradictions require retry/backtracking; local validity does not imply solvability | Bounded runtime, contradiction rate, and global progression checks |
| Gradient / value noise | Evaluate continuous pseudo-random fields; fit texture, elevation, and variation [A9] | Noise has no semantic understanding; scale, tiling, and aliasing matter | Frequency/slope maps and chunk seams match intended scale |
| fBm / ridged noise / domain warping | Combine octaves or distort sample coordinates; fit multiscale landscape forms | More samples cost more; excessive high frequencies obscure traversal | Spectral/detail settings preserve navigable macrostructure |
| Voronoi / distance fields | Classify nearest sites or distance to features; fit regions, borders, biome masks | Distance choice and seed distribution impose visible structure | Boundary and nearest-feature queries match designed regions |
| Heightfield terrain | Store one elevation per horizontal sample; fit broad terrain with simple editing | Cannot represent overhangs or stacked caves directly | Collision, normals, LOD seams, and navigation agree |
| Voxel / density-field terrain | Extract surfaces from volumetric occupancy/density; fit caves and editable solids [A10] | Memory, meshing, collision rebuilding, and LOD cracks can dominate | Edits crossing chunk boundaries produce watertight playable surfaces |
| Hydraulic / thermal erosion | Transport material using water flow or slope relaxation; fit terrain shaping | Iteration cost and boundary conditions; visual plausibility is not physical validation | Track material change, stable boundaries, and preservation of required routes |
| Poisson-disk / blue-noise sampling | Enforce separation using neighborhood rejection; fit foliage and distributed objects [A11] | Variable density and chunk borders need explicit spacing rules | Minimum-distance checks and density statistics pass |
| Stratified / weighted sampling | Allocate samples per region or importance weight; fit controlled coverage and encounter placement | Biased weights and low counts can erase rare content | Coverage and probability tests agree with authored targets |
| Boids / field-guided agents | Blend local separation, alignment, cohesion, and goal influences; fit flocks and ambient motion [A12] | Naïve neighbors are expensive; steering is not global navigation | Crowd coherence, obstacle behavior, and neighbor cost remain bounded |
| Prefracture + support graph | Partition assets and release chunks when support/bonds fail; fit bounded destruction [A13] | Many active fragments and collision shapes consume CPU; replication adds cost | Worst-case break respects debris limits and stable support behavior |
| Runtime cuts / voxel destruction | Modify geometry/occupancy and rebuild affected representations | Topology, collision, navigation, saves, and synchronization must agree | Cut/break/reload reproduces the same playable opening |
| Search-based generation | Optimize candidate content against explicit objectives and constraints | Evaluation is expensive and can exploit a weak fitness function | Held-out human/gameplay checks agree with measured improvement |

Prefer authored anchors plus procedural variation when narrative beats, onboarding, pacing, or competitive fairness require strong control.

## Space colonization

**Mechanism:** sample attraction points in a desired growth region. Assign each point to its nearest existing node within an influence radius. Extend influenced nodes by a bounded segment in the normalized aggregate direction; remove points within a reached-distance threshold. Repeat until growth stops or the budget expires. The original tree-modeling paper describes this construction [A14].

**Use** for art-directed branches, roots, veins and growth-like structures. Treat it as a geometric model unless biological behavior is separately justified. Preserve the graph for later meshing, taper and attachment generation.

**Avoid or constrain** unbounded point/node searches, zero aggregate directions, intersecting branches, inaccessible attractors and mesh self-intersections. Use a spatial index when measured scale warrants it. Define termination and minimum segment rules.

**Proof:** run sparse, dense, asymmetric and disconnected attraction regions. Inspect topology and branch clearance, verify finite termination, and profile the actual point/node counts. Store seed and parameters; do not infer reproducibility across generator versions.

## Reaction-diffusion

**Mechanism:** maintain two concentration fields and update diffusion plus local reaction/feed/removal terms. A Gray-Scott-style form uses `dU/dt = Du*laplacian(U) - U*V*V + f*(1-U)` and `dV/dt = Dv*laplacian(V) + U*V*V - (f+k)*V`. Sample neighboring cells from the previous state and write to a separate buffer. Karl Sims provides an illustrated model explanation [A15].

**Use** for evolving organic material patterns, masks or bounded field mechanics. Prefer offline baking when runtime evolution does not affect the experience.

**Avoid or constrain** treating a visually interesting field as a physical biology/fluid simulation. Define boundary conditions, grid scale, timestep and Laplacian stencil together; copied constants are not universal stability guarantees. Bound iteration count and GPU-memory cost. Clamping concentrations can change behavior and conceal instability.

**Proof:** compare fixed-input runs, boundaries, resolution changes and long-duration behavior. Check finite values and convergence sensitivity under smaller steps. Validate any gameplay interpretation independently from the rendered pattern.

## Build a constrained generation pipeline

1. Define hard invariants: reachable exit, valid start, minimum clearance, resource sufficiency, biome adjacency, maximum size, and generation-time ceiling.
2. Define soft goals separately: pacing, novelty, sightlines, difficulty, symmetry, and visual variety.
3. Generate a coarse topology or progression skeleton before decorative detail where completion depends on topology.
4. Embed the skeleton into geometry; reserve critical paths, boss arenas, spawn safety, and traversal abilities.
5. Add fields, local constraints, encounters, and decoration using independent random streams.
6. Validate semantic playability with the same movement/rule assumptions as the game; connected pixels alone do not prove a character can traverse them.
7. Repair targeted violations where repair preserves intent; bound retries and use a known valid fallback if the budget expires.
8. Emit a generation report containing version, seed, parameters, timings, validators, retries, repairs, and generated IDs.

Keep retries observable. A generator that succeeds eventually in development can hang on a player's pathological seed.
Distinguish diversity from randomness: compare layout structure, route choices, encounter composition, and pacing, not only screenshot differences.
For competitive maps, evaluate side advantage, resource access, spawn exposure, and traversal time; symmetry alone does not prove balance.

## Seeds, versions, and incremental worlds

- Persist generator version, PRNG algorithm/version, seed, parameters, content catalog hash, and important generated results or deltas.
- Do not promise that the same seed reproduces an old world after algorithm, library, content, or floating-point changes.
- Derive independent streams from stable keys such as `(world_seed, subsystem, region_id, entity_id)` using a specified stable hash; avoid language-runtime hashes that may vary between runs.
- Generate chunk borders from shared world coordinates or common boundary constraints. Avoid independent edge sampling that produces cracks or incompatible routes.
- Separate generated baseline from player modifications. Persist removed objects, placed structures, opened containers, and destroyed terrain with stable identities.
- Decide whether old saves retain an old generator, store baked results, migrate explicitly, or warn about regeneration; never silently erase player edits.
- Use bounded local dependencies for streaming where possible. Erosion, roads, rivers, and global missions may require regional preprocessing or shared summaries.
- Keep CPU/GPU implementations from being assumed bit-identical. Use an authoritative representation when gameplay or replication depends on the generated result.

## Proof and failure diagnosis

| Symptom | Likely cause | Useful evidence / next action |
|---|---|---|
| Agent flickers between actions | No commitment/hysteresis, noisy perception, or incompatible utility scales | Plot scores and transition reasons before retuning |
| Path exists but agent is stuck | Clearance mismatch, controller limits, dynamic obstacle, or failed traversal link | Overlay path corridor, actual shape, and steering velocity |
| Agents all hesitate together | Synchronized decision scheduling or shared contention | Timeline of per-stage AI work and reservation waits |
| Seed works only in one session | Shared PRNG consumption, unordered iteration, or missing version/state | Regenerate in different chunk orders and compare canonical output |
| Valid local tiles yield impossible level | Missing global topology/progression constraints | Run reachability with key/ability state and retain the counterexample |
| Generator produces bland variation | Constraints collapse diversity or fitness rewards sameness | Compare structural metrics and rejected candidates |
| Destruction ruins a save or match | Cosmetic chunks treated as authoritative or missing geometry deltas | Replay damage operations and verify topology/state hashes |

Deliver one reproducible hard fixture, measured runtime/quality bounds, generation or decision traces, and an explicit fallback. Avoid presenting a selected attractive seed as evidence of generator reliability.

## Primary sources

- **A1:** Colledanchise and Ögren, [Behavior Trees in Robotics and AI](https://arxiv.org/abs/1709.00084).
- **A2:** Kevin Dill and Dave Mark, [Improving AI Decision Modeling Through Utility Theory](https://www.gdcvault.com/play/1012410/Improving-AI-Decision-Modeling-Through).
- **A3:** Jeff Orkin, [Three States and a Plan: The AI of F.E.A.R.](https://gdcvault.com/play/1013459/Three-States-and-a-Plan).
- **A4:** Amit Patel, [Introduction to A*](https://www.redblobgames.com/pathfinding/a-star/introduction.html).
- **A5:** [Recast Navigation](https://github.com/recastnavigation/recastnavigation) and its maintained navigation documentation.
- **A6:** Amit Patel, [Flow Field Pathfinding for Tower Defense](https://www.redblobgames.com/pathfinding/tower-defense/index.html).
- **A7:** Shaker, Togelius, and Nelson, [Procedural Content Generation in Games](https://link.springer.com/book/10.1007/978-3-319-42716-4), with author-hosted material at [pcgbook.com](https://www.pcgbook.com/chapter01.pdf).
- **A8:** Maxim Gumin, [WaveFunctionCollapse implementation and explanation](https://github.com/mxgmn/WaveFunctionCollapse).
- **A9:** Ken Perlin, [Improved Noise reference implementation](https://mrl.cs.nyu.edu/~perlin/noise/).
- **A10:** Ryan Geiss, [Generating Complex Procedural Terrains Using the GPU](https://developer.nvidia.com/gpugems/gpugems3/part-i-geometry/chapter-1-generating-complex-procedural-terrains-using-gpu); separate historical implementation details from the field/chunk technique.
- **A11:** Robert Bridson, [Fast Poisson Disk Sampling in Arbitrary Dimensions](https://www.cs.ubc.ca/~rbridson/docs/bridson-siggraph07-poissondisk.pdf).
- **A12:** Craig Reynolds, [Flocks, Herds, and Schools](https://www.red3d.com/cwr/papers/1987/boids.html).
- **A13:** NVIDIA, [Blast support-graph and fracture documentation](https://github.com/NVIDIAGameWorks/Blast/blob/master/docs/api/introduction.rst); inspect current source/platform support before selecting an integration.

- **[A14] Runions, Lane and Prusinkiewicz, Modeling Trees with a Space Colonization Algorithm:** https://www.algorithmicbotany.org/papers/colonization.egwnp2007.pdf — original algorithm and geometric controls.
- **[A15] Karl Sims, Reaction-Diffusion Tutorial:** https://www.karlsims.com/rd.html — Gray-Scott fields, diffusion, reaction and parameter behavior.
