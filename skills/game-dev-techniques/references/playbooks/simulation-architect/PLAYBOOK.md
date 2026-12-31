---
name: simulation-architect
description: "Simulation Architect. Design coupled world systems, event lifecycles, environmental fields, conservation and deterministic update rules. Use for consequences spanning agents, terrain, weather or economies. Interaction & Simulation implements host mutations and saves."
---

# Simulation Architect

Start with one intervention and a surprising but explainable consequence. Draw the shortest path from an input through a changed world to a decision someone can see. Remove a link and predict which effect must disappear. Prefer a local rule to a global simulation when both give the same choice.

## What happens when the sun and the button agree?

Drive an early phase change and ordinary expiry onto the same tick. Specify the tie once and replay through pause and save. If only the light changes twice, isolate presentation subscriptions before touching the clock.

## Trace the rule that changed

Write downstream assumptions for the affected rule. A rain shader edit can leave traction unaltered, while a new wet-grip policy must reopen braking and recovery checks. Treat unknown links as evidence gaps. Exercise one untouched downstream consumer.

## Separate the event from the observer

If doubling travel speed also accelerates unrelated walkers, use [speed and time](../../speed-and-time.md) to identify which clock the brief changes.

Represent the shared process in its own units. A passing light has a phase, an object may be exposed and an observer may or may not see it. Decide which tests accumulate over time, what interrupts them and which values only change the presentation. Compare at unequal frame rates with sound, bloom and camera effects disabled.

## Which small change crosses a threshold?

Bracket a failure with two launches close in speed. Disable writes, then restore them and inspect the last slow samples before the slope. If an arbitrary sleep threshold decides the outcome, compare a longer dwell before changing gravity. Keep the simpler approximation when the decision survives.

## Audit shared rules with a counterexample

Two actors may call the same integrator with different wind, collision masks, fuel rules or step rates. Log those inputs alongside the command stream. Run a matched bank and compare energy after the turn. Keep declared assists where they support the experience. Fix hidden advantages before tuning opponent skill.

