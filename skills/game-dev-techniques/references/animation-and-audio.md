# Animation and Audio

## Contents

- [Assign state and clock ownership](#assign-state-and-clock-ownership)
- [Animation technique selection](#animation-technique-selection)
- [Motion implementation recipes](#motion-implementation-recipes)
- [Audio technique selection](#audio-technique-selection)
- [Mixing, music, and spatial sound](#mixing-music-and-spatial-sound)
- [Rhythm and synchronization](#rhythm-and-synchronization)
- [Voice, speech, and production](#voice-speech-and-production)
- [Failure diagnosis and proof](#failure-diagnosis-and-proof)
- [Sources](#sources)

## Assign state and clock ownership

Define which system owns movement, action timing, contact, cancellation, and audiovisual presentation before selecting an animation tool.
Treat simulation state as authoritative unless animation-driven movement is an explicit design; do not let an incidental frame event decide competitive outcomes.
Carry event identity, simulation time, emitter, position, surface/context, and priority to presentation; avoid sending only an anonymous play command.
Use simulation time for gameplay, presentation time for interpolation, and the audio device/DSP clock for scheduled sound.
Specify pause, slow motion, rewind, rollback, scene unload, and interruption behavior for every persistent animation or sound.
For text or audio-first games, animation may be limited to cursor, transition, dialogue, or acoustic timing; do not require a skeleton or visual-effects layer.
Keep anticipatory cues, active state, and recovery readable; measure input response and cancellation behavior before adding secondary motion.

## Animation technique selection

| Technique | Mechanism | Use when | Avoid or constrain when | Proof |
|---|---|---|---|---|
| Frame/sprite animation | Select authored images over a timeline | Pixel art, drawn motion, controlled silhouettes | Direction and pose combinations explode production cost | Timing at several display rates; stable pivots |
| Keyframes and curves | Interpolate authored transforms/properties | Props, UI, characters, cameras, stylized anticipation | A curve hides state changes or ignores collisions | Interrupt at every phase and resume cleanly |
| Skeletal animation | Deform meshes/sprites through a joint hierarchy | Reusable poses, articulated characters, layered motion | Deformation damages pixel/style intent or rigging exceeds benefit | Extreme poses and minimum target resolution |
| Blend spaces and state machines | Blend clips by parameters and transition rules | Predictable locomotion/action sets | Transition count and conditions become unmanageable | Reverse, stop, strafe, and diagonal traversal |
| Root motion | Extract animation displacement into movement [A1] | Authored attacks, traversal, grounded cinematic actions | Network prediction or tight controller response cannot accommodate it | Collision, interruption, slope, and authority tests |
| IK | Solve joints toward constrained targets | Feet, hands, aiming, uneven terrain | Targets are noisy, unreachable, or physically inconsistent | Singularities, reach limits, and contact continuity |
| Procedural legs | Schedule contacts and solve limbs around a body | Creatures with variable terrain or many legs | Authored expressive gait matters more than adaptability | Stable stance, turns, slopes, and no-hit terrain probes |
| Springs / second-order dynamics | Evolve damped position and velocity toward targets | Follow-through, UI response, tails, recoil | Extra lag impairs aim or critical state readability | Teleports, long frames, overshoot bounds |
| Verlet / position constraints | Integrate particles then project constraints [A2] | Ropes, lightweight cloth, appendages | Exact material behavior or authoritative collision is required | Stretch, pinned vertices, collisions, timestep variation |
| Retargeting | Map motion between skeletons with reference poses and scaling | A coherent motion library serves multiple rigs | Proportions or joint semantics invalidate the source motion | Feet, grips, reach, and root displacement |
| Motion matching | Search motion data using pose/trajectory features [A3] | A sufficiently broad capture library and locomotion variety justify it | Tiny data sets or deterministic bespoke actions suffice | Missing motion coverage, query cost, transition stability |
| Baked vertex or texture animation | Sample precomputed deformation | Crowds or complex repeated motion | Per-joint interaction or large data footprints defeat savings | Memory versus skeletal CPU/GPU tradeoff |

## Motion implementation recipes

### Authored locomotion and action timing

1. Implement one idle, move, stop, and action path; mark input acceptance, action commitment, contact, and cancellation windows.
2. Choose in-place/controller movement or root motion per action; do not accidentally apply both displacements.
3. Align animation phase or foot contacts before blending clips; check foot slide at slow and diagonal speeds.
4. Add explicit interruption rules for damage, death, interaction cancellation, and scene transition.
5. Emit presentation events with stable IDs; deduplicate replayed/rolled-back events according to the game's networking model.
6. Drive footsteps from meaningful contact markers, validated movement, or gait state; suppress scraping loops while airborne.
7. Check attack/collision alignment at multiple speeds; use simulation-owned hit windows when responsiveness and consistency demand them.
8. Instrument current state, transition cause, normalized time, root delta, and contact state before tuning dozens of blend weights.

### Procedural legs and IK

1. Define a body frame, rest offsets, contact phase, step radius, maximum reach, and allowed ground-normal range.
2. Query support surfaces from predicted contact positions; filter results and provide a no-hit fallback.
3. Keep planted feet in world or support-local coordinates; moving platforms require the latter relationship.
4. Start a step only when the foot leaves its permitted region and the gait's support constraints allow it.
5. Move the foot along an authored arc, interpolate its surface orientation, and lock it on landing.
6. Solve limbs with joint/reach constraints; clamp unreachable targets instead of producing invalid rotations.
7. Adjust body height and tilt within gameplay bounds; avoid feeding unfiltered foot errors directly into the camera.
8. Test reversal, narrow ledges, stairs, rotating platforms, sudden speed changes, and support disappearing mid-step.
9. Prefer a simple alternating/phase gait first; add terrain intelligence only after the contact model remains stable.

### Springs, cloth, and secondary motion

1. For a spring, expose frequency/damping or equivalent understandable parameters; document units and expected overshoot.
2. Use a stable integration method or bounded substeps; a fixed small-step assumption must not silently fail during frame spikes.
3. Store velocity and previous position deliberately; reset or transform history on teleport, respawn, and large pose changes.
4. For Verlet cloth, initialize current/previous particle positions, inverse masses, pinned points, and stretch/bend constraints.
5. Integrate, project constraints, resolve collisions, and reconstruct any required velocity in a documented order.
6. Make timestep, solver iterations, damping, and collision thickness explicit; visual stiffness can change with these settings.
7. Bound simulation particles, iterations, and colliders; use lower-detail motion or baked clips for distant objects.
8. Distinguish cosmetic cloth from gameplay ropes or destructible structures; the latter need authoritative rules and stronger verification.
9. Test zero-length segments, stacked collisions, moving pins, extreme wind, paused/resumed updates, and disabled/re-enabled components.

### Retargeting and motion matching

1. Validate coordinate axes, scale, rest pose, joint map, root, and contact markers before importing an entire library.
2. Compare a neutral pose, walk, turn, crouch, and two-handed interaction on every target proportion.
3. Correct feet and grips after retargeting; keep edits reproducible rather than manually repairing exported files.
4. For motion matching, define features, trajectory horizon, normalization, database coverage, and search/update budget.
5. Inspect selected and rejected candidates for awkward transitions; increasing data volume does not repair wrong features [A3].
6. Keep explicit rules for rare, critical, or interruptible actions that the search database does not cover reliably.

## Audio technique selection

| Technique | Mechanism | Use when | Avoid or constrain when | Proof |
|---|---|---|---|---|
| Event-driven sound | Map semantic events and parameters to sound choices | Gameplay needs consistent reusable feedback | Unbounded repeated events create storms | Event counts, deduplication, and voice caps |
| Variation sets | Rotate or sample similar clips with constrained pitch/gain | Repeated actions otherwise sound mechanical | Variation undermines rhythm, pitch identity, or recognition | Repetition test; seeded/replay behavior where needed |
| Bus mixing and ducking | Group signals; attenuate lower-priority content | Speech, hazards, music, and ambience compete | Aggressive pumping or hidden cues impair understanding | Dense encounter with quiet speech and key alerts |
| Adaptive music | Change layers or segments from gameplay state | Music should follow tension or progression | Oscillating state creates constant musical jumps | Hysteresis, transition latency, and bar alignment |
| Spatial audio | Attenuate/pan/filter by listener-emitter relationship | Direction and distance carry useful information | Critical information disappears under mono or occlusion | Headphones, speakers, mono, and moving listener |
| Procedural audio / DSP | Synthesize or transform sound at runtime | Parameters need continuous expressive response | CPU cost, aliasing, or clipping exceeds value | Spectrum, peak level, and worst-case audio CPU |
| Speech synthesis | Generate speech from structured dialogue/text | Dynamic content cannot be fully recorded | Availability, latency, rights, or voice stability block the design | Cached, offline, failed-request, and interrupted speech |

## Mixing, music, and spatial sound

Create separate controls/buses for master, effects, music, voice, and relevant accessibility cues; route by purpose rather than file extension.
Order perceptual priorities around player decisions: immediate threats, action confirmation, intelligible speech, context, then decoration.
Set per-event and per-emitter concurrency limits; virtualize, replace, or discard low-priority voices with documented rules.
Use short fades for starts/stops and parameter changes where abrupt discontinuities click; preserve intentional transients.
Reserve mix headroom, inspect true peaks where tooling supports it, and compare quiet and dense scenes at a consistent listening level.
Do not solve poor balance by repeatedly normalizing every clip to the same peak; perceived loudness and intended role differ.
For adaptive music, author compatible stems/segments with tempo, key, meter, loop points, entry/exit markers, and tail handling.
Schedule musical transitions on the audio clock with sufficient lookahead; debounce game-state changes to avoid rapid oscillation.
For spatial sound, verify distance units, listener orientation, occlusion policy, reverb zones, and transitions between spaces.
Keep critical cues recognizable without relying only on stereo direction or high frequencies; coordinate alternative cues with the accessibility reference.
Stream long music/dialogue where appropriate; preload short timing-critical sounds and measure decode/IO peaks separately from DSP work.

## Rhythm and synchronization

Use the audio/DSP timeline as the musical authority; animation frame callbacks are not a sample-accurate scheduler.
Map timestamped input into that timeline and compute `error = mapped_input_time - target_note_time - calibrated_offset`.
Define the sign of the offset in UI/tests; do not apply both a clock correction and the same latency correction twice.
Calibrate input/audio and visual offsets separately where the design permits; store profiles per relevant output/input configuration.
Measure repeated samples, reject outliers, and expose manual adjustment; one tap cannot characterize variable human and device delay.
Schedule sounds ahead on the audio clock; use the render clock to display the corresponding state without moving the song to match frames.
Handle pause/resume, device changes, Bluetooth routing, sample-rate changes, drift, and application backgrounding explicitly.
For Web Audio, scheduled times use `currentTime`; `getOutputTimestamp()` relates output and performance timelines where supported [A4].
Do not treat `currentTime - getOutputTimestamp().contextTime` as a reliable output-latency estimate; the specification explicitly distinguishes these [A4].
Verify actual platform/API support before depending on clock or latency APIs; provide a calibrated fallback when unavailable.
Test across frame rates with synthetic timestamped inputs plus human calibration; preserve intended hit windows rather than widening them to hide a defect.

## Voice, speech, and production

Keep dialogue IDs, source text, speaker, locale, subtitle timing, pronunciation notes, emotion, and audio revision together.
Treat subtitles/transcripts as source content with localization and QA ownership, not an afterthought reconstructed from filenames.
Batch asset generation by speaker, style, locale, and model/settings; cache approved output by a content-and-settings hash.
Generate or record static lines before runtime when feasible; keep paid/network generation out of the critical gameplay path unless required.
Validate voice/model availability, usage terms, consent for identifiable voices, current cost, and service limits at task time.
Use available authorized tools; do not assume an MCP server, account, API key, or commercial voice is installed or available.
For runtime speech, specify timeout, cancellation, retry bound, queue priority, cache retention, and offline fallback.
Provide text or prerecorded fallback for unavailable speech; never silently block progression on a synthesis request.
Check pronunciation, names/numbers, emotional consistency, clipping, leading/trailing silence, loop boundaries, and subtitle alignment.

## Failure diagnosis and proof

| Symptom | First check | Evidence to retain |
|---|---|---|
| Feet slide or snap | Movement ownership, clip phase, target coordinates | Slow-motion contact capture plus root/controller deltas |
| Cloth explodes after a hitch | Timestep, history reset, solver bounds | Fixed versus stressed timestep trace |
| Attacks sound twice | Event identity, rollback/re-entry, animation callbacks | Event log with producer and ID |
| Speech becomes unintelligible | Bus hierarchy and overlapping voice limits | Dense-scene mix and bus activity |
| Rhythm timing drifts | Clock mapping, sample position, device change | Error distribution over a long song |
| Audio freezes gameplay | Decode/generation/network work on critical thread | Frame/audio CPU trace and offline run |

Verify the smallest representative set: interruption, frame spike, scene reload, device change, worst-case concurrency, and offline behavior when relevant.
Include a motion capture or sound sample with its build/settings when perceptual quality is the claim; logs alone cannot establish readability or mix quality.

## Sources

Primary URLs checked on 2026-11-27 (America/Vancouver); use engine examples to understand mechanisms, then consult the project's actual version.
- **[A1] Epic, Root Motion:** https://dev.epicgames.com/documentation/en-us/unreal-engine/root-motion-in-unreal-engine — animation displacement driving character movement; engine-specific costs and options are not universal.
- **[A2] Müller et al., Position Based Dynamics:** https://doi.org/10.2312/PE/vriphys/vriphys06/071-080 — primary paper on positional constraint projection, including cloth.
- **[A3] Epic, Motion Matching Debugging:** https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-debugging-in-unreal-engine — pose/trajectory selection inspection and candidate diagnostics.
- **[A4] W3C, Web Audio API:** https://www.w3.org/TR/webaudio/ — audio timeline and output timestamp semantics; the retrieved 1.1 document is a Working Draft, so verify implementation support.
