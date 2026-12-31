---
name: perception-director
description: "Sensory Realism. Coordinate body, sightlines and sensory recovery without changing the rules. Perception Director. Use for player camera framing, responsive first or third person views, gaze, head motion, speed, impact, occlusion, eye adaptation, motion comfort and accessible presentation. Keep steering, collision and rewards with their host owners."
---

# Perception Director

Start with a decision the visitor needs to see in time. For a rooftop jump, the player needs to see the launch edge before committing and the landing through the apex. For an exhibit they may need to read an inscription after turning from a sunlit court. Define one protected cue, one moment and one motion a viewer should never have to endure.

## When did a warning become usable?

Measure the interval from the first unobscured, distinguishable cue to the last safe turn. If the player is already committed, earlier contrast may help. If the response was timely and rejected, inspect input instead.

## Measure the time that reaches the eye

Use the [camera control comparison](../../camera-control.md) when steering stops or lags after a menu, reversal or cut. Only take over if the accepted turn reaches the host on time and the player owns the view.

A simulated warning can occur before a streamed object or a stable camera view. Hold input fixed and compare first usable silhouette, camera recovery and commitment time. A wrong turn that disappears in the stable view calls for camera work before a physics change.

## Treat the eye as part of the scene

Use [Sensory Realism](references/sensory-realism.md) when an action feels detached from what the player sees. Trace what is fixed to the world, what moves with the body and what belongs to vision. Check an approach, a turn away and the first useful frame after exposure. An unobstructed grip or horizon can carry more physical weight than shake. Keep recovery readable with motion and flashes reduced.

## Is speed legible without discomfort?

Hold speed fixed and compare two eye heights with a stable horizon. Retain near-ground references when reducing motion. If a lower view hides the braking point, recover the sightline or move the cue. Ask for a predicted stop before adding shake.

## Choose the frame of reference

During a crosswind landing the body points one way and the path another. Frame the landing point while keeping yaw readable on the subject. For a tracking shot, let Cinematography Director own only the temporary camera. Test the return under full bank and reduced motion. Screen direction should never feed a steering correction by itself.

