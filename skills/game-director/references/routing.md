# Choosing a contribution

An open question starts with [Adaptive Analysis Director](adaptive-analysis.md). Use the named selector compiler below once a decision is clear. A quoted question can go straight to scripts/adaptive.py. Quick, Deep, Exploratory and Adversarial describe investigation strategy. The existing explore, design, audit, build and test modes still describe the type of work.

World Architect is the starting point when the right scope is unclear. If the cause is known, start where it can be changed. A room can contain a hundred objects and need a single lighting adjustment.

## Four ways into an experience

Use these phrases as aliases in the route compiler. They select existing responsibilities. Keep one host writer, and scope the change to the missing decision.

| Phrase | Start with | Change course when |
| --- | --- | --- |
| [Emotional Direction](emotional-direction.md) | World Architect can first identify what someone expects and what would change that feeling. | A known timing problem goes to Encounter. The meaning of a clue belongs with Imminence. A broad concern may end in triage. |
| [Sensory Realism](../../ui-ux-director/references/playbooks/perception-director/references/sensory-realism.md) | Perception Director checks near-body evidence, framing, sight and recovery in motion. | A fixed-camera failure may be composition, illumination, material, motion or rendering. Route only the demonstrated fault. |
| [Acoustic Storytelling](../../game-audio/references/acoustic-storytelling.md) | Soundscapes & Audio shapes source, mix, contrast and timing. | Existing source placement alone belongs to Living Worlds. For a new source and its placement, Living Worlds leads with Audio. |
| [Immersive Interface Design](../../ui-ux-director/references/immersive-interface.md) | UI/UX & Onboarding Director makes a control, instrument or tutorial legible in context. | Broken input, saves and accepted actions need Interaction & Simulation. Camera comfort alone belongs to Perception. |

For a combined scene use the [seven checks](sensory-checks.md). The [open probe contract](probe-contract.md) demonstrates matched positive and negative controls across craft boundaries. Avoid adding contributors by default.

## Examples

