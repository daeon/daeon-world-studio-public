# Cinematic Experience Studio

A rider follows a ribbon of water into a dark mill. When the wheel starts, will the far door open? A held shot of the moving axle may explain the connection. In a race, that same pause may hide the one safe landing. Ask what the player should predict, when the last useful choice occurs and what changes if they walk away.

This is a way to coordinate existing studios through World Architect. A request by name alone starts triage. Choose a narrower decision once the first failing observation is known. The host owns actions, clocks and commitments. Presentation can interpret them. It cannot make the door open.

## Find the first broken expectation

| Observation | Start here | Evidence that changes the diagnosis |
|---|---|---|
| Each shot reads but the cause disappears in the edit | [Procedural Film Director](../../rendering-architect/references/procedural-film-director.md) | The cause never fired on the alternate path. Inspect host rules. |
| The view pulls toward the wrong route | [Attention & Gaze Director](../../ui-ux-director/references/attention-and-gaze-director.md) | The input was rejected before framing changed. |
| The route jumps during a cut or warp | [Motion Design Director](../../rendering-architect/references/motion-design-director.md) | A missing tile in the clean pass points to residency. |
| A carried object slips while the driver changes | [Physical Performance Director](../../game-dev-techniques/references/physical-performance-director.md) | A static grip also fails. Reopen rig scale or mount placement. |
| Heat bends a nearby wing | [Optical Simulation Director](../../rendering-architect/references/optical-simulation-director.md) | The source frame is already distorted. |
| A cue points through the wall | [Spatial Information Director](../../ui-ux-director/references/spatial-information-director.md) | The target itself is stale. Check selection and identity. |
| A replacement beam inherits an impossible crack | [Material History Director](../../3d-asset-director/references/material-history-director.md) | Only the finish slides. Inspect Shader Atlas. |
| Motion closes a letter or makes a distant weave pulse | [Procedural Graphics Director](../../rendering-architect/references/procedural-graphics-director.md) | The current frame is clean until history is blended. |

In a package reader, use the destination studio in each link and the path beginning at its references directory. Start with one guide. Require the guide receipt for each capability actually selected.

## Decide whether to direct

**Before the choice.** On Damavand a gap in the cloud could hint at the saddle. Lock weather, steering and the ending. Compare a silent uncut approach with a short look toward the gap. A more spectacular skyline has little value when the exit becomes unreadable. Ask a new observer to point to the exit before the turn, then check late corrections in play.

**During the choice.** Give gaze back at the first contrary input. Show the same point of interest to a person arriving from behind. If an interruption leaves a guide gesturing toward empty space, expire that invitation. A visible consequence can stay. Check [alternate approaches](../../world-director/references/alternate-approaches.md) before widening the lens.

**After the choice.** In Yazd, a lifted awning may show that a courier kept a promise. The sound of its pulley belongs to that event. A bell heard on a later visit may belong to the neighbourhood clock. Compare a silent replay, an audio-only pass and the complete scene. Check [sound across cuts](../../game-audio/references/sound-across-cuts.md) if the two clocks disagree. If the uncut version already explains the change, keep it.

## A small production exercise

From the game-director package, try these independently.

```sh
python3 -B scripts/studio_route.py "Cinematic Experience Studio" --explain
python3 -B scripts/studio_route.py attention-and-gaze-director spatial-information-director --explain
python3 -B scripts/plan.py --brief references/cinematic-brief.json
```

The [example brief](cinematic-brief.json) separates the prediction, the choice and recovery. Its checks begin unverified. Substitute real state fields and identify the person or instrument responsible for each observation. For an authored export, record shot IDs, local frames, cut order, sound offsets and every skip destination. For play, record host events, first visible frames, input acceptance and the uncut comparison. Avoid imposing the edit clock on simulation.

Use the [Cinematic Lab](../../visual-critic/references/playbooks/replay-verification-director/references/cinematic-lab.md) to challenge one explanation. Report the first difference and an alternative that won under a changed condition. Keep the [evidence scopes](strict-evidence.md) separate.

Study credit goes to Meng To’s [Procedural Film collection](https://github.com/MengTo/Skills/tree/e822e1e038c94172ed35ecf986c81249795bb7a8/agent-skills/procedural-film). Its eight film topics and title study prompted these original interactive comparisons. The examples, lab and artwork here are independent of the films and their assets.
