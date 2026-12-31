---
name: game-audio
description: "Acoustic Storytelling. Shape a soundscape through expectation, silence, interruption and return. Soundscapes and Audio. Formerly Game Audio Designer. Compose emotional soundscapes, meaningful effects, procedural or recorded sources, original music, voice, contact cues, mix and playback. For placement or occlusion of an existing source use Living Worlds. For a new source with placement, contribute audio to Living Worlds."
license: MIT
---

# Soundscapes & Audio

Start with what the listener should notice without seeing a screen. A friction sound explains contact; a distant echo reveals space; music frames a moment. Decide whether the sound is continuous, an event, a resonating tail or deliberately absent. Do not decorate every action.

## Did the sound promise a settlement?

Give an offered job and a banked payment distinct attacks. Cancel midway, resume twice and listen for a false receipt. If music masks one attack, create a brief gap or move its register. Keep the same information available silently.

## Let a sound change what someone expects

For [Acoustic Storytelling](references/acoustic-storytelling.md), sketch what remains audible before, during and after the moment. Give listeners a familiar baseline, a meaningful departure and a way to verify it. Test the idea with one competing sound removed. Protect the cue that permits action even when the score or an optional line would be more dramatic. Preserve its meaning in mono and through an independent accessible cue.

## What can a listener diagnose?

At matched speed, compare open ground, compacted ground and flight. Let contact govern tread texture while wind continues across takeoff. If the transition is inaudible, reduce masking first. Mute the bus and verify that physical outcomes stay identical.

## Separate motion through air from motion over ground

Compare the same indicated speed in a tailwind and a headwind. Let aerodynamic noise follow relative airflow and let passing objects follow world motion. If the listener enters a cabin, change filtering before changing the source. With sound muted, confirm that a second cue still conveys a consequential change in lift.

