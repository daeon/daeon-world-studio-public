# Seven checks for a playable moment

Use the smallest checks that could reverse a decision. For an integrated experience review account for all seven. Scope out an irrelevant check with a reason. Mark a relevant but unobserved result **unknown**. Preserve an untreated comparison, a variant and an ordinary passage where the expected event never happens.

Record the exact build, scene, start state, chosen input, device, accessibility settings and intended observation before running. Compare identical inputs for rule integrity and separate fresh participants for recognition. A repeated trial can measure learning. It cannot stand in for a first encounter.

| Check | Trial | A result that should change the design |
| --- | --- | --- |
| Eyes closed | Offer a safe audio-only recording or stationary listening trial. Ask what moved, where and when. Compare mono and stereo. | Listeners confuse self with another actor, miss the actionable onset or invent a danger on the control. Separate sources, timing or meaning. |
| Muted | Disable audio from first entry, then again mid-cycle. Try with reduced motion. Identify the next safe action before the deadline. | Information disappears, the clock changes or a flash becomes compulsory. Restore an equally early independent cue. |
| HUD hidden | Remove optional overlays while retaining chosen accessibility aids and an exit. Try the route in both directions. | Composition loses the destination, or a required state vanishes. Restore a dependable instrument or explicit fallback. |
| Standing still | Wait through an ordinary interval, an interruption and its recovery without input. Observe one unaffected place. | Every sound and actor synchronizes, a loop announces itself or an idle player triggers fictitious activity. Preserve purposeful stillness where appropriate. |
| Returning | Leave before resolution. Come back from another side or after weather or resume. Compare to an untouched control. | History resets, an expired alert replays, every witness knows too much or decorative eviction changes a rule. Check ownership and lifetime. |
| Anticipation | Pause a matched clip before commitment. Ask for the next event, evidence and available action. Include a no-event clip and a faster approach. | People can explain it only afterward, have no time to act or always predict the same threat. Improve evidence, timing or calibration. |
| Phone | On a physical target phone, try a fresh launch, audio activation, mono speaker where available, thumb occlusion, text scaling, orientation changes, busy passage, interruption and resume. | A thumb, notch, late voice, dropped input or stall hides the decision. Reduce competing work and retest on hardware. |

## Time the information

For each required access mode, note first delivered information, earliest demonstrated recognition, last useful action and actual input on a common clock. Report the remaining time after delivery separately from time after recognition. Measure a last useful action by varying the input against a specified success condition. If all you know is when wheels leave the ground, describe *lead to lift*. Do not label it a braking window.

An equivalent fallback can stand on its own. When a person must combine two pieces, the later one limits the decision. Count false alarms and interruptions. Preserve the raw order of signals and check the same occurrence on resume.

## Leave an honest result

Use one row per trial with columns for condition, prediction, observation, counterexample, evidence type, decision and unknowns. Separate code paths, scheduled cues, delivered frames or audio, measured device behavior and human reports. A simulation or emulator can reveal a defect while a phone or listening claim stays unknown. A successful script never certifies a feeling. Use the [strict evidence rules](strict-evidence.md) for release claims.

The [open probe contract](probe-contract.md) includes a runnable starter fixture with positive and negative controls (historical private-project trials live outside `skills/` in `eval-fixtures/private-projects/`). Keep the tests relevant to the target experience. In a contemplative exhibit, the corresponding question may be whether someone waits voluntarily for a second glimpse.

## Check whether the information arrives in time

For one decision, name the facts needed to act and the last successful input time. From the World Architect folder run the example below.

```sh
python3 -B scripts/cue_windows.py references/cue-example.json
```

The [synthetic example](cue-example.json) asks which gate and what is happening. A sound alone tells us only that something is closing. The world identifies the gate. With both, the second fact arrives at 760 ms and leaves 1,090 ms before the assumed input boundary. Muted with the optional HUD hidden, a caption still supplies both at 1,000 ms. The margin falls to 850 ms. If the caption were absent, only the later world cue would remain and the margin would be negative.

Use one clock and one basis per record. Label proposed onsets `schedule` and recorded delivery `delivery`. Leave `last_input_ms` null when it was never established. Use only observations valid for this decision and occurrence. Split the record if a fact expires or is contradicted. Evaluate no-event false alarms separately.

The tool removes channels from the supplied data. It cannot know whether a cue is perceptible or whether turning off audio engages an alternate interface. Record a real run in each relevant mode. A missing fact means the record lacks that information. A positive margin only makes the design eligible for a recognition test.
