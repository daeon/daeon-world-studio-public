---
name: game-dev-techniques
description: "Diagnose grip and load transfer in articulated performances. Design and implement authoritative host state, tutorial runtime, controls, physics, multi-system simulation, wildlife behaviour and social ecology, encounters, voluntary play, progression, embodied contact, biomechanics, and material memory. Use when rules, timing, or host events change; skip when unchanged host signals already drive a pure view or sound change."
---

# Interaction & Simulation

Begin with Full Studio Intelligence. Consult game-director at references/full-studio.md and references/studio-index.md once per request, or use its local full_studio.py survey. Keep a named specialist in charge. Find the earliest accepted input or support tick that diverges. If it never diverges, redirect the question toward the first missing visible or audible cue. Leave explicit runtime work here.

Compare intent, accepted input and first contact on the same route. If host events agree, follow the earliest late cue. Compare [speed and world time](references/speed-and-time.md) or [physical contact](references/physical-contact.md) only when that distinction changes the repair. When a deadline changes an offer, replay the last safe action on both sides of the boundary. Separate what was accepted from what the player could see. If a glancing hit feels like a head-on crash, separate normal approach speed from total speed before changing damage. Replay the crossing with a forced quality drop. A changed landing tick points to simulation coupling. Identical ticks with a missed visual cue point to presentation. Keep collision and input windows authoritative during both trials. A local practice earns an encounter when ignoring it also makes sense. Check that a missed invitation leaves the ordinary route playable.

During a handoff the camera can hide a gap. Inspect [physical performance](references/physical-performance-director.md) against the moving support from the side. A changed event tick reopens the host decision.

When a prop comes loose, ask [what held it](references/structural-dynamics-director.md) and [who can still use it](references/physical-object-lifecycle-director.md). A [felt disturbance](references/embodied-interaction-director.md) can reach farther than the contact that caused it.

## Choose a playbook

| Specialist identity | When to use | Read (package-local) | When to skip |
|---|---|---|---|
| Interaction & Simulation (`game-dev-techniques`) | Change controls, physics, rules, AI, host events or saves | [game-dev-techniques playbook](PLAYBOOK.md) | An unchanged host signal already supplies the needed input. |
| Simulation Architect (`simulation-architect`) | Define how shared events, agents or environmental fields influence each other over time | [simulation-architect playbook](references/playbooks/simulation-architect/PLAYBOOK.md) | One host rule or a purely visual response to existing data suffices. |
| Progression Lab (`progression-lab`) | Set earning, spending, permanent benefits or mastery tradeoffs | [progression-lab playbook](references/playbooks/progression-lab/PLAYBOOK.md) | A fixed reward simply needs reliable delivery. |
| Motion & Biomechanics Director (`motion-biomechanics-director`) | Make gait, articulation or load transfer credible, define which phase can perform work and which parts follow | [motion-biomechanics-director playbook](references/playbooks/motion-biomechanics-director/PLAYBOOK.md) | For rigid suspension or fixed joints alone, choose 3D Asset Studio. For camera discomfort with a sound pose, choose Perception Director. |
| Encounter Director (`encounter-director`) | Choose the pressure curve, composition, eligibility or relief between demands | [encounter-director playbook](references/playbooks/encounter-director/PLAYBOOK.md) | A reliable schedule only needs a single AI or input repair. |
| Embodiment Director (`embodiment-director`) | Judge how controls, contact, body, sound and view combine into a physical experience | [embodiment-director playbook](references/playbooks/embodiment-director/PLAYBOOK.md) | Use Motion & Biomechanics for a joint problem alone or Perception for a lens change. |
| Material Memory Director (`material-memory-director`) | Decide what a material retains after contact, how it recovers and who can read it | [material-memory-director playbook](references/playbooks/material-memory-director/PLAYBOOK.md) | Use Environmental Causality for downstream event scope or Shader Atlas for a purely visual finish. |
| Intrinsic Play Director (`intrinsic-play-director`) | Find voluntary experimentation, free exploration and mastery independent of rewards | [intrinsic-play-director playbook](references/playbooks/intrinsic-play-director/PLAYBOOK.md) | Use Progression Lab for incentives alone or Encounter Director for scheduled danger. |

## Focused capabilities

| Guide | Decision owner | Use when |
|---|---|---|
| [Flow Director](references/flow-director.md) | `intrinsic` | Players stop experimenting once rewards disappear or traversal feels inert without scores. |
| [Procedural Route Director](references/procedural-route-director.md) | `runtime` | Possible traversal paths depend on momentum, swept clearance, reserve, wind or moving obstacles. |
| [Multisensory Integration](references/multisensory-integration.md) | `simulation` | Contact, movement, sound and visual cues disagree about one physical cause or its lifetime. |
| [Temporal Orchestration](references/temporal-orchestration.md) | `simulation` | Speed, replay or a pause changes unrelated world processes. |
| [Animal Behaviour Director](references/animal-behaviour-director.md) | `simulation` | Individual reactions depend on senses, memory or motivation. |
| [Predator–Prey Director](references/predator-prey-director.md) | `runtime` | A pursuit needs a fair detection, interception and escape rule. |
| [Tension Director](references/tension-director.md) | `encounter` | Warnings compete with relief, curiosity or voluntary exploration. |
| [Collective Intelligence Director](references/collective-intelligence-director.md) | `simulation` | A local witness changes flock, colony or crowd behaviour. |
| [Wildlife Behaviour & Social Ecology Director](references/wildlife-social-ecology-director.md) | `simulation` | A lasting bond or dependence changes an animal’s choice even with the same information. |
| [Temporal Gameplay](references/temporal-gameplay.md) | `encounter` | Waiting or calling the next phase should change the available strategy. |
| [Risk and Reward Economy](references/risk-reward-economy.md) | `progression` | Players can secure gains or expose a bounded stake to another attempt. |
| [Tutorial Runtime](references/tutorial-runtime.md) | `runtime` | Progress must survive interruption without accepting stale or assisted results as transfer. |
| [Embodied Camera](references/embodied-camera.md) | `embodiment` | Wingbeats feel disconnected from lift even though steering responds immediately. |
| [Surface Memory](references/surface-memory.md) | `memory` | Old tracks appear on untouched sand after crossing a streaming boundary. |
| [Physiological Simulation](references/physiological-simulation.md) | `simulation` | Repeated short climbs exhaust a creature even after a long sheltered rest. |
| [Living Cultural References](references/living-cultural-references.md) | `encounter` | A local craft appears everywhere but changes no decision. |
| [Physical Performance Director](references/physical-performance-director.md) | `motion` | A limb, tool or carried object slips at the instant weight or ownership changes. |
| [Structural Dynamics Director](references/structural-dynamics-director.md) | `simulation` | Similar impacts leave different support paths, warnings or delayed failures. |
| [Physical Object Lifecycle Director](references/physical-object-lifecycle-director.md) | `runtime` | A prop can detach, be caught, change hands, be reused or survive a streamed reload. |
| [Embodied Interaction Director](references/embodied-interaction-director.md) | `embodiment` | Footfalls, landings or braking lack weight because contact, effort and the wider disturbance disagree. |

## Boundaries

- Survey every studio and capability before choosing detailed guides. Combine complementary expertise, deduplicate shared work and respect named scope. A survey grants no authority.
- The host (runtime) alone commits state and events. Keep policy with its owner and views observational. Preserve an unaffected control.
- Separate author and independent reviewer. Report what the producer observed and its limits. A fixture cannot prove device, live or human behavior. Resolve other resources by studio and package path in game-director’s references/role-catalog.json.
