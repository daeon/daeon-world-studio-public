# Game Audio Designer prompt recipes

These are production briefs for the ElevenLabs hosted MCP. They are starting points, not claims that a generated result has been auditioned or approved.

## Audio bible — darkly comic dungeon management

- **Perspective:** close, tactile, mostly dry gameplay SFX; ambience wider and quieter.
- **Tone:** sinister but playful; grotesque without horror-film excess.
- **Material vocabulary:** earth, stone, old iron, heavy coins, leather, wood, restrained magic.
- **Dynamics:** frequent actions restrained; rare events may be larger.
- **Mix space:** leave room for creature barks and narrator lines.
- **Avoid:** trailer braams, giant sub drops on routine actions, glossy fantasy sparkle, constant choir, baked-in dialogue, excessive reverb.

## Starter asset set

| Name | Kind | Suggested duration | Brief | Acceptance check |
|---|---|---:|---|---|
| `pick_dirt` | SFX | ~0.7 s | One iron pick striking compact dry earth, close and dry, weighty midrange thunk, brief granular debris, fast attack, short natural tail, readable during repeated mining, no music or speech. | Clear transient; not tiring after repeated play; no cinematic boom. |
| `claim_tile` | SFX | ~0.6 s | Brief satisfying magical ownership pulse, low earthy pop with restrained warm shimmer, slightly mischievous, fast and readable, no fanfare or speech. | Distinct from mining; rewarding at high repetition; tail does not smear subsequent claims. |
| `gold_drop` | SFX | ~0.7 s | A few heavy gold coins tumbling onto a small pile, crisp metallic clinks with believable weight, close dry perspective, no exaggerated sparkle or music. | Reads as valuable/heavy without slot-machine brightness. |
| `imp_grumble` | SFX/creature vocal | ~1.2 s | Small imaginary dungeon creature gives one disgruntled nasal grumble and tiny snort, mischievous rather than frightening, no intelligible words, no music. | Characterful but short enough for repeated worker feedback. |
| `dungeon_room` | ambience/loop | ~15–30 s | Quiet underground stone chamber, faint air movement, sparse distant water drops, occasional very soft chain movement, steady low-level ambience, no distinct beginning/end, no music. | Low repetition signature; no loud one-off event; seam checked in engine. |
| `dungeon_score` | music | ~30–60 s | Original instrumental darkly playful dungeon-management underscore; low strings, bass clarinet, muted percussion, restrained dynamics, sparse arrangement, curious menace rather than epic battle, no vocals, leave room for frequent SFX and narrator. | Supports management play without dominating; no vocals; density leaves mix space. |
| `narrator_unionized` | voice | sentence length | “Your imps have unionized. Again.” Dry, sardonic, controlled delivery; mild contempt and weary amusement rather than shouting. | Words fully intelligible; timing lands the final “Again.” as the joke. |

## Prompt templates

### Repeated one-shot

> [single action/source], [material], [close/medium/distant perspective], [weight/texture], fast readable transient, [short tail], designed for frequent repetition in gameplay, no music, no speech, no oversized cinematic impact.

### Rare impact/reward

> [event], larger and more satisfying than routine gameplay sounds, [material/pitch character], clear attack, controlled low end, [tail], celebratory/sinister tone as appropriate, still leaves room for voice and music.

### Ambience loop

> Continuous [environment], stable background texture, sparse low-salience details, no unique foreground event, no obvious intro/outro, designed for looping under gameplay, no music or intelligible speech.

### Management/exploration music

> Original instrumental underscore for [game state], [mood], [instrument palette], sparse-to-moderate arrangement, restrained dynamics, no vocals, avoid trailer language, leave room for frequent SFX and narration, [duration if supported].

### Character bark

> Exact text: “[line]” Performance: [emotion/subtext], [pace], [intensity], [character quality]. Keep it concise and intelligible; do not add words.

## Iteration by biggest defect

When feedback arrives, preserve everything that worked and correct only the dominant problem first.

| Defect | First adjustment |
|---|---|
| Weak/readability | Strengthen source/action/transient description. |
| Too cinematic | Explicitly reduce scale, low-end boom, reverb and trailer language. |
| Too bright/fatiguing | Reduce high-frequency sparkle/metallic emphasis; shorten tail. |
| Too wet | Ask for close, dry perspective and minimal room/reverb. |
| Too generic | Add concrete material, mechanism, scale and game function. |
| Loop reveals itself | Remove unique foreground events; make texture more stationary/sparse. |
| Voice joke does not land | Adjust performance/subtext/pause, not the line unless the writing itself is wrong. |
| Music masks gameplay | Lower density, reduce percussion and upper-mid activity, request more negative space. |

## Acceptance levels

1. **Generated** — ElevenLabs returned an asset.
2. **Auditioned** — someone/capable audio path actually listened to it.
3. **Engine-tested** — played in the target game at realistic levels/repetition.
4. **Approved** — passed the asset-specific acceptance check.

Never skip levels in reporting.

## Current references

- ElevenLabs hosted MCP: https://elevenlabs.io/mcp
- ElevenLabs SFX overview: https://elevenlabs.io/docs/overview/capabilities/sound-effects
- ElevenLabs agent tooling: https://elevenlabs.io/docs/eleven-api/resources/agent-tooling
- ElevenLabs changelog (hosted MCP replacing local server): https://elevenlabs.io/docs/changelog/2026/8/22