Study · [Ikar source archive](https://ikar.xtrslab.com/ikar-izvorna-koda.zip) · src/audio.js · 45. This is a design exercise derived from the code.

## Decide which part of the gesture makes sound

A button press can begin a silent glide. A strong downstroke moves air even while a banking bird loses height. Ask which physical action the listener should infer. For a feather rush, follow the loaded interval and its strength. For a soaring tone, sample usable lift over time. For a UI confirmation, acknowledge input immediately. Separating these prevents a strong updraft from sounding like frantic effort.

When the host exposes continuous phase, detect a crossing between ticks, including wrap. Handle a missed frame without replaying an entire queue. On a seek, mute or relaunch, rebase the previous sample. Compare the same bank with an empty reserve, a real stroke, and a silent visual layer. If effort is audible after it stops, inspect the source event before retuning the release.

[Gaussian-Splat-Lite study · stroke.js](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/blob/3197d6b054b6245acf386552718b5fd41519179c/examples/examples/infinite-meadow/stroke.js)

## Choose the source by audible consequence

- Use local procedural synthesis when actual motion, impact, wind or pressure should continuously shape the sound. It does not require a network or paid generator.
- Use recorded or generated assets when recognizability, speech, expressive composition or organic texture matters. Prefer a hybrid when a recording supplies character and synthesis supplies continuous response. Verify rights, use consented voices, and keep offline alternatives when applicable.
- For requested ElevenLabs generation, use the connected hosted MCP and its OAuth, not an improvised local endpoint or credentials. Observe generation allowances and approval requirements; create only the needed candidates. Design-only work stays generation-free. Read the provider and delivery procedures in [v1.1 playbook](references/v1.1-playbook.md).
- For music-reactive visuals route the visual interpretation to Living Worlds or Shader Atlas; do not invent a physical source or regenerate music.

## Is the defect in the asset or in playback?

When a repeated cue changes on identical replays, compare the selected waveform and onset. If only mute fails, follow the output path to the master. For a warning, check locale and the first actionable word before commissioning another take. Keep Persian on a supported voice path with fluent review. For a score transition, compare the same decoded boundary in isolation and after a sudden reversal. A clean isolated exit points to the playback schedule.

Use the [audio tools and listening comparisons](references/audio-tools.md) when a small reproducible effect bank, a dialogue timing and pronunciation check or a measured loop and exit controller resolves that question. Use existing host facilities when they already cover it.

## Ground the sound in the scene

Follow excitation, material resonance, propagation and listener. Consume the host's resolved contacts, travel and velocities rather than input commands. Reuse one event ID/time/position/material/strength across audio and visual feedback. When motion stops against a wall, footsteps stop but a motor or resonating tail may persist. Distinguish an impact from load-dependent friction. Let a nearby opening alter apparent direction and timbre rather than simply making all sources behind walls quieter.

Choose audible layers by their purpose: steady context, meaningful variations, recognizable actions and rare events. A quiet instrument might need only one clear sound. Set headroom and concurrency against the actual mix. A muted or unavailable sound may not block access or progress.

## Implement through the host

Use [procedural acoustics](references/procedural-acoustics.md) for reusable physical synthesis, soundscape controllers, spatial approximations and offline synchronization. Match the deployed engine and version. Map game time to the audio clock; re-anchor at pause, resume and seek. Browser permission to play is different from the preferred mute state. Keep common output protection, avoid duplicate unlock, and release only owned resources.

## Ownership and evidence

Soundscapes & Audio owns sonic identity, cues, assets, variations, mix and playback rules. Interaction & Simulation owns state, contact and runtime event production; Living Worlds owns ambient placement and scene response; Imminence owns cue meaning. Lead focused work or inherit the one shared brief and review budget. Return cue map, integration interface, generated files if requested, and concrete observations to the current lead on mixed work. Do not write game state or restart orchestration.

Compare quiet and dense use, motion versus blocked motion, onset and release, listener movement and mute. Listen at the intended output level; inspect actual peaks, activation failure, teardown/remount and clock continuity when relevant. Separate proposed, generated, heard and verified in-game. A static test cannot certify sound quality.

## Listen to the changed world

Sample the existing environment around the listener at a bounded cadence. Bin nearby flows, canopy and settlements by direction and range, smooth transitions, and merge weak sources into a bed. Prefer CPU observations when already present. If only GPU fields exist, batch a sparse asynchronous probe and retain the last valid reading. Use Living Worlds for orientation and occlusion. Map energy to synthesis or samples without coupling the mix to particle counts.

Pan past a stream, divert it, then mute and resume. Check that the sound follows the new source and ends when it dries. Cap simultaneous voices, cache reusable buffers and release nodes on cancellation. Never schedule missed one-shots on resume.

Technical reference · [MOTE, ears](https://github.com/EddizEge/mote/blob/main/src/audio/ears.ts)

## Make sound follow the resolved contact

Map simulation timestamps to the audio clock at resume. Schedule each accepted collision once. Choose timbre from surface class, gain from a bounded impact curve and variation from event identity. Merge same-foot scuffs inside the landing transient while retaining distinct actors. Use a limited voice pool and choose an explicit late-event policy.

Rotate an existing source relative to the listener and share door openness or wind with its spatial owner. Check weak and hard hits, opposite headings, a partly opened door and mute followed by resume. Compare audible onset to contact and listen for clicks, masking and repeated hits. Signal measurements alone cannot establish how the mix sounds.

Study · [collision-orchestra](https://github.com/RezAIT00/agent-demos/tree/main/prompts/collision-orchestra)

## Protect the sound that changes the next move

During a loud arrival, decide which offscreen event still gives the player time to respond. A quiet latch behind the listener can matter more than a shout directly ahead. Compare the same interval with speech, machinery and room returns soloed, then together. If the first consonant or transient disappears, try delaying a repeated call or briefly easing the competing frequency band before raising the entire cue. Preserve the arrival’s apparent weight.

Rotate the listener and check a phone speaker as well as headphones. Where direction collapses in mono, use an independently legible visual cue. In a listening exhibit the mechanical tail may itself be the subject. Protect that instead.

## Let a transition in the medium become audible

Use the broad rush, local agitation at obstacles, hull contact and the brief decay of spray as distinguishable signals. A sound should grow or arrive according to the underlying cause, not the camera shake. When a cue affects the next decision, test it against the full mix on a small speaker and offer an independent visual cue. Do not invent evidence of a reference game's mix from a muted recording.

[Optional cases](references/cases.md) · Was a distant warning delayed in transit or lost during playback?

## Can a skipped action sound complete twice?

Compare a slow edit and a direct jump across the same gate event. An anticipatory strain can yield to silence. A committed warning needs an audible route if the shot ends. Test [sound across cuts](references/sound-across-cuts.md) against event identity.

<!-- generated: capabilities -->
## Focused guides

- [Spatial Audio Engineering](references/spatial-audio-engineering.md) — A moving cue changes direction, disappears in a crowd or returns incorrectly after interruption.
- [Acoustic Propagation](references/acoustic-propagation.md) — A remote sound arrives with the image or follows the current emitter position.
- [Procedural Soundscape](references/procedural-soundscape.md) — A bird in a tailwind sounds faster than the same bird in still air at equal airspeed.
<!-- end: capabilities -->

## [Descent comparison](../game-director/references/descent.md)

Compare a headwind and a tailwind at equal ground speed. If both sound identical, check the velocity reference before layering samples.
