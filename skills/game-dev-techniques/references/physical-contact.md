# When did support return?

**Question.** Is a landing physically late, visually disconnected or hard to feel even though the support is correct?

**First observation.** Record one approach, crossing and recovery. Mark the first load-bearing tick, support and body IDs, relative velocity, normal impulse or suspension load and release. Match these to wheel or foot pose, seat response, audible onset and the first recovered view. A nearby surface can trigger a sensor without carrying weight.

| First difference | Decision and owner |
| --- | --- |
| The body passes through the surface, contact changes with display rate, or a near miss receives an impulse | Runtime checks collision and step order. Ask Asset Studio for proxy geometry only if the measured shape is wrong. |
| Support is correct but a foot slides on a moving platform | Motion & Biomechanics checks the planted phase against the moving support frame. |
| Support and pose agree but the landing feels airborne | Embodiment compares the seat, sound and view one at a time against the same recorded force trace. Return an isolated playback issue to Sound or an isolated recovery issue to Perception. |

**Protected control.** Keep launch state, surface and accepted inputs fixed while comparing feedback. Include an airborne near miss and a quiet roll over a seam. A new cue must never create a false landing or change a physical outcome.

**Counterexample.** A second impact can be a real bounce. Check for release followed by a new accepted load before deduplicating it. With a single load and two audible hits, inspect event delivery and playback. With one impact but two camera kicks, inspect the view response.

Playback measures timing. To judge the sensation, ask a player to identify when support returned on unlabeled runs. Record a missed landing and a false report separately. For a shared event with conflicting cues, see [Multisensory Integration](multisensory-integration.md).
