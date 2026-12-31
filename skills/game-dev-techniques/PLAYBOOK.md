---
name: game-dev-techniques
description: "Interaction and Simulation. Gameplay Engineer, formerly Game Dev Techniques. Implement and diagnose input, physics, simulation, game rules, AI, social behavior, networking, accessible controls, saves and playback integration. For run comparisons use Replay & Verification Director. Own runtime state. Progression Lab decides rewards."
---

# Interaction & Simulation

What should happen when someone touches, moves, watches or chooses? Name the action and observable consequence before picking an engine feature. An experience may be a contemplative world, tactile instrument, exploration simulation or game with explicit stakes. Match its interaction to that promise; a witness may want a beautiful uninterrupted scene, while an explorer needs responsive controls and a recoverable state.

## Did grace spend the same press twice?

Record press, consumption, support loss and first landing by tick. A buffered jump and late grace can overlap. Let one input authorize one transition, then try cancellation, a held finger and the first legal re-press before widening either window.

## Can an easier strategy dominate?

Replay intentional play, a cheap rival strategy and an omission under the same initial conditions. For auto-run, compare one well-timed tap, continuous tapping and missing a jump. Log branch IDs and speed as well as distance. If the rival always wins at equal cost, inspect the incentive or timing rule. If players deliberately choose an easier accessible mode, compare inside that mode.

## Respect the boundary of an event

When boost, pause or playback changes unrelated behaviour, [distinguish movement from world time](references/speed-and-time.md). Keep costs separate by resource and mode. A pursuit debit, resting metabolism and mechanical work have different causes and units.

Publish a stable occurrence and host time once. Let each consumer derive its own envelope or state from that fact. On pause, restore or late load, reconstruct continuous effects from the current phase and suppress obsolete one-shots. Replaying a view must never advance the clock, duplicate a transaction or decide whether a player was seen.

## What should retry preserve?

Distinguish returning to a place, rerunning a trial and abandoning a session. Make each choice explicit when history affects success. Preserve earned equipment through all three where appropriate. Test a second retry during pause and after storage failure.

## Return control from a detour

Log capture, relative movement, accepted turn and displayed heading on a second resume. If input arrives and the pose changes on time, hand the remaining view lag to Perception. See `ui-ux-director` at `references/camera-control.md` for the comparison.

Sketch the entry and return for a paused tool. Opening from a menu should return there. Opening during movement must release transient steering, preserve intentional toggles and discard wall time spent away. Test holding an input through capture, losing focus and cancelling. A new input should work on the first resumed step.

