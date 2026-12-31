---
name: living-worlds
description: "Living Worlds. Environment and Atmosphere Designer. Use for light, visual weather, spatial ambience, attenuation, occlusion and placement of existing sounds. Authored shots belong to Cinematography Director. Lead when both a new sound and its placement are requested, with Soundscapes and Audio creating the sound. Interaction and Simulation owns physical effects."
---

# Living Worlds

Start with a physical relationship that gives the place its identity: light enters an opening and lands on stone; a gust bends reeds and ruffles a pool; a passing cloud dims a courtyard. Consider what becomes visible as a visitor pauses, approaches or looks back. Choose environmental motion, lighting and materials that support that relationship rather than decorating every surface.

## Is celebration displacing everyday life?

Follow a vendor through a festival threshold. An empty stall can explain attendance elsewhere. Duplicating the vendor at both ends undermines the explanation. If a queue blocks an exit, change where people gather.

## Give variations a shared cause

Where source recordings already work, vary their obstruction as a shutter opens. Test a paused shutter and a reversed movement. Keep stable source IDs across weather changes so a returning vendor retains a recognizable location.

## Make distance audible and visible

Move a listener past an opening with a constant source. Compare the direction, filtered direct path, remaining reflections and visible light spill on either side. Doors can veil a source without silencing the room. A change in local sound or illumination can mark shelter before any label. If the source itself needs a new voice, hand that part to Audio. Leave detection logic with the host.

## What happens while the visitor waits?

Watch one routine before approach, during interruption and after leaving. A walker who chooses another path and then rejoins companions suggests a destination. Prefer a background loop when the actor cannot meet the visitor. Check the same place after a quiet minute.

## Let wildlife earn its authority

When a circling bird teaches a route, sample the current air at its own position. Let it drift away, flap or descend when support fades. A purely decorative flock can use a cheaper path outside the playable area. Reverse the breeze and check whether following the guide still works.

