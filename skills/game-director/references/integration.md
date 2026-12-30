# Coordination in a shared world

## Authoritative state

Distinguish design authority from the writer in the running game.

| Decision | Rule source | Runtime behavior |
|---|---|---|
| Input, time, pause, physics, health, NPCs, collision response | Interaction & Simulation | The existing host advances game state, seeds, time and lifecycle. Keep render interpolation outside this state. |
| Encounter policy | Encounter Director chooses an admissible demand and when to defer | Interaction & Simulation commits an arrival. No cue or view can independently create a threat. |
| Consequences of an incident | Environmental Causality identifies recipients, delay, occlusion and expiry | Simulation Architect specifies shared dynamics when needed. The host is authoritative. |
| Pass integration | Rendering Architect sets ordering, spaces and fallback | Render outputs may feed presentation or review. Keep decisions independent of their resolution. |
| Replay comparison | Replay & Verification Director sets test conditions and compares evidence | The recorder observes host state. Only the host applies validated replay inputs. |
| Coupled environmental rules | Simulation Architect defines units, exchange rules, event phases and bounds | Interaction & Simulation advances the host model and publishes a single committed result per tick. |
| Adaptive detail | Performance Director measures cost, chooses budgets and governs recovery | Apply presentation decisions in the renderer. Procedural Rendering implements GPU changes when needed. Timing telemetry can tune quality, never game rules. |
| Reward criteria, equipment effects, unlocks | Progression Lab | The runtime commits a validated event once, updates inventory and persists it through existing saves. Repeated presentation cannot grant value. |
| Story beat, memory and optional ending | Imminence | Apply the transition once in the host. Keep visit memory separate from equipment and account state. |
| Articulation and contact | 3D Asset Studio supplies proxy, mount, axis and limit. Motion & Biomechanics Director defines support, pose and the phase that can deliver force. | Simulation Architect accounts for exchanged energy where systems interact. Runtime resolves contact and commits work. The rig reads the result once. |
| Splat coverage | Gaussian Splat Director weighs capture gaps, translucency, projected size and residency against the simpler alternative. | The layer consumes scene state. Authority for landing, cover or a hit stays with the host even if the rendered layer provides a visual pick. |
| Weather and light | Living Worlds renders visual responses | For gameplay-affecting weather, read the host's visibility or friction. Never estimate gameplay weather from rendered wetness. |
| Surface and shape | Morphogenesis defines rest shape and deformation, Shader Atlas supplies a surface field | Choose one CPU or GPU implementation per operation. Procedural Rendering manages any assigned bulk execution. Preserve the silhouette and logical IDs at low detail. |
| Sound | Soundscapes & Audio supplies event mapping, sound and playback policy | The host emits events. Living Worlds spatializes scene layers. Mute, unavailable clips or a suspended audio clock cannot gate gameplay. |

Keep game state separate from renderer options, effects and independent clocks. In a visual-only scene the existing app is the host. A pre-existing source is an input even when its owner has no work. No blanket requirement to pass unrelated state to every skill.

## Minimum handoff

Give each producer and consumer a stable boundary. Name the output, the consumer, a test and any units, axes, coordinate space, rate, range or schema that affect correctness. Include a representative value and a failure value. Specify which file or function each contributor may change. Prefer disjoint symbols even when two changes share a file. Integrate shared files through one named editor.

For events use a run or save scope plus a stable identity when duplicates are possible. Separate a per-event delta from an accumulated total. Reject stale work after reset. Reuse existing identifiers and save versions. Where an upgrade can charge currency, commit the spend and grant atomically or make retry safe. Verify restoration and migration on a copy before modifying a real save.

For read-only effects test repeat, pause, transition, teardown, low detail, mute and reduced motion where relevant. Rebuild effects on seek or discard them. If artwork must affect gameplay, specify a geometry or simulation input explicitly and test against it. Keep effects downstream.

## Little Providence

