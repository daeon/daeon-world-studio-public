# Accessibility and interface

Treat access to play as a design constraint, including in text, audio-first and physical rule prototypes. Select features from actual interaction barriers; do not assume that a settings menu alone makes a game accessible. The following recipes are engineering heuristics, not compliance certification.

## Contents

- [Map the player journey](#map-the-player-journey)
- [Technique selection](#technique-selection)
- [Input and focus implementation](#input-and-focus-implementation)
- [Information and feedback](#information-and-feedback)
- [Localization and text](#localization-and-text)
- [Difficulty and assistance](#difficulty-and-assistance)
- [Validate access to play](#validate-access-to-play)
- [Sources](#sources)

## Map the player journey

Walk through launch, initial settings, profile/save selection, onboarding, play, pause, recovery, completion and return. Identify every required perception, movement, timing and memory demand. Include launchers, sign-in and purchase interfaces only when the project has them. Make critical accessibility settings reachable before the first interaction that needs them.

Declare supported input methods and assistive paths. A game designed for one-button play needs different navigation from a tactical keyboard-and-mouse interface; a screen reader needs semantic state rather than an image of text. Test menus and gameplay separately.

## Technique selection

| Technique | Mechanism and fit | Cost or common failure | Observable proof |
|---|---|---|---|
| Action-based input | Bind player intentions to device controls; support remapping and device changes | Hard-coded prompts or menus bypass mappings | Rebind an action and complete gameplay plus menus |
| Alternative activation | Offer toggle/hold, repeated-input alternatives, adjustable repeat or single-action paths | A toggle becomes stuck across pause, focus loss or disconnection | Interrupt an active action and recover predictably |
| Focus graph | Model directional/linear navigation and modal focus ownership | Invisible, disabled or destroyed elements retain focus | Navigate nested menus without mouse or focus traps |
| Semantic interface | Expose names, roles, values, selection and state changes through supported accessibility APIs | Rendering to canvas/texture hides semantics | Supported assistive technology can read and operate the real flow |
| Redundant cues | Encode essential information through more than color, audio or vibration alone | Alternative cue omits timing, direction or urgency | Complete a representative task with one channel unavailable |
| Captions and subtitles | Provide synchronized dialogue and relevant sound descriptions with adjustable presentation | Speaker, location, timing or competing text becomes ambiguous | Understand a scene muted at the intended viewing distance |
| Readability hierarchy | Prioritize goals, actionable state, danger and secondary decoration | HUD clutter or effects hide the next decision | Players identify required state in a busy scene |
| Text scaling and layout | Reflow or adapt containers when text size changes | Font grows but controls clip, overlap or lose focus order | Maximum configured scale fits actual screens and languages |
| Motion reduction | Provide alternatives for shake, motion blur, flashes, parallax and nonessential animation | Important information disappears with the effect | Reduced-motion mode preserves cues and controls |
| Difficulty dimensions | Separate timing, damage, puzzle hints, navigation, economy or input assistance | A single difficulty label conceals incompatible changes | Each option has understandable effects on the relevant task |
| Progressive hints | Reveal support in stages while preserving the next meaningful decision | First hint gives away the whole puzzle or depends on color alone | A stuck player can make progress without skipping all reasoning |
| Error recovery | Validate early, explain failures, provide undo/retry or confirmation for costly actions | Recovery repeats costs, loses state or traps the user | Recover from an interrupted or mistaken action with known consequences |
| Presentation settings | Persist appropriate audio, visual, control and text preferences | Per-save settings unexpectedly reset global accessibility choices | New game, load, restart and profile switch behave as documented |
| Accessible tutorial | Teach one required interaction at a time using current bindings and alternatives | Tutorial assumes a default controller or cannot be replayed | A fresh player completes the taught action using chosen settings |

## Input and focus implementation

Resolve device events into named actions before gameplay interprets them. Define pressed, released, held and repeated semantics, including whether a buffered input survives pause or scene changes. Keep text entry distinct from gameplay shortcuts.

Track device ownership for local multiplayer. Assign and recover controllers without stealing another player's input. Update input glyphs from the active scheme while preserving explicit rebinding labels. Handle touch cancellation, pointer capture loss and focus loss as real lifecycle events.

For menus, define focus entry, movement, activation, cancellation and restoration. Return focus to a useful surviving control when a modal closes. Keep disabled controls understandable when knowing why an action is unavailable matters. Announce state changes at a useful rate; rapid repeated narration can conceal urgent information.

For drag-and-drop, gestures or precise pointing, offer an alternative action sequence where feasible. Avoid requiring simultaneous buttons when a sequential or toggle path preserves the intended challenge. Test overscan/safe areas, handedness, reach and screen obstruction on the actual device.

## Information and feedback

Separate information that is essential to decisions from decoration. Make feedback proportional: a confirmed command, cooldown, invalid target, successful save and network wait need different signals. Display actionable reasons instead of unexplained disabled buttons.

Give critical cues a stable semantic identity across visual, audio and haptic representations. In a stealth game, a visual alert indicator must preserve useful escalation information from its sound cue. In an audio-first game, alternate communication must be designed around the spatial and temporal information the game actually uses.

Test contrast and legibility against real backgrounds, including motion and changing lighting. Avoid encoding teams, rarity, puzzle categories or health exclusively by hue. Shapes, patterns, labels and location may carry the same distinction. A simulated filter is a screening tool, not a substitute for relevant player testing.

Expose volume controls by meaningful categories, and verify that muting music does not remove an essential gameplay cue. Let players control subtitle presentation and reading pace where the game permits. Preserve subtitle and narration settings across restarts when appropriate.

Choose reduced-motion and flashing policies early enough that designers can provide alternative feedback. Do not claim photosensitivity safety from casual visual inspection; consult applicable guidance and appropriate analysis tools for the actual content.

## Localization and text

Store semantic text IDs with variables and translation context. Avoid sentence fragments assembled in an English-only order. Support pluralization, number/date conventions and text direction through the project's localization system. Preserve variables and markup safely through the pipeline.

Test expanded translations, long names, mixed scripts, right-to-left layouts, font coverage and input methods as required by supported locales. Measure the final UI, not just string lengths. Keep diegetic text, subtitles, tutorials, inventory descriptions and error messages in the same localization inventory.

Design readable pagination, line length and choice labels for narrative-heavy games. Do not bake essential translated text into images without an alternate pipeline. Ensure branching logic uses stable IDs rather than translated text values.

Use pseudolocalization to expose clipping and hard-coded strings, then verify actual supported languages. Pseudolocalization does not prove translation quality or correct shaping. Pair screenshots with interaction checks for selection, reading order and narration.

## Difficulty and assistance

Preserve the intended skill being tested. If the puzzle is logical reasoning, a motor timing demand may be incidental. If precision timing is the central mechanic, provide clearly described practice, calibration or assist modes rather than silently changing the scoring contract.

Let players understand whether assistance affects competitive ranking or achievements when the game has them. Avoid punitive language. In competitive contexts, distinguish accessible input from changes to information or simulation rules that affect fairness.

Support pause, resumability, checkpointing or session-length options where the game model permits them. For live multiplayer, explain the actual limits and provide local interface control, safe leave/rejoin behavior or spectator options rather than claiming a global pause is possible.

## Validate access to play

Create a small journey checklist tied to the feature:

1. Start with a relevant input or sensory constraint and the chosen settings.
2. Reach a meaningful gameplay decision through the real launch and menu flow.
3. Exercise an error, interruption or unexpected state.
4. Complete or safely exit, then reload settings and progress.
5. Record barriers and the actual environment tested.

Combine automation for semantics, focus, strings and layout with observation for comprehension and comfort. Include representative players when usability claims depend on them. Do not label a game universally accessible from one successful test or one disability simulation.

## Sources

- [Xbox Accessibility Guidelines](https://learn.microsoft.com/en-us/gaming/accessibility/guidelines): primary navigation to scoped guidance on input, text, captions, focus, timing and other barriers. These guidelines explicitly distinguish design guidance from legal compliance.
- [Godot documentation](https://docs.godotengine.org/en/stable/), [Unity documentation](https://docs.unity3d.com/Manual/index.html), and [Unreal documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine): verify the project's version-specific accessibility, UI and localization facilities before choosing APIs.

Sources checked during skill creation on 2026-11-27. Recheck specific requirements and engine support for the actual project.