| Request | What earns a place in the work? |
| --- | --- |
| A blind corner feels punishing | Encounter Director (`encounter`) checks simultaneous demands and travel time. If the warning alone was masked, change `audio` or `perception` and leave the schedule intact. |
| A passing ferry should reshape the harbour | Environmental Causality (`causality`) selects the wake, observers and unaffected shore. Add `simulation` to model interacting waves or `runtime` to integrate a new authoritative effect. |
| Wet paving loses a moving reflection | Rendering Architect (`rendering`) compares off-screen loss and history failure to an inexpensive proxy. Use `shader` alone for a wrong surface response. |
| A demonstration loses after a visual edit | Replay & Verification Director (`replay`) compares inputs, conditions and first divergence. Use `runtime` for a host fix. Use `critique` for how the recorded frames read. |
| A wingbeat looks weak | Plot vertical speed, airspeed and work across one beat. If work arrives on time, let Motion & Biomechanics Director (`motion`) adjust articulation. If only the camera cancels the rise, use `perception`. Revisit `simulation` and `runtime` when the energy trace is wrong. |
| A foot slides on a moving deck | Compare the planted foot to the deck in deck coordinates. A wandering joint with stable support calls for `motion`. A bad support transform calls for `runtime`. Involve `asset` if the mount or rig cannot attain the pose. |
| The courtyard scan breaks up when turning | Gaussian Splat Director (`splat`) compares fixed full detail to the stream on the same turn. Persistent holes suggest missing coverage. Transient holes suggest residency or ordering. Use `gpu` for a proven execution issue. For a playable parapet keep the contact proxy with `asset`. |
| A splatted scene casts the wrong hue | If the same tint affects opaque calibration swatches, inspect the shared output transform. A scene containing splats need not change representation. |
| The landing is hidden on phones | Perception Director (`perception`) frames the jump. Add `runtime` only if input or collision needs to change. |
| Review a delivered build | Visual Critic (`critique`) can inspect actual frames alone. Add World Taste (`art`) for a new comparison protocol. The maker owns any correction. |
| A garden to leave running | World Art Director (`world`) can establish composition alone. Add Living Worlds (`environment`) if shadows or weather need to evolve. |
| A relief looks painted on | World Taste (`art`) can compare silhouette and grazing light. Use the finding to choose a mesh repair (`asset`), lighting change (`environment`) or surface correction (`shader`). A critique can end at the diagnosis. |
| A fern meadow | For a new growth rule, choose Morphogenesis (`form`). For thousands of approved ferns, choose Procedural Rendering (`gpu`). For both, let Procedural Rendering integrate a single proven specimen. |
| A waterfall behind a wall | Use Living Worlds for placement. For a new loop alone choose Soundscapes & Audio (`audio`). When both change, let Living Worlds lead the listening comparison. |
| A carpet remembers visitors | Imminence (`story`) can interpret an existing history. Add Interaction & Simulation (`runtime`) if the host must remember something new. Add Progression Lab (`progression`) only for lasting benefits or meaningful tradeoffs. |
| Rain diverts a stream and changes crop yields | Simulation Architect (`simulation`) defines the field, update order and loss terms. Use Interaction & Simulation (`runtime`) to integrate a new rule, input or save. A rain shader alone belongs to Shader Atlas. |
| A storm stutters on phones | Performance Director (`performance`) compares frame intervals and memory at matched load. Add Procedural Rendering (`gpu`) for changes to batching or GPU passes only if warranted by evidence. |
| Rainfall should feel alive, even under load | World Architect coordinates `simulation runtime performance`. Keep event timing independent of the number of visible drops. See the [Little Providence example](integration.md#little-providence). |
| Painted Blender views | `bake` opens the Texture Baking recipe inside 3D Asset Studio. Add `asset` for a UV repair or a change to the model. |
| A new unlock, retry-safe saving and a chime | World Architect coordinates `progression runtime audio`. Prove one qualifying event changes inventory once. Silence should preserve the result. |

These are examples. If a witness becomes an operator, check what actually changed before revising the brief. Prefer a short explanation of the critical decision to a list of roles. For a complex handoff, a useful note might read “The host emits a single confirmed unlock. The cue consumes that event. The restored balance passed a retry, but playback remains unverified.”

## Optional local tools

Look up titles and older names in [role-catalog.json](role-catalog.json), the single authoring source for identities, trigger/skip guidance, decision ownership, and field authority. [roles.json](roles.json) and [registry.json](registry.json) are generated compatibility views. Update the canonical source, then run `python3 scripts/catalog.py --write`; without `--write` the command detects stale views. A name in an old playbook may now be a recipe. Resolve the current guide once. Keep existing guide reads when the brief evolves.

From the game-director skill root with Python 3.9 or later, try `python3 scripts/route.py form gpu --mode design`. The script accepts explicit keys, stable IDs, titles and aliases. Describe a project in chat. A director-only request returns triage, not a fictional assignment. Supply concrete decisions when they are known. Its `guides` entries are paths relative to the plugin's skills directory. For cloud skills, the first segment selects the package and the remainder is the resource. Read those resources using the available skill reader. The script never opens the guides itself.

A focused change stays with its owner. Unpartitioned multi-decision scene work brings in World Art Director when it includes `art` or `environment` alongside another scene decision, or combines `form` and `shader` (while pairs like `shader cinematography` without `world` stay with World Architect). For two linked decisions, `motion asset` stays with Motion & Biomechanics Director and `splat gpu` with Gaussian Splat Director. The existing form and GPU, audio and environment, asset and bake pairs keep their craft leads. The [flight example](integration.md#iran-on-the-wing) explains when to widen the team. Other mixed work goes to World Architect. Reporting lines express responsibility. They do not dictate execution order. Modes are explore, design, audit, build and test. The optional budget is a limit on integrated reviews, never a quota.

Run `python3 -B scripts/catalog.py` to verify the runtime role catalog and compatibility views. Full authoring regression tests and historical migration comparisons live in the source repository outside runtime plugin exports. See [integration](integration.md) for the optional outcome check.

## Evaluate actual selection

Try the same prompts in separate fresh sessions with no tag, a plugin tag and an explicit role. Keep the model, project and permissions fixed. Decide independently which changes are needed and which would be overreach. Record entry, final lead, observed reads, applied contributions and verified results separately. A positive trigger may lead to a handoff. An unavailable trace stays unknown. Compare missed work, unnecessary work and changes of mode. Evaluation corpora and blind answer keys (`case-corpus.json`, `routing-benchmark.json`) are maintained in the authoring repository and excluded from runtime installs so evaluated agents cannot inspect expected labels.


## Mapped flight and capture

- **Geospatial World Director** (`geo`) — Choose and verify geographic coordinates, terrain data, scale and provenance for real places. A fictional district needs only a stronger silhouette. Use World Art Director.
- **World Streaming Director** (`streaming`) — Choose working sets, loading order, fallbacks and eviction for moving viewpoints or streamed worlds. Everything fits and the steady frame is slow. Start with Performance Director.
- **Atmospheric Simulation Director** (`atmosphere`) — Design spatial weather, winds, lift, turbulence, air visibility and live or deterministic atmospheric state. Only the hue of distant mountains changes. Use Living Worlds or Shader Atlas.
- **Cinematography Director** (`cinematography`) — Design authored shot blocking, photo modes, directed shots, camera cuts, capture and reversible transitions into and out of play. Continuous steering comfort belongs to Perception Director.

For terrain, residency, weather and staged photography together, World Architect coordinates the four owners. Keep camera movement outside the integrator. A fixed small map can omit streaming. A request to tint haze alone can omit all four.


## Who owns the return journey?

A lane becomes easier to drive after a crossing. Route the retention and recovery model to memory. Add embodiment only if the grip change feels unexplained. Add everyday for a shepherd who has a destination of their own, and intrinsic when choosing to turn back is the open question. Replay owns the controlled comparison. For the sound of an already correct tyre contact, choose audio alone. Run scripts/route.py with the decision keys or the full titles.

## World-first interaction and learning

- `interface` → UI/UX & Onboarding Director, direct lead for usability, world-native visual controls, help and teaching.
- `interface runtime` → World Architect if new input, persistence or host rules are also needed. UI/UX owns the tutorial and journey; runtime owns committed results. Reuse a working host signal without routing runtime for a presentation-only hint.
- `interface perception` → World Architect when both the navigation journey and player camera change. Do not include Perception for a pure menu fix.
- `interface world` or `interface audio` → World Architect when both craft decisions genuinely change. Existing world objects or sources can be reused without extra ownership. A texture-only fix, established engine input repair or narrow camera problem remains focused.
- For onboarding, evaluate first visit, optional skip, independent practice, interruption and safe return; do not confuse a recognized route with a proof of human learning.

## Distinguish adjacent ownership

World Art Director composes the scene; World Taste defines the reference target and comparison; Visual Critic delivers an independent verdict without repairing the artifact. Living Worlds owns environmental presentation, not authored camera blocking or physical weather. UI/UX owns the visitor journey and teaching policy, Perception owns continuous view, Motion owns pose and force-phase policy, and Embodiment diagnoses their combined experience. A diagnosis can stop without a new implementation; add only the owner who can change the demonstrated cause.
