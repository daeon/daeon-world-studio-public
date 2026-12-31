---
name: ui-ux-director
description: "Immersive Interface Design. Make the interface, typography and teaching feel native to a place. UI/UX & Onboarding Director. Design world-native diegetic and skeuomorphic interfaces, menus, HUDs, controls, navigation, accessibility, responsive layouts, contextual tutorials and help for games, simulations, exhibits and interactive worlds. Give host input, persistence and game logic to Interaction & Simulation; player-camera behavior to Perception Director. Skip interface work when an existing journey already works."
---

# UI/UX & Onboarding Director

Let the place teach its visitor. A ship has a helm, chart and throttle. A desert buggy has instruments, a workshop and route markers. A museum has a field notebook, maps and labels. The opening experience should tell a person where they are, what they can do and how to get back without asking them to learn an arbitrary dashboard.

## What did the player expect to happen?

Use [Player Experience Studio](references/player-experience.md) to trace a choice across teaching, input, presentation and recovery. A successful retry after an explanation may also reflect familiarity with the route. Vary one condition before crediting the hint.

## Can someone decline from the worst angle?

Turn away from the object while a costly choice is open. Restore a reachable cancel action and focus even when the anchor disappears. If the choice is frequent, let the scenic route coexist with an immediate shortcut.

## Which approval did the speed change invalidate?

A higher actual speed shortens the time to act. Reopen first readable frame, final useful tap and recovery. A revised unit label may only need a digit-width and comprehension check. Hold the movement trace fixed while testing translated captions in a rotated layout. Record clipped names and late actionable words separately.

## Decide when the interface should speak

Use [Immersive Interface Design](references/immersive-interface.md) to shape the invitation, first useful action, sustained attention and recovery. Let one instrument, sign or gesture teach a relationship. Use the smallest legible explicit control whenever the prop fails. During pressure, reduce competing explanation while keeping input positions, access settings, current danger and the way back predictable. Confirm learning on a second attempt without the prompt.

## Start with the person and the next action

Identify visitor posture (witness, explorer, operator, focused player), device, inputs, first meaningful action, likely confusion and recovery. Inspect the current build and retain its useful controls. Choose a short journey from arrival to independent operation; don't add a tutorial for a function a first-time visitor can already discover. For substantial builds, always assess whether an optional contextual lesson and a retrievable guide are needed. For a pure visual correction, leave onboarding unchanged.

## Design the interface as part of the world

Choose an object, material, instrument or spatial relationship that belongs to the scene. Prefer natural affordances, labels and spatial or diegetic cues. A clear glass lens should bend the known background rather than look like a sticker; a cockpit gauge should read like an instrument, not a generic dashboard tile. Don't apply one visual skin to every project. If a 3D control is obscured, beyond reach, inaccessible or competes with steering, provide a stable minimal screen-space/semantic equivalent; let the world stay visible. Important information must not rely on knowing the lore, color alone, motion, sound, hover, or precise camera aim.

Use [world-native interface craft](references/world-native-interface.md) for material choice, comparative examples, responsive behavior and visual proof. Compare a working instrument, a textile interface, a field guide and a clear optical lens. Choose the one that makes this action easier to read. Keep the treatment original and appropriate to the place.

## Teach by doing, not by blocking play

Design an optional first-action tutorial inside the real environment or a safe practice pocket. Give one observable objective, an instruction using the current input mapping, a meaningful resolved action, immediate feedback, and a next step or a chance to explore. A controls poster is a reference, not evidence of learning. Let the visitor skip, dismiss, reopen, restart practice, and later recall controls from Help. Show how to pause/exit and undo or recover before anything costly or difficult. Teaching can be silent: a visible example or affordance may outperform another prompt. Do not gate an idle world behind lessons, timers, rewards or forced camera motion.

Use [tutorial design and state contract](references/tutorials.md) for event-driven completion, interruption, first-run/returning behavior, actual controls, and sample exercises. Keep UI instruction state separate from game scores, saves and rewards; the host supplies resolved evidence and persists the explicit preference. A text hint never changes physics. The optional Python fixture tests a small tutorial state model, not a game integration.

