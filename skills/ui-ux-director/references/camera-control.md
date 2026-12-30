# Who owns this turn?

**Question.** Does the player lose control after a menu, lose sight of an exit while steering, or lose the subject during a directed shot?

**First observation.** Repeat one turn before and after resume. Capture the active input device, focus and capture state, raw relative movement, accepted yaw on the host tick, resolved body heading, active camera owner and displayed heading. Inspect the first difference. A visible cursor alone cannot diagnose a lost turn.

| First difference | Decision and owner |
| --- | --- |
| Relative movement ends at the screen edge or a valid movement never becomes accepted yaw | Interaction & Simulation (`runtime`) checks capture, input mapping and stale menu latches. If a permission request fails, offer a deliberate retry or a playable fallback. |
| The host heading is correct but the player loses the exit | Perception (`gameplay-camera`) compares fixed framing, then heading damping, then cosmetic roll. |
| A directed camera loses its subject while the player has no steering control | Cinematography (`observer-dynamics`) tests the authored pan. Use `cinematic-camera` if the failure is on entry, capture or handoff. |

**Protected control.** Keep the original input trace and field of view. Verify a second resume, a declined capture request and touch steering. In a directed sequence also skip immediately and verify restoration of the previous owner.

**Counterexample.** A steering view can look late because the first resumed input was discarded. If accepted yaw is missing, return to runtime before touching damping. If capture and heading agree and readability returns only with a steady view, give the decision back to Perception.

Study the [play camera](gameplay-camera.md) when the player is steering. Abrupt frame delays with correct poses call for a pacing trace.
