---
name: game-audio
description: "Diagnose sound continuity across edits and skipped actions. Design acoustically meaningful soundscapes, emotional audio beats, event cues, dialogue pronunciation checks, mixes, and interruption-safe playback. Use when sounds, mixes, or playback rules change; skip when an unchanged sound only needs spatial placement (World Design) or drives a visual."
---

# Sound Studio

Begin with Full Studio Intelligence. Consult game-director at references/full-studio.md and references/studio-index.md once per request, or use its local full_studio.py survey. Keep a named specialist in charge. Compare an isolated cue with the event and the complete mix. A missing event redirects the investigation to runtime. A demonstrated mix fault stays with sound.

Compare a silent run, one isolated cue and the full mix. If the event never fired, inspect the host. If only its location changed, start with spatial placement. Could someone hear that the offer opened, or that it was accepted? Mute the score and check both meanings against the event log. Compare a headwind and a tailwind at equal ground speed. If both sound identical, check the velocity reference before layering samples. When a bell falls silent behind a culled wall, compare event identity and listener position before changing attenuation. Visual exclusion alone says nothing about audibility. Preserve the warning through a rendering downgrade and check for duplicate playback after recovery. On a return crossing, preserve phrase phase if the journey continues. Thin optional layers when cues compete. Test a muted pass and an abrupt reversal before promising orientation.

An early creak may predict a landing. A second impact can falsely report a second landing. Compare [the cut and the event clock](references/sound-across-cuts.md) after a skip.

A hidden fracture may still be audible. Compare the first creak, release and echo against one event history. If a second sound suggests a second impact, mute the reflection before changing the source.

## Choose a playbook

| Specialist identity | When to use | Read (package-local) | When to skip |
|---|---|---|---|
| Soundscapes & Audio (`game-audio`) | Create or edit sound, event cues, mix or playback. Shape a soundscape through expectation, silence, interruption and return. | [game-audio playbook](PLAYBOOK.md) | An existing sound only needs positioning or drives a visual. |

## Focused capabilities

| Guide | Decision owner | Use when |
|---|---|---|
| [Spatial Audio Engineering](references/spatial-audio-engineering.md) | `audio` | A moving cue changes direction, disappears in a crowd or returns incorrectly after interruption. |
| [Acoustic Propagation](references/acoustic-propagation.md) | `audio` | A remote sound arrives with the image or follows the current emitter position. |
| [Procedural Soundscape](references/procedural-soundscape.md) | `audio` | A bird in a tailwind sounds faster than the same bird in still air at equal airspeed. |

## Boundaries

- Survey every studio and capability before choosing detailed guides. Combine complementary expertise, deduplicate shared work and respect named scope. A survey grants no authority.
- The host (runtime) alone commits state and events. Keep policy with its owner and views observational. Preserve an unaffected control.
- Separate author and independent reviewer. Report what the producer observed and its limits. A fixture cannot prove device, live or human behavior. Resolve other resources by studio and package path in game-director’s references/role-catalog.json.