Study · [Ikar source archive](https://ikar.xtrslab.com/ikar-izvorna-koda.zip) · src/main.js · 216–219. This is a design exercise derived from the code.

## Let motion remain visible against a steady reference

If a climbing animal feels weightless, lock the horizon and track shoulder, tip and ground through one beat. Compare with the chase view. Exact tracking may erase a loaded stroke. A second oscillator may double it. Preserve the readable relative displacement first, then choose how much slower body motion the lens follows. A close bird needs wing clearance. At long range the same adjustment may obscure the route.

Separate heading, elevation and boom response only when their jobs differ. A restrained turn lead can reveal the exit, yet pointing ahead too soon can hide the inside handhold. Test left and right banks across angle wrap, reverse sharply, resume after a cut and repeat in portrait. If detail appears late only on a particular backend, compare a wider visibility margin before slowing input.

[Gaussian-Splat-Lite study · view.js](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/blob/3197d6b054b6245acf386552718b5fd41519179c/examples/examples/infinite-meadow/view.js)

## Establish the view contract

Inspect projection, lens axis, scale, coordinate system, player input, authored camera path, collision support, frame timing, UI and available device settings. Record the baseline in the actual aspect ratios. Keep aim, movement, interaction rays and authoritative physics with the host. Living Worlds owns scene illumination, weather and scripted blocking. Own the final player view and its optional response. Let a single stage apply each change. A change to lens or reticle needs a projection and selection check.

* **Third person.** Project the actor silhouette and the destination into the safe area. Adjust the boom, shoulder or elevation to separate them while preserving direct look. Sweep the actual offset camera path including near-plane clearance. Retract immediately if blocked, ease out after clearance. Inspect turns near corners, the shortest boom, self clipping and changing aspect.
* **First person.** Preserve direct rotation. In authored film a gaze cue can lead the head. In interactive play, leave gaze under user control. Start with no forced roll, blur or blinks. If useful, derive a subtle lateral cycle per grounded stride and two vertical contacts. Fade on leaving the ground. Avoid double motion from a rig and a procedural layer. Keep the hand or body exclusion policy specific to this project.
* **Static and spatial experiences.** Hold the horizon at rest. A seated, reduced-motion or head-tracked viewer needs stable geometry and the same cues without forced movement. On headsets use tracked pose directly. Never synthesize head bob in the tracking transform.

## Convert events into response

1. Sample the resolved host pose. Use its time, previous pose and confirmed contact, including position, impact and identity. For a jump, reject prediction-only effects. A rebound can have contact audio without a second camera kick.
2. Compose each bounded response once. An exponential approach uses `1 − exp(−dt/τ)` with seconds. For a single dip use `a u exp(1−u)` where u is event age divided by time to peak. Cap displacement in scene units. Evaluate by event age across dropped frames. Restore a settled view on retry, teleport, lens switch, seek or invalid history.
3. If exposure is the issue, start with a scene light or cover probe. Smooth a bounded log-luminance target with separate bright and dark time constants, excluding HUD and flashes. Keep one output transform. Test repeated door crossings and a steady threshold for pumping. Avoid full-frame readback on phones.
4. Honor system preference and offer a stable alternative where useful. Remove decorative sway, zoom, impact shake and motion-dependent information. Keep steering sensitivity, clearance and essential visual feedback identical.

## Prove the result

Capture approach, decision, peak, contact and recovery at the same simulation ticks. Repeat at low detail, reduced motion, reversed heading, idle and after reset. Compare host state with the effect disabled. Verify a near miss, frame hitch, resume and fast input reversal. Report the settings, measured bounds, remaining untested devices and any tradeoff. Hand the actual capture to Visual Critic. For an optional dependency-free numerical example run `node scripts/response.mjs` with `--test`.

Sources · [Backyard POV](https://github.com/RezAIT00/agent-demos/tree/main/prompts/backyard-pov) · [SCRAPGOD](https://github.com/RezAIT00/agent-demos/tree/main/prompts/scrapgod) · [Never Breaks Stride](https://github.com/RezAIT00/agent-demos/tree/main/prompts/never-breaks-stride)

## Reserve a clear interval for the next decision

Watch what occupies the player’s view just after a successful action. A bright impact, a rising hand and a score banner can each read well alone while jointly hiding the next opening. Run the quickest legal follow-up with those layers isolated, then combined. Protect the region the player needs to see until the last useful response. Allow longer celebration once movement or danger has actually paused.

On a narrow screen, try consolidating repeated awards outside that region while preserving immediate confirmation at the point of action. Check portrait, larger text and reduced motion. If even the clean view offers no response time, bring the interval to Encounter Director.

## Keep a route visible from a moving body

A low vehicle-relative view communicates momentum through banks and other fixed world landmarks. Reserve enough forward view to read the next bend, crossing or safe eddy; use bounded lag, short impulses and a stable horizon option. Compare the same approach with camera motion and lens droplets isolated. If suppressing either makes the line legible without changing the vehicle, repair presentation rather than slowing physics.

## Play Camera Director

When continuous play framing hides the next opening, detaches from the body, or creates horizon discomfort, consult [Play Camera Director](../../gameplay-camera.md) for framing, reversal and handoff tests.

[Optional cases](references/cases.md) · Did the view hide the exit, or did the target change size?

## What ends a look ahead?

Bank toward a tower and turn away just before it fills the frame. Compare a target hold with immediate release. If the opening is lost with both policies, inspect the uncropped view. A lock requested by the player has a different exit condition from ambient curiosity.

<!-- generated: capabilities -->
## Focused guides

- [Play Camera Director](../../gameplay-camera.md) — Continuous gameplay framing hides the next opening, causes horizon discomfort or detaches from the body.
- [Scale & Perspective Director](../../scale-perspective-director.md) — Body size changes what terrain or danger can be read.
- [Perceptual Identity and Continuity](../../perceptual-identity-and-continuity.md) — Players lose track of a familiar companion after its silhouette changes.
- [Attention & Gaze Director](../../attention-and-gaze-director.md) — A player can steer on time but the view anticipates the wrong opening or keeps looking after a reversal.
<!-- end: capabilities -->

## [Descent comparison](../../../../game-director/references/descent.md)

Test the first safe turn with haze and reduced motion together. A warning carried solely by shake disappears.