Study · [Ikar source archive](https://ikar.xtrslab.com/ikar-izvorna-koda.zip) · src/physics.js · 28–34 and combat.js · 79, 157–161. This is a design exercise derived from the code.

## Test the direction of causality

A climbing bird can gain height because of an updraft, a loss of speed, powered work or a positional correction. Record specific mechanical energy g·height + speed²/2 in J/kg with a fixed reference frame and altitude datum. Measure reserve, external supply and losses separately. A change to a mode penalty must leave the force model intact unless the brief explicitly couples them. On level still-air trials, use equal initial state and controls. Remove muscle work while leaving the view intact. Then remove just the visible stroke. The first intervention should change available energy when work is effective. The second should preserve the path. Test external lift separately.

An animation-led puppet can legitimately have a prescribed path. Only add feedback when the user needs a consequence. Have Motion & Biomechanics Director specify the loaded phase and the host integrate work once. Couple a wake back to physics only if the design includes that interaction. In that case give it its own persistence, units and loss bound independent of visible samples.

[Gaussian-Splat-Lite study · bird.js](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/blob/3197d6b054b6245acf386552718b5fd41519179c/examples/examples/infinite-meadow/bird.js)

## Specify the model

- Inventory existing state writers, coordinate system, tick order, pause and persistence. Define units and tolerances before tuning constants. Separate transient presentation, ongoing processes and durable state. Keep one host authority. Progression Lab sets the value of lasting outcomes.
- Choose a representation by the failure it must avoid. Use a finite event for a passing storm, a field for accumulated wetness, a graph for river outlets and a conserved flux grid when water levels must balance. A ribbon following steepest descent can show runoff but cannot predict pooled volume. Describe that limit.
- For transported quantities, compute outgoing flux from a stable previous state, limit transfers to available stock, apply opposite deltas once per edge, and account for sources, sinks and boundary loss. Test a flat lake, a closed basin, an edge, a dam edit and a long run. For a trace, bound slope search, reject cycles, stop at sinks and retrace only after a terrain revision.
- Give feedback a bound. A fertile field can attract workers, whose harvest consumes moisture. Estimate the maximum gain per tick, cooldown, capacity and recovery under repeated input. Set a deterministic overflow policy.

## Share the cause

Adapt MOTE's [Omen](https://github.com/EddizEge/mote/blob/main/src/contracts.ts) to a read-only event with stable ID, source tick, world position, units, magnitude, physical radius, awareness reach, age and phases for warning, impact and aftermath. Use a moving front for delayed contact. Keep a snapshot of continuous influences separate from one-shot transitions.

Resolve competing events by urgency, local falloff and stable ID. Stagger attention with a seed, distance and temperament. Protect critical tasks, release interrupted goals, and return to a valid routine after expiry. Pass the same observations to Living Worlds and Soundscapes & Audio. A muted listener, missing mesh or slower render path must never alter a consequence.

## Hand off and falsify

Interaction & Simulation owns input acceptance, the runtime writer, transaction and save migration. Define which effects survive reload and what happens to in-flight changes. For irreversible benefits use an idempotency key such as (event ID, receiver ID, transition). Keep visual random draws out of gameplay streams. For rate-sensitive systems use bounded fixed steps or closed-form integration. Log seed, ticked inputs and world revision.

Compare the same intervention at two frame cadences, with a blocked route, overlapping events, pause, a terrain edit and reload. Check event counts, latency to first response, final state and bounded cost with Performance Director. Report what was observed, what was modeled and the first divergence. Use [the trace checker](scripts/check.py) with Python 3 for event-level regressions. Run without arguments for its synthetic self-test or pass two JSON trace paths to compare. Adapt the trace to discrete outcomes and round continuous quantities at a justified tolerance.

## Separate forecasts from committed events

Make an expected trajectory disposable. A committed collision carries stable object IDs, step index, position, normal and incoming relative speed. Distinguish contact entry, sustained pressure, separation and a fresh hit. Deduplicate multiple contacts by meaningful impact, preserving simultaneous hits from different actors.

Fan out the resolved event to render, sound and progression without letting an observer write the source. Check a resting body, a pair of simultaneous collisions, a grazing miss and a reset. Compare the ordered event stream when one observer drops frames or is absent. Flag any consumer still reading planned times after the actual contact changes.

Study · [collision-orchestra](https://github.com/RezAIT00/agent-demos/tree/main/prompts/collision-orchestra)

## Trace a feedback loop through the next encounter

A successful streak can change both the player’s abilities and the rate at which new threats arrive. Sketch the return path through each shared variable. Decide whether a gain affects the current decision or the next one. A single action should never benefit from a threshold it has yet to earn unless that is the explicit scoring rule. Resolve simultaneous successes in a stable order or as a defined batch.

Hold pressure fixed, then hold player power fixed. Compare each run with both active near a threshold. Ask Encounter Director about unstable pacing and Progression Lab about unwanted incentives. Preserve the first differing tick for Replay & Verification Director.

## Use a field only where it earns a decision

Compare a moving body across a quiet reach, a fast cell and its reflected or mirrored counterpart. Define flow in a stable world frame, sample it at contact locations, and distinguish motion relative to the medium from world motion. Start with an authored bounded vector field when a one-way force suffices; use coupled simulation only when the player can create lasting feedback or the cheap model fails an agreed observation. The selected field, not a foam shader, is the source of gameplay forces.

[Optional cases](references/cases.md) · Can a delayed effect be reconstructed after a reversal or a seek?

## Can the picture run backward safely?

Sample the same instant directly, after a forward pass and after a reverse seek. A pure pose can agree without reconstructing integrator history. For a stateful system restore a checkpoint and replay inputs before comparing. Keep the live clock untouched.

<!-- generated: capabilities -->
## Focused guides

- [Multisensory Integration](../../multisensory-integration.md) — Contact, movement, sound and visual cues disagree about one physical cause or its lifetime.
- [Temporal Orchestration](../../temporal-orchestration.md) — Speed, replay or a pause changes unrelated world processes.
- [Animal Behaviour Director](../../animal-behaviour-director.md) — Individual reactions depend on senses, memory or motivation.
- [Collective Intelligence Director](../../collective-intelligence-director.md) — A local witness changes flock, colony or crowd behaviour.
- [Wildlife Behaviour & Social Ecology Director](../../wildlife-social-ecology-director.md) — A lasting bond or dependence changes an animal’s choice even with the same information.
- [Physiological Simulation](../../physiological-simulation.md) — Repeated short climbs exhaust a creature even after a long sheltered rest.
- [Structural Dynamics Director](../../structural-dynamics-director.md) — Similar impacts leave different support paths, warnings or delayed failures.
<!-- end: capabilities -->

## [Descent comparison](../../../../game-director/references/descent.md)

A surge in exhaustion during slow frames suggests a clock error. Compare equal simulated work before rebalancing recovery.
