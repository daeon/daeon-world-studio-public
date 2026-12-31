---
name: motion-biomechanics-director
description: "Motion & Biomechanics Director. Diagnose and design articulated motion, gait, grip, weight transfer, powered flight, feather response and phase-dependent forces. Use when a body looks weightless, slides or moves against its effort. Coordinate with host physics and rig owners. Camera response belongs to Perception Director."
---

# Motion & Biomechanics Director

Watch one action in silhouette with the camera locked. Where does the weight go? Which part takes load first, what trails, and what visibly recovers? Establish the intended character of the motion. A stylized leap may need a longer hold. A simulator needs an explanation for a change in momentum. Keep expressive timing when it serves the brief.

## What should settle after a sharp reversal?

Compare torso, planted foot and loose cloth on a backward dash. Let the hem carry momentum while the planted foot respects contact. If the feet slide with cloth hidden, address root displacement before adding springs.

## Separate binding from effort

A missing wrist calls for a hierarchy repair. A flank that moves only after transfer calls for a one-sided fold on reimport and inspection of nearby skin weights. When both are sound, compare the loaded stroke and soaring phase at matched airspeed. Preserve the flight model during a binding repair.

## Test effort against the ground

Watch a single footfall, a hand settling on a rail or a tire taking weight. Locate preparation, genuine support and unloading on the same timeline as the contact cue. Preserve the small follow-through after release. A silent aborted step should stay aborted, even when an animation would normally finish. Check slow motion and normal speed from a second angle.

## Where is the effort transmitted?

Mark the instant of contact, peak load and release on a push. Check hand or foot slip against the moving surface, including a missed push. Preserve contact before adding shoulder motion. For a distant rider the shift of mass may communicate enough.

## Distinguish effort from gained height

At matched airspeed compare a rising current, a powered climb and a pull-up. Similar paths can have different wing loads and energy costs. Drive muscle animation from actual work and posture from the relative flow. Remove lift in a repeat run and inspect descent, fatigue and contact timing before increasing the animation amplitude.

Study · [Ikar source archive](https://ikar.xtrslab.com/ikar-izvorna-koda.zip) · src/physics.js · 33–42. This is a design exercise derived from the code.

## Diagnose before changing the rig

| Symptom | Discriminating observation | First intervention |
| --- | --- | --- |
| Powerful flaps feel disconnected | Disable muscle work with identical input, initial speed and air. Compare height **and** speed | If outcomes match, find the missing coupling. If they differ, inspect wrist lag, silhouette, audio and camera before adding force |
| A runner slides | Track planted toe in world space relative to the moving support through stance | If root displacement is wrong, correct travel timing. If just one foot slips, adjust contact constraints and release them at toe-off |
| A creature looks rigid while turning | Compare mirrored turns at the same speed and a straight control | Vary inner and outer reach with actual load and stabilize gaze. A baked asymmetry that persists through reversal is a separate issue |
| Motion looks busy only in chase view | Compare a fixed camera, the player camera and reduced motion | Resolve duplicate bob or phase cancellation with Perception Director. Keep body and controls intact |

A plausible pose cannot establish that the force worked. A correct trajectory cannot establish that a player felt it. Choose a control for the claim that remains in doubt.

## Build a movement that can interrupt itself

1. Identify supports, axes, neutral pose, joint limits, mass path and the smallest set of poses that explain the action. Prefer a few legible transitions over more bones. 3D Asset Studio owns the exported rig. Morphogenesis can supply a growth or shape rule.
2. Separate intent, accepted effort, loaded interval, release and recovery. Define phase in cycles and time in seconds. Use the host clock. Let fold, dive, loss of contact or exhaustion interrupt an action deliberately. Repeated taps must not reset phase to the strongest instant or mint energy.
3. Specify the phase-to-force curve, range of motion and response of compliant parts. Simulation Architect checks units, sources and bounds. Interaction & Simulation applies the change once. A movement can be entirely presentational when the path is scripted. Name that choice. Keep rendering, skinning, sound and wake as readers.
4. Couple distal delay and flex to loading. On a downstroke the shoulder can lead, the hand can trail and primary tips can yield. Fold on recovery and relax into a wide glide. Bank trim should reverse with the turn. Adapt amplitude and tempo to scale, species and style. Avoid copying a gull's beat rate onto an eagle.
5. Allow the smallest motion that communicates the change. Reduce secondary oscillation first on phones. Reset previous pose and contacts on teleport or rest. For a moving floor, rebase to its current transform. For sustained soaring, distinguish energy supplied by air from muscle effort and a dive's stored speed.

## Decide from a matched control

Replay entry, peak effort, transition, failed action and recovery with the same initial state. Interrupt at two different phases. Assess drift, clipping, support error, energy source and the visible envelope at actual framing. Disabling the cosmetic layer must preserve the simulation. Removing an intended physical cause must change the relevant observable under conditions where that cause can act. A saturated cap or useful tailwind can hide a valid effect.

Use [the contact and flight notes](references/controls.md) and [paired trace check](scripts/paired.py) as needed. If only drawings are available, state what they establish. Report the smallest change that held up, the rejected explanation, and which load, posture or device might still invalidate it.

Study · [Infinite Meadow flight, stroke and wing modules](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/tree/3197d6b054b6245acf386552718b5fd41519179c/examples/examples/infinite-meadow)

## Track the hand and the object together

In first person a floating object can look like a bad arm animation. Scrub a reference through approach, grip, load, release and recovery. At each transition identify what drives the movement. The hand can seek a handle freely until contact. Once the hand pulls, the hinge constrains the path and the elbow must accommodate it. After release the handle may spring back while the fingers continue away.

Track a fingertip and a mark on the handle in the same coordinates. If they separate under load, repair timing or constraints. If the pair stays locked but the view jolts twice, isolate camera response before adding arm damping.

## Load the support before releasing it

On moving support, choose a contact frame for each hand, foot, seat or paddle. Distinguish accepted effort, actual entry into a medium, loaded motion, exit and recovery. An animated paddle above the surface may sell anticipation but should not add measured thrust. A loss of grip or contact ends that load, and a stable body need not mimic every camera oscillation. Compare zero medium resistance and real loading under the same command before claiming effort drives motion.

[Optional cases](references/cases.md) · When did a foot accept weight or a hand release its load?

## [Descent comparison](../../../../game-director/references/descent.md)

Compare body motion with locked gaze. A loose wrist may need inertia while the horizon needs none.

## Which joint can give way?

During a supported handoff compare the loaded pad before and after the wrist turns. If the first contact stays fixed, adjust the second through available articulation. If the object moves at the switch, inspect parent transforms before finger timing.

<!-- generated: capabilities -->
## Focused guides

- [Physical Performance Director](../../physical-performance-director.md) — A limb, tool or carried object slips at the instant weight or ownership changes.
<!-- end: capabilities -->