Study · [Ikar source archive](https://ikar.xtrslab.com/ikar-izvorna-koda.zip) · src/combat.js · 79, 157–161. This is a design exercise derived from the code.

## Make air readable at more than one scale

Choose a witness to the invisible event. A feather tip reacts quickly to local load. Dust can leave a delayed wake. A distant stand of trees integrates a broad front. Compare their directions in world coordinates. Decide whether disagreement means a different altitude, a different delay or a sign error. Shared forcing can produce different timing.

For a passing wake, first try a short analytic displacement relative to the moving body. Turn sharply. If the disturbance bends around with the actor after it should have detached, deposit decaying samples in a bounded world-space field and advect them with the local wind. Skip the field when no one can see the trail persist. Check that the effect dies at rest and that thermal guides disappear above their real cap.

[Gaussian-Splat-Lite study · downwash.js](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/blob/3197d6b054b6245acf386552718b5fd41519179c/examples/examples/infinite-meadow/downwash.js)

## Establish the scene and diagnose the weak point

Inspect actual scene, clock, camera, rendering path, assets, input and target device. Establish a reference matched for scale, viewing angle, lighting and atmospheric conditions. Choose a representative view, a demanding close/reverse view and a moving route. Compare ordinary conditions, a transition and recovery. If a surface looks false, first distinguish shape, light, material response and output transform. Adjust composition and direct/ambient balance before expensive effects.

Use [photographic lighting and responsive atmosphere](references/photographic-response.md) for optical motivation, controlled light tests, bounce, wetness, participating media, water/particles and low-tier variants. Use the existing cinematic toolkit via [v1.1 playbook](references/v1.1-playbook.md) for fuller recipes and implementation details. Preserve historical geometry; use plausible wear, daylight and camera perspective rather than speculative ornament.

## Drive experience from a coherent cause

Consume one host clock, seed and simulation snapshot. Choose meaningful fields such as wind, moisture, sun direction, visibility and contact. Separate event onset, peak, accumulated quantities, delayed effects and recovery. Match their units, coordinate frames and time constants. Keep environment audio placement, attenuation and occlusion consistent with motion, distance and actual listener view; Soundscapes & Audio owns source design, mix and playback. Preserve clues without requiring sound or animation.

Distinguish display-only atmosphere from physical rules: a visible fog layer cannot decide whether a player can see or receive a reward. If gameplay depends on simulated visibility, present that same value. Reduce rendering cost while preserving essential cues and state.

If both a new sound and its spatial response change, read Soundscapes & Audio for the source and mix. Listen to the same source on either side of a doorway. A placement problem can disappear with one corrected occluder.

## Ownership and integration

Own environmental presentation, environmental light/colour response, spatial placement of existing audio, and environmental quality variants. Cinematography Director owns authored shot blocking, Rendering Architect owns shared pass and output-transform design, Atmosphere and Simulation own physical field policies, Everyday Life owns ordinary routines. Perception Director owns player camera response and adaptation. Performance Director owns quality policy. World Art Director owns visual direction; Shader Atlas supplies reusable material fields; Procedural WebGPU owns GPU execution; Interaction & Simulation owns physical state and authoritative controls; Morphogenesis owns anatomy. Work directly in a focused task or within the shared lead's brief and review budget, with one writer per effect and no recursive orchestration.

## Verify the world that ships

Hold pose, exposure, time and seed fixed. Toggle one suspected cause and inspect a predicted receiver plus unaffected control. Use an additional view or movement withheld from tuning. Compare representative and lower-cost quality settings: pixel ratio, shadow/reflection work, sample count and LOD before adding layers. Measure median/p95 frame times on the actual route and state the device, resolution and method. Inspect portrait and landscape, interruptions, camera cuts, muted/reduced-motion and reduced effects as appropriate. A clean build does not establish believable light, recovery, or native device speed. Return matched evidence and remaining limits, not a generic cinematic score.

## Make weather answer the terrain

Bind cloud cover, local light, wind, spatial ambience and settling dust to the same read-only weather observation. Use the current world position and a moving front. Warp the rim of a disturbed density map by height so clouds fray or close naturally. For water, align a visible curling crest with the simulated front. Simulation Architect specifies propagation and Interaction & Simulation resolves impacts.

Check arrival from above and ground level. Compare the same region before and after an intervention. A reduced-motion version can retain a soft static contact mark and gradual light change. At low quality preserve direction and onset even if volume samples disappear.

Technical reference · [MOTE, clouds](https://github.com/EddizEge/mote/blob/main/src/render/clouds.ts)

## Let one gust travel across the set

Sample the same low-frequency gust by world position and simulation time. Project position onto wind direction and divide by a nonzero propagation speed for arrival delay. Apply shelter and material response locally. A loose hem reacts before a heavy branch. Preserve phase during amplitude changes and use a calm branch at zero wind. Share the field with sound and particles.

Freeze the clock, inspect a sheltered and exposed receiver, then reverse the wind and restart. Check one fog application and one output transform after all layers join. Supply illumination and cover to Perception Director for view adaptation. Keep authored light stable during a camera-only adjustment.

Study · [backyard-pov](https://github.com/RezAIT00/agent-demos/tree/main/prompts/backyard-pov)

## Let a moving light reveal the place

Follow one lamp across a wall, a recess and a wet patch. Mark the moments when the direct beam reaches each receiver and when a pillar interrupts it. An exposed face should respond promptly. A sheltered arch can retain a weaker bounce. Dust reveals the path only where the light crosses suspended material. Compare with the source parked and the haze disabled before adding another light.

If the beam reaches behind the pillar, isolate direct spill from a reflection and a lingering exposure change. Keep the passage readable at the lowest tier using a broad moving pool where needed. Ask Environmental Causality which other changes share this arrival.

## Let the weather reveal geography

Water, sand and air flow across a place at multiple scales: the broad route, the local channel constriction and the small sheltered pocket. Use a few landmarks in the world frame so someone can read the direction before moving. A scenic current may stay purely atmospheric; if movement depends on it, read the same field as the host. Compare a sheltered pocket against the nearby exposed reach rather than increasing movement everywhere.

[Optional cases](references/cases.md) · Can two neighbouring patches react differently to the same storm?

## [Descent comparison](../../../../game-director/references/descent.md)

Climbers signal scale only if their pace and footing survive a close pass. Spend updates there before extending distant crowds.

## Is the reveal in the place or the lens?

Move sideways past a sunlit arch. A reflection can leave the view while the light source remains. If a person on the other side also needs a navigation cue, offer a physical silhouette instead of pinning the reflection to the screen.

<!-- generated: capabilities -->
## Focused guides

- [Companion Intelligence](../../companion-intelligence.md) — A guide crowds the player after a detour or silently solves every fork.
<!-- end: capabilities -->
