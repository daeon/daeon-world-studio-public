# Repeatable effects, dialogue review and score transitions

Run only the relevant check from the Sound Studio skill directory. Node 18+ and Python 3.10+ suffice for local checks. No game clocks, player state or provider credentials belong to these tools.

## BĀM · Can the player recognize the streak?

Give the streak a short identity. Keep footsteps tied to actual contact. For a dry UI tick, [the example recipe](../scripts/tick.json) drives a bounded noise envelope. Seed and cue ID fix the opening. Variant index changes the tail. The following writes 16-bit mono WAV files and an editable manifest to a new directory. Use a destination outside the installed skill.

```sh
node scripts/audio.mjs bank scripts/tick.json /tmp/bam-ticks
```

Audition variants against the jump and landing. Keep an ordered list of accepted files and version it with the recipe. Supply those decoded AudioBuffers in that order. The same committed event ID selects the same index within this list. The host deduplicates events and maps simulation time to the audio clock.

```js
import {effectPlayer} from './sound.mjs'
const fx = effectPlayer(ctx, effectsBus, approvedBuffers, 6)
fx.play(event.id, audioTime)
```

Connect the category bus to the host's protected master. On mute or pause, ramp the host master down and call `fx.enable(false)` to clear pending hits. Re-enable only when unmuted. Voices beyond the cap and hits while suspended are dropped, so reserve a separate path for critical warnings. Call `fx.reset()` on seek or teardown. Never use two paths for the same cue.

If identical runs vary, compare selected samples before changing the mix. If master mute leaks, trace the graph first. [jsfxr](https://github.com/chr15m/jsfxr/blob/master/sfxr.js) uses random noise during synthesis and a separate context in its convenience player. Keep the complete recipe and rendered take when using that tool. The included synthesizer is an independent implementation for unpitched ticks.

## Nabard · Will the warning arrive in time?

Copy [the sample dialogue](../scripts/lines.json) and replace the illustrative timings with measurements from the accepted takes. All offsets are milliseconds from the triggering event. Use the instant the first actionable word becomes understandable. Set the deadline before the player must act, reserving reaction time.

```sh
python3 -B scripts/dialogue.py scripts/lines.json
python3 -B scripts/dialogue.py scripts/lines.json --phonemes
```

The first command checks fields, timing and routing offline. Exit 1 means review findings and exit 2 means the check could not complete. The optional second command requires an installed, provisioned Kokoro and language dependencies. These can require downloaded language resources. Use only where those resources are available or their setup is authorized. The [quiet pipeline](https://github.com/hexgrad/kokoro/blob/main/kokoro/pipeline.py) runs with model=False and produces no waveform. The locale map is conservative. A supplied stock voice prefix can detect obvious mismatches but cannot verify a voice exists.

Keep Persian on the established recording or approved voice path with route `existing`. Stock Kokoro lacks Persian. Never route it to French by initial. A fluent listener should check the place name, urgency, dialect and first warning under street noise. Review the final caption and an independent visual cue with sound off. If the speaker is clear solo and masked in play, adjust competing sounds first.

## Dune Rider · Is the click in the file or the transition?

Use authorized original material already available to the project. Store measured sample frames alongside the brief. Example metadata for a four-second decode at 48 kHz follows. BPM counts the same pulse used in beatsPerBar. Frame numbers start at zero, loopEnd is exclusive and exits are absolute fade-start frames inside the loop.

```json
{"id":"chase","sampleRate":48000,"frames":192000,"loopStart":0,"loopEnd":192000,"exits":[48000,144000],"bpm":120,"beatsPerBar":4,"key":"unpitched"}
```

```sh
node scripts/audio.mjs inspect cue.json decoded.wav
```

The CLI accepts a decoded 16-bit PCM WAV. Inspect the actual delivered decode with `inspectCue(meta, buffer)` in the game, especially after encoding. It rescales markers for the host sample rate and rejects unexpected duration changes. Compare seam jump, peak, exit levels and bar count across versions. High exit level can be fine with a fade. A clean boundary sample alone cannot rule out a click. Warnings invite inspection. They do not confer listening approval.

```js
import {scorePlayer} from './sound.mjs'
const score = scorePlayer(ctx, musicBus, [{meta:ride, buffer:rideAudio},
                                         {meta:chase, buffer:chaseAudio}], 0.04)
score.request('chase') // once when the host enters this state
score.tick()           // each update to release silent sources
score.request(null)    // normal return to silence at the next exit
```

Each cue enters at loopStart. No intro, tempo matching or automatic key correction occurs. Pick compatible entries and keep enough room for the fade before loopEnd. Reversals during an active crossfade ramp from current levels. A reversal before the exit cancels the pending voice. Call `score.interrupt()` once to fade promptly on interruption. For a pause that suspends the audio clock, silence the master before suspension and re-anchor from current game state on resume. Use `score.dispose()` with the master down on teardown. These utilities own only their nodes.

Compare steady driving, a rapid chase reversal, pause, resume and silence. If the isolated decoded exit clicks, repair the marker or the smallest affected region. If only a rapid reversal clicks, inspect overlapping gain schedules first. [ACE-Step's edit controls](https://github.com/ACE-Music/ACE-Step-1.5/blob/main/acestep/inference.py) distinguish edit windows from cue metadata. [Checkpoint capabilities](https://github.com/ACE-Music/ACE-Step-1.5#-model-zoo) differ. These tools consume existing buffers and do not invoke music models.

## Verification

Run these tests from the game-audio directory in the authoring repository. Installed packages omit test files.

```sh
node --test scripts/audio.test.mjs
python3 -B scripts/test_dialogue.py
```

Fixtures exercise deterministic samples, WAV export and inspection, routing, timing and interruptions using a simulated clock and a stub phoneme adapter. Separately verify the production mixer, target browser, device speaker and listener response.

For an offline Web Audio check, serve the scripts from your local project and run `await (await import('./scripts/offline-probe.mjs')).offlineProbe()` in a browser console at the skill root. It tests master mute and repeatability with an unpitched tick, then checks gain continuity against constant sample values. It never plays sound. Keep the constant-signal fixtures away from live outputs.