Study · [Ikar source archive](https://ikar.xtrslab.com/ikar-izvorna-koda.zip) · src/snap.js · 10–16. This is a design exercise derived from the code.

## Choose the right authority for a hit

When a tap selects a visible seed, the most perceptually useful target may be the first opaque-enough patch under the pointer. A landing, shot or handhold promises repeatable contact. Ask whether the result must survive a camera cut. If it must, test against host geometry and persistent entity IDs. Translate a visual pick into a proposal, check intervening opaque geometry and confirm it at the current tick. Discard stale queries if a chunk, camera, target or run has changed.

For articulated input, distinguish the requested action from the effort the body can supply. A held climb can spend reserve, ride a thermal or descend. Check each outcome under the same command. Verify a canceled drag and an LOD swap at the instant of contact. The transaction must still be resolved exactly once, including with the cosmetic layer missing.

[Gaussian-Splat-Lite study · GaussianSplatRenderer.md](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/blob/3197d6b054b6245acf386552718b5fd41519179c/docs/GaussianSplatRenderer.md)

## Choose the mechanism by the failure that matters

Inspect actual engine/version, existing rules, input, state and target devices. Preserve engine and established conventions. Compare a few credible alternatives against the simplest adequate baseline; distinguish design risk, runtime cost and production risk. Pick a small discriminating test before a full system. Do not turn advice into a rebuild or a build into a plan. Escalate only material unresolved choices.

Measure the intended experience, not just throughput. In an embodied simulation distinguish command, resolved contact and resulting motion. A held throttle can spin wheels without moving the vehicle; a blocked footstep cannot create travel. Use one simulation authority and publish read-only observations with stable event identity, time, pose, material, impulse, slip and load when relevant. A particle count, shader or sound never decides game state.

## Implement a coherent interaction

Use [embodied interaction](references/embodied-interaction.md) for practical input arbitration, movement and camera handoff, physical feedback, first-action latency, social simulation and portable checks. Adapt target sizes and time constants to the measured device. Prefer native engine facilities or small authored solutions. Keep camera pose and input continuous across mode changes or intentionally cut. Reduce motion without changing the outcome; provide alternatives to precision gestures.

The [v1.1 playbook](references/v1.1-playbook.md) routes the full engine-neutral catalog and technique contracts for rules, animation, physics, networking, persistence, AI, rendering, accessibility and production. Read only the references needed for the request; do not load the catalog by default.

## Ownership and contracts

Own input, mechanics, simulation, NPCs, runtime bindings and persistence. Progression Lab decides rewards; Imminence owns story transitions; 3D Asset Studio authors geometry and rigs; World Art Director leads scene direction. Living Worlds consumes environmental observations and Soundscapes & Audio consumes events. Use one host clock, one state mutation path and one save transaction. Keep callbacks and presentation clocks out of gameplay authority. If contributing to mixed work, honor lead plan, boundaries and review budget, escalating a conflict with a concrete test instead of restarting orchestration.

For substantial work retain the mechanism, units/coordinate space, lifecycle, input/output contract, version/device assumptions, budget, failure path and accessibility. Do not install unnecessary tooling or infer permission to publish, spend or expose source.

## Verify the experienced result

Replay an identical sequence on the baseline and candidate, including a blocked or no-contact control. Vary the seed or route to assess transfer. Test first cold action and warm repeats; rapid release, input cancellation, pause/resume, interrupted save, remount and reduced effects where relevant. Treat device emulation as distinct from hardware. Separate code checked, tests run, integration observed, player experience and production readiness. If proof is unavailable, state precisely what remains unverified.

## Implement one cause with many observers

Translate Simulation Architect’s model into accepted inputs, one authoritative event and one update order. Validate before emitting. Resolve physical contact and awareness separately. Stagger NPC attention by distance and stable identity, arbitrate competing signals, protect critical jobs, and release temporary goals on expiry. A route invalidated by a terrain edit must be replanned within a budget.

Replay a cancelled cast, two overlaps and an edit during travel. Verify the affected receiver changes once, bystanders only react, and interrupted agents resume useful work. Compare save and restore with effects disabled. Distinguish restoring selected parts from replaying world history.

Technical reference · [MOTE, people](https://github.com/EddizEge/mote/blob/main/src/folk/people.ts)

## Distinguish an input request from its outcome

Consume jump edges once on the fixed clock. Store a bounded pending request separately from the grace period after a ledge. Decide precedence between climb, rebound and normal jump explicitly. Record a confirmed contact before discarding incoming velocity, with tick, surface, position and strength. Resolve overlapping step, roll and landing effects once per contact.

Test a press just inside and outside both windows, a held key, cancelled touch, fast retry and a long frame with multiple steps. Compare tick traces for muted and reduced-motion play. Emit the same action once even when the camera changes or a replay starts.

Study · [scrapgod](https://github.com/RezAIT00/agent-demos/tree/main/prompts/scrapgod)

## Transfer control without inheriting a command

A demonstration can become practice when its playback and live input feed the same command interface. Pick a handoff tick. Finish the recorded commands through that boundary, release their held inputs and consume the gesture used to join. Preserve the resolved world, pending cooldowns and in-progress actions unless the chosen mode explicitly resets them. Treat held sticks and buttons separately from new presses.

Hand off during a reload, in a turn and with a finger still touching the screen. Look for a second action or a stuck direction on the next tick. Ask Replay & Verification Director to compare state just before the branch. Keep practice out of ranked results when eligibility requires a fresh start.

## Make a contact transition explainable

If the landing feels late, [separate physical support from the feedback](references/physical-contact.md) before changing suspension or collision bounds.

Record which body contacted which obstacle and when. Compute relative contact velocity at the relevant support, separate accepted steering from actual movement, then resolve any state change once. A presentation hook may report a failure and suggest immediate restart, but it must not create the failure or duplicate a reward. Exercise a real hit, a near miss, contact repeated across ticks and restart while inputs remain held.

## Work with the UI/UX & Onboarding Director

For tutorial or navigation design, accept the interface owner's intended action, current binding, success predicate and recovery path. Keep the actual action/event, remapping, input release, pause, persistence and reward state authoritative in the host. Expose verified event and semantic state, never use a rendered prompt as authority. A local host-input fix does not require interface redesign.

## Procedural Route Director

Possible paths depend on momentum, clearance or moving obstacles. Consult the [decision guide](references/procedural-route-director.md) for alternatives and failure tests.

[Optional cases](references/cases.md) · Did a contact occur twice, or did two observers report it?

## Who owns a skipped contact?

Seek a captured landing repeatedly and count actual committed landings. The pose should reconstruct at any sample. A replay view must never feed the contact back into the live simulation. If the event itself is late, inspect the fixed step before the edit.

<!-- generated: capabilities -->
## Focused guides

- [Procedural Route Director](references/procedural-route-director.md) — Possible traversal paths depend on momentum, swept clearance, reserve, wind or moving obstacles.
- [Predator–Prey Director](references/predator-prey-director.md) — A pursuit needs a fair detection, interception and escape rule.
- [Tutorial Runtime](references/tutorial-runtime.md) — Progress must survive interruption without accepting stale or assisted results as transfer.
- [Physical Object Lifecycle Director](references/physical-object-lifecycle-director.md) — A prop can detach, be caught, change hands, be reused or survive a streamed reload.
<!-- end: capabilities -->

## [Descent comparison](../game-director/references/descent.md)

If a glancing hit feels like a head-on crash, separate normal approach speed from total speed before changing damage.
