# Tutorial design: a world that teaches

## Choose the first useful action

Define the learning promise as something a new visitor can do without help. Start with the real launch state. Allow a short optional practice path and an immediately available free-play/explore path where the brief permits. Teach the few actions needed to enter the experience, then reveal advanced features only when context makes the lesson useful. A contemplative work may only need a single discoverable action, Help and an exit. The visitor's purpose determines the pace.

One lesson: **notice → try → observe the real consequence → recognize why → do it again independently → move on or freely explore**. Teach actions using current bindings, not hard-coded keys when mappings can change. For spatial tasks, point at the real instrument or nearby landmark, not a floating panel that covers the subject. Use one cue, meaningful feedback, alternative input when supported, and escalate help from subtle hint to concise demonstration on request. Do not reward guesses, time spent or pressing Next as proof of learning.

## Worked proposed routes (not shipped)

- McBoat: from a sheltered berth find the helm, move the throttle, make a gentle turn, return to neutral, open the chart to locate a recognizable lighthouse, close it and drift. Current host-resolved throttle/heading/neutral motion and chart open/close establish success. Let the visitor skip to free sailing; no mandatory fishing or rewards.
- Sandline: at a stationary safe turnout identify steering/throttle, drive around a nearby marker, brake, inspect the atlas or workshop, and choose an optional route. Reuse the existing action bindings and practice controls; a held stick canceled by rotation/focus loss must not cause unplanned acceleration.
- Iran: learn launch, bank, glide and perch with existing flight events at a safe ledge. Distinguish airspeed/effort from altitude. An opt-in lesson can explain lift through the field and a minimal caption rather than a forced HUD. On phone help reflects touch and left-handed controls.
- Persepolis: choose guide or free visit; look around on the terrace, open the Places atlas and choose one location; switch eras at matched viewpoint; close the card and continue. No artificial archaeological scoring.
- Persianate: touch a visible motif or woven element, see the consequence, choose another view and explicitly enable or mute sound. The experience remains meaningful sound-off. Keep text in the active language and allow one-gesture return to the gallery.

## Runtime contract

Use stable tutorial ID/version and step IDs. A step declares its purpose, how it is offered, current-action label resolved at display time, host event predicate, optional hint ladder and safe exit. Store small explicit return-state preferences separately from progress/rewards. A tutorial can be Not offered, active, skipped or complete; replay is deliberate and never changes rewards. On content update, keep stable step compatibility, do not force repeating old lessons; offer new help if relevant. Reopen through obvious Help, even with hidden HUD. Do not permanently mark learning complete because a timed prompt vanished.

The host commits action events (run/session ID, event ID, action/result, success, relevant state). Tutorial observes authoritative resolved evidence; user commands alone, repeated draw ticks, audio cues and screenshots cannot grant completion. Reject stale run or duplicate event. A failed step stays active, offers proportionate recovery or lets the user skip. Pause and interruption preserve intended progress; pointer cancellation clears held input with the input owner. Modals and practice exit restore previous state and focus. Help opened from another mode should not reset the journey. No persistent hint queue after skip.

For transfer after help use [Adaptive Tutorial Director](adaptive-tutorial-director.md). For a reusable host implementation retrieve Tutorial Runtime in Interaction & Simulation.

An executable synthetic tutorial fixture (`scripts/test_tutorial.py` in the authoring repository) checks a minimal session reducer, including skip, retriable hints, rebind, stale/duplicate events, interruption and completion invariants. Use equivalent host integration; do not copy the fixture into production blindly. It is not a UX playtest.

## Test human learning

Plan a clean-profile run, returning profile, intentional skip, remapped control, an error, focus loss and pause, hidden HUD recovery, and reduced-motion/audio-off/keyboard/touch paths as supported. Compare fresh play with no help, a contextual hint and a demo if needed. Ask a participant to perform the action without hints afterward, find the relevant next location, and explain how to get back. Measure time to first meaningful action, errors, wrong turns, abandonment, help requests and independent reproduction rather than tutorial completion alone. Inspect layout at real scene contrast, and distinguish real phone, desktop, emulation, automated event trace, and observed human behavior. Accessibility remains a continuous constraint, not a claim of compliance from one screen.

[Apple onboarding](https://developer.apple.com/design/human-interface-guidelines/onboarding) and [Xbox goal and tutorial guidance](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/109) inform optional contextual instruction and interactive practice; [Xbox feature tags](https://learn.microsoft.com/en-us/xbox/accessibility/accessibility-feature-tags) discusses revisitable tutorials and current control mappings. The existing [accessibility and interface engineering reference](../../game-dev-techniques/references/accessibility-and-interface.md) covers focus, semantic APIs, input, localization and recovery. Preserve the host's ownership of those mechanisms.