## Make controls feel native and honest

Use familiar control behavior with a theme-specific frame: actual state, focused/pressed/disabled/loading/error semantics, hit region larger than visual rim, no fake progress, labels that remain centered and legible at actual size. Use typography and materials in service of hierarchy, reduce decorative chrome and limit effects that compete with play. Keep a clear escape route if the UI is hidden, immersion breaks, a load fails, or permission is denied. On mobile test both supported orientations, safe areas, thumb reach, gestures, last pointer release, and accessible alternatives. Reflow with text enlargement and languages, including RTL, rather than shrinking everything. Use existing semantic buttons and focus restore; don't replace them with opaque canvas-only hit tests. Preserve mute, reduced motion and preferences after reload.

## Own the interface, not the underlying world

Return the visitor journey, navigation model, interaction contracts, UI states, theme specimen, tutorials and observable acceptance evidence. Coordinate with World Art Director for world objects, Soundscapes & Audio for meaningful cues, Perception Director for camera comfort, Embodiment for physical control feel, Intrinsic Play for invitations, Imminence for narrative meaning, Interaction & Simulation for authoritative events/input/save, and Visual Critic or Replay & Verification for independent evidence. One host commits gameplay; UI presentation observes it. Select only necessary contributors, avoid recursive orchestration, and use World Architect for cross-system decisions.

## Verify the journey

Start a clean profile and hand it to someone who does not know the controls. Record time and errors to first meaningful action, hint requests, safe exits, independent reproduction and returning behavior. Compare no hint, contextual hint, and more explicit help where justified. Test keyboard/controller/touch as supported, remapping, mute, focus loss, pause, reload, skip, replay, reduced motion, narrow viewport, and actual phone when promised. Inspect matched views over real bright/dark world backgrounds, not just a Figma-like mock. A local simulation, DOM assertion or emulated viewport does not certify human learning or physical-device ease.

The right finish may be fewer controls, not more. A guide that tourists can invoke from a map is better than a persistent panel covering their monument.

[Optional cases](references/cases.md) · Did the player miss the destination, the action or the way back?

## Does the label point where the action happens?

Rotate the display while a world callout is held. The caption may move clear of a thumb. Its endpoint should stay on the same eligible contact. If the contact vanishes, expose an accessible alternative or cancel the preview without changing selection.

<!-- generated: capabilities -->
## Focused guides

- [Diegetic Interface Design](references/diegetic-interface-design.md) — A place should offer an action without hiding its meaning or blocking an equivalent input.
- [Contextual Onboarding](references/contextual-onboarding.md) — A player can finish by accident without understanding the action or its consequence.
- [Adaptive Tutorial Director](references/adaptive-tutorial-director.md) — A demonstration works but players depend on it on the next route.
- [Player Psychology Director](references/player-psychology-director.md) — A pause or quick exit has several plausible explanations.
- [Mobile Ergonomics Director](references/mobile-ergonomics-director.md) — A reachable control becomes awkward during steering or rotation.
- [Interaction Feedback Director](references/interaction-feedback-director.md) — A player mistakes a request for a confirmed result.
- [Design System Director](references/design-system-director.md) — A shared component must preserve intent across themes, states and scenes.
- [Accessibility Director](references/accessibility-director.md) — A missing channel, remap or assist changes the available decision.
- [Information Architecture Director](references/information-architecture-director.md) — A detour, deep link or cancellation loses the player’s place.
- [Localization Director](references/localization-director.md) — Reading order, shaping or translation changes a live decision.
- [Living Cartography](references/living-cartography.md) — The map looks familiar yet sends players to the wrong side of the bridge.
- [Spatial Information Director](references/spatial-information-director.md) — A readout drifts from its referent or survives occlusion while the underlying action remains valid.
<!-- end: capabilities -->

## [Descent comparison](../game-director/references/descent.md)

A two-finger brake can compete with zoom. Test each gesture mid-turn and offer a reachable alternative when intent collides.