A worked test design for `python3 -B scripts/route.py simulation runtime performance --mode test` uses [MOTE's event model](https://github.com/EddizEge/mote/blob/main/src/contracts.ts) as inspiration.

1. Simulation Architect specifies a rain event with identity, position, separate wetting and awareness radii, strength and tick-based lifetime. Put a dry plot and a witness between the two radii on level ground. The witness can notice the shower while the plot receives no direct water. Runoff, if modeled, is a separate transfer.
2. Interaction & Simulation accepts one cast, commits each transfer once and publishes the result. Compare an inside plot, the witness area and an outside control. Pause and reset during the effect. Check that a stale event cannot water a new island.
3. Performance Director compares the same seeded actions and simulation ticks with full and reduced effects. Force a slow sequence, then sustained headroom. Check bounded recovery and identical authoritative outcomes. Record measured frame intervals separately from synthetic governor tests.

For the executable plan fixture see `cases()['Little Providence']` in `scripts/selfcheck.py`. Its structural checks do not measure a device.

## Iran on the Wing

[Infinite Meadow](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/tree/3197d6b054b6245acf386552718b5fd41519179c/examples/examples/infinite-meadow) uses flight state to animate a bird. The Iran v3.2 controller already charges a finite reserve during the downstroke. Adding another lift impulse on the visible flap would double-count work. Read the current project again before transferring either design.

Compare the same pull in still air with normal work, work disabled and visuals disabled. Match starting height, speed, input and ticks. A bird can gain height simply by trading speed. Compare the change in gravitational plus kinetic energy per unit mass, reserve spent and drag. Repeat a glide in rising air to distinguish soaring from powered climb. If only the silhouette is weak, retain the tested controller.

For an airflow cue, compare the existing effect with soft projected kernels at the same exposure and camera. Ask whether the player can see the direction of lift and the landing branch through a turn. Keep a simpler cue if both answer equally well at lower cost. A procedural kernel does not establish the quality of a streamed reconstruction.

Try `python3 -B scripts/check.py references/wing-review.json` for the narrow case where the underlying model is sound. Both specialists read the same tick and can work independently. Add simulation and runtime when the model needs changes. This fixture records an unrated test design.

## Checked plan format

Use a plan file when a missed handoff would be costly. For a small change a direct observation often says more. A decision key describes work, a field describes data, and an edge orders artifacts. This example is a design exercise.

```json
{
  "goal": "Expose wheel travel to the existing rig",
  "mode": "design",
  "outcomes": {"At full extension the visible wheel follows the physical contact trace":["runtime","asset"]},
  "keys": ["runtime", "asset"],
  "budget": 2,
  "lead": "World Architect",
  "owners": {"runtime":"Interaction & Simulation","asset":"3D Asset Studio"},
  "writes": {
    "runtime": ["drive.js#solveSuspension"],
    "asset": ["running-gear.js#pose"]
  },
  "fields": [
    {"id":"wheel.travel","class":"state","writer":"runtime","readers":["asset"],
     "contract":"Signed metres along local up, read after each tick. Reset to rest on spawn."}
  ],
  "handoffs": [
    {"from":"runtime","to":"asset","output":"Travel trace and local axis","test":"Rig follows rest and full extension"}
  ],
  "checks": {
    "runtime":"Compare contact on the same route",
    "asset":"Inspect mounts at both travel limits"
  }
}
```

## Check the brief independently

Write outcomes from the request before consulting the assignment list. Map each observable claim to the decisions it depends on. If a brief asks for payout rules, reliable saving and a new cue, a passing save check tells us nothing about the other two. Keep those claims visible even if their work was missed. An empty list leaves a claim pending.

For a separate check, supply the original map as `--outcomes brief.json`. This file takes precedence over the embedded map.

```json
{"Set the payout":["progression"],"Retries preserve the balance":["runtime"],"Play the new cue":["audio"]}
```

Run `python3 scripts/check.py plan.json` to inspect gaps. Each claim inherits its weakest decision observation. If several claims share a decision, keep it pending until all have evidence. Record only guides actually read in `consulted`, for example `["game-director","runtime","asset"]` for the wheel example. For projection, `asset` records reading the parent guide and `bake` its nested recipe.

With `--require-supported`, a supported review needs explicit outcomes, passing observations and reported reads for the lead and owners. Unreported reads remain unknown. The checker cannot infer missing claims from prose, authenticate reads or inspect a rendered result. Compare the map to the request and check the actual work.

## Plan details

Use decision keys from registry.json including any automatic world decision. The canonical role catalog joins each stable skill identifier to its title, codename, aliases, decision, domain, deliverable, trigger and skip examples, and typed field authority. The historical role directory and decision registry are generated compatibility views. The keys array can mix specialist titles, codenames and decision keys. In the optional lead and owners values, use titles, codenames or stable identifiers. Keep decision keys in all other places, including the keys of owners, checks, writes and observations, plus field and handoff endpoints. Show lead_title, owner_title and reports_to_title in the human summary. Keep lead, owner and reports_to in stored integrations for compatibility.

The optional lead must match the route. List permitted edit targets by canonical project-relative file or file#symbol, using one spelling for every path and symbol. Omit writes for read-only reviews. For state and committed events, the only writable decision is runtime. Use writer "host" to consume an unchanged input. Use class "event" for game events, "policy" for design parameters and "view" for derived effects. Read and write authority belongs to role-catalog.json, not to individual exceptions in prose. A view cannot supply authoritative gameplay: atmosphere, material memory, everyday routines and intrinsic play are policy owners, like simulation, story, progression, encounter, geospatial and causality. Only runtime commits their resolved results. Cinematography, splats, perception and rendering output views. Visual Critic writes no production fields. Replay proposes policy or test conditions, and may inspect views as evidence, not feed them into game rules. Motion may define a phase policy or a visual pose; a sampled pose never pays for a physical stroke. Read-only fields describe data flow and may span ticks. Handoffs describe a one-way build order between active decisions. Describe already available interface inputs in the field contract rather than adding a reverse dependency. Every connected workstream must link through a handoff or a shared field. Explicit independent workflows may have distinct connected components; never invent a data dependency to satisfy a graph test. Independent observers of one host event can proceed in parallel. The displayed delivery order is one valid sequence. Only explicit handoffs impose ordering.

## Interface and tutorial seam

UI/UX & Onboarding Director proposes journey, control semantics, cue/training policy and presents host state. Interaction & Simulation alone commits gameplay and durable progress, exposes run-scoped resolved events, and applies actual input bindings. A host-confirmed action can advance the tutorial observer; a rendered hint must not directly mutate game state. UI skip/replay preferences remain separate from rewards. Compare same route with assistance on/off, skip, remap and restart; actual phone and human learning remain distinct evidence.
