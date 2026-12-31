---
name: ui-ux-director
description: "Follow gaze targets and world-anchored readouts. Player Experience Studio (Experience Design). Design and diagnose game UI/UX, HUDs, menus, adaptive tutorials, mobile ergonomics, player psychology, interaction feedback, design systems, accessibility, navigation, Persian RTL localization and play camera comfort. Coordinate tutorial runtime, UX research and player analytics with their owners. Skip authored cinematic cuts or pure physics changes."
---

# Player Experience Studio

Begin with Full Studio Intelligence. Consult game-director at references/full-studio.md and references/studio-index.md once per request, or use its local full_studio.py survey. Keep a named specialist in charge. A missed action can reflect visibility, intent or input acceptance. Test one difference before proposing another hint. Keep an explicit interface review here.

Start with [Player Experience Studio](references/player-experience.md) for a journey across choices. Trace intent, accepted action and visible response. For a lost turn compare [input and camera](references/camera-control.md). If the action worked, check recognition before adding guidance. Compare a curious first visit with an urgent retry. Preserve the same action and escape route when the scene, hint or gesture disappears. A two-finger brake can compete with zoom. Test each gesture mid-turn and offer a reachable alternative when intent collides. If the landing marker softens at reduced resolution, compare the same frame with a native-size overlay. If its edge stays sharp but its bearing shifts, test projection and safe-area alignment before increasing contrast. Keep the touch target fixed. Ask for a prediction from the map, then remove it. If a familiar figure is misidentified, test silhouette and motion separately from destination choice.

A disappearing landing cue can mean [gaze](references/attention-and-gaze-director.md) lost the opening or a [readout](references/spatial-information-director.md) missed its anchor. Hide the overlay and repeat the same turn to tell them apart.

A warning can be accurate and still arrive too late. Compare the first readable frame with the last usable turn at lower detail. Preserve a chosen camera or pinned photo when an automatic highlight changes.

## Choose a playbook

| Specialist identity | When to use | Read (package-local) | When to skip |
|---|---|---|---|
| UI/UX & Onboarding Director (`ui-ux-director`) | Design or fix a world-native interface, HUD, menus, navigation, controls discoverability, tutorial, help or accessibility journey. Make the interface, typography and teaching feel native to a place. | [ui-ux-director playbook](PLAYBOOK.md) | An existing interface works and only world rendering or actual physics changes. Use Perception Director for player-camera motion or Interaction & Simulation for input/runtime behavior alone. |
| Perception Director (`perception-director`) | Shape player framing, camera motion, adaptation, perceived impact and comfort. Coordinate body, sightlines and sensory recovery without changing the rules. | [perception-director playbook](references/playbooks/perception-director/PLAYBOOK.md) | Leave game rules, input mapping and authored lighting to their owners. |

## Focused capabilities

| Guide | Decision owner | Use when |
|---|---|---|
| [Play Camera Director](references/gameplay-camera.md) | `perception` | Continuous gameplay framing hides the next opening, causes horizon discomfort or detaches from the body. |
| [Scale & Perspective Director](references/scale-perspective-director.md) | `perception` | Body size changes what terrain or danger can be read. |
| [Diegetic Interface Design](references/diegetic-interface-design.md) | `interface` | A place should offer an action without hiding its meaning or blocking an equivalent input. |
| [Contextual Onboarding](references/contextual-onboarding.md) | `interface` | A player can finish by accident without understanding the action or its consequence. |
| [Adaptive Tutorial Director](references/adaptive-tutorial-director.md) | `interface` | A demonstration works but players depend on it on the next route. |
| [Player Psychology Director](references/player-psychology-director.md) | `interface` | A pause or quick exit has several plausible explanations. |
| [Mobile Ergonomics Director](references/mobile-ergonomics-director.md) | `interface` | A reachable control becomes awkward during steering or rotation. |
| [Interaction Feedback Director](references/interaction-feedback-director.md) | `interface` | A player mistakes a request for a confirmed result. |
| [Design System Director](references/design-system-director.md) | `interface` | A shared component must preserve intent across themes, states and scenes. |
| [Accessibility Director](references/accessibility-director.md) | `interface` | A missing channel, remap or assist changes the available decision. |
| [Information Architecture Director](references/information-architecture-director.md) | `interface` | A detour, deep link or cancellation loses the player’s place. |
| [Localization Director](references/localization-director.md) | `interface` | Reading order, shaping or translation changes a live decision. |
| [Perceptual Identity and Continuity](references/perceptual-identity-and-continuity.md) | `perception` | Players lose track of a familiar companion after its silhouette changes. |
| [Living Cartography](references/living-cartography.md) | `interface` | The map looks familiar yet sends players to the wrong side of the bridge. |
| [Attention & Gaze Director](references/attention-and-gaze-director.md) | `perception` | A player can steer on time but the view anticipates the wrong opening or keeps looking after a reversal. |
| [Spatial Information Director](references/spatial-information-director.md) | `interface` | A readout drifts from its referent or survives occlusion while the underlying action remains valid. |

## Boundaries

- Survey every studio and capability before choosing detailed guides. Combine complementary expertise, deduplicate shared work and respect named scope. A survey grants no authority.
- The host (runtime) alone commits state and events. Keep policy with its owner and views observational. Preserve an unaffected control.
- Separate author and independent reviewer. Report what the producer observed and its limits. A fixture cannot prove device, live or human behavior. Resolve other resources by studio and package path in game-director’s references/role-catalog.json.
