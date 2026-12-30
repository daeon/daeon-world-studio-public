# World-native interface craft

## Decide where the interface lives

| Mode | Earns its place when | Failure test |
|---|---|---|
| Diegetic object | A real instrument, notebook, textile, door or sign belongs to the player's role. | Can a new visitor discover, read and use it from the actual camera? Does it still work with touch or assistive input? |
| Spatial annotation | A short cue refers to a real destination, interactive object or action location. | Move away, occlude it, rotate the camera, or lower detail; essential information must remain available. |
| Minimal screen-space | Settings, exit, pause, urgent info or navigation must stay reachable regardless of scene. | Can a person recover when the HUD is hidden or the camera is blocked? |
| User-chosen reference | A chart, atlas, field card or guide is useful on demand. | Open, navigate, dismiss and restore the precise previous context, including focus and movement. |

Combine these rather than treating diegesis as a purity test. A physical button in a cockpit may expose a semantic control or paired screen-space alternative. A label visible in the world is not automatically usable. Work from the dominant experience posture and existing platform conventions.

## Distinct style, coherent controls

Start with typography, hierarchy, palette, spacing and material from the specific world. Compare an actual control (rest/hover or focused/pressed/selected/disabled) against its scene. A material treatment earns its place if it reinforces shape and meaning without reducing legibility. Keep small controls related to the main control in construction, not decoration. Use optics only where a sampled background and true edge response exist. Do not fake a universal CSS lens from an unrelated screenshot.

- **McBoat nautical instrument:** use a helm wheel, throttle/telegraph, lighthouse chart, sea-state and compass. Hide secondary controls while cruising; keep pause, chart, audio/help reachable. No mandatory fish quest.
- **Sandline vehicle instrument:** rugged dashboard, workshop wrench, compass/atlas, joystick and GPS; preserve physical control affordances and show the current mode. The discovery kilim can teach two routes without making one mandatory.
- **Persepolis museum experience:** field card and Places atlas, restrained archival typography, era switch and visitor-route markers. Keep a readable accessible era/guide control, no false ancient inscription or opaque modern dashboard.
- **Iran: On the Wing:** feather/airflow landmarks, understated trail or field compass only if needed, clear launch/steer/perch/view actions and control mapping. Avoid making the eagle feel like a cockpit unless the brief warrants instrumented flight.
- **Persianate:** motif, woven textile and poem as navigation; rings, scene names and music controls connect to the experience. Preserve EN/FA direction, explicit Play, and access to help or pause without losing scene/audio.
- **Terranova Clear Lens:** soft shape, real sampled background refraction concentrated at the curved rim, readable label below specular highlight, quiet slider, no unnecessary drawn white rim; keyboard focus must still be visible. Use native semantic controls and an opaque/flat fallback when refraction fails. This is a material study, not the mandatory game theme.

Evidence from existing private source snapshots: [McBoat control HTML](https://github.com/daeon/site-mcboat/blob/main/dist/index.html) (wheel, chart, throttle, guide), [Sandline control HTML](https://github.com/daeon/site-sandline-open-dunes/blob/main/dist/index.html) & [README](https://github.com/daeon/site-sandline-open-dunes/blob/main/README.md) (workshop, atlas, GPS, touch controls), [Persepolis UI](https://github.com/daeon/site-persepolis-twice/blob/main/dist/index.html) (era, utility dock, field card, show/hide), [Iran flight README](https://github.com/daeon/site-iran-on-the-wing/blob/main/README.md), [Persianate README](https://github.com/daeon/site-persianate-motifs/blob/main/README.md), [Clear Lens DESIGN.md](https://github.com/daeon/site-terranova-clear-lens/blob/main/DESIGN.md). These establish source design and stated controls, not a fresh physical-device usability observation. Do not copy protectable artwork or music from references.

## Transfer lessons from the studio's studies

| Reference already studied | Transfer judgment and proposed test |
|---|---|
| [Vitrine](https://github.com/felixpy/vitrine/tree/main/skills), [experience craft](../../game-director/references/experience-craft.md) | Teach decision-making and world feel rather than imposing a pipeline. Compare the smallest interface that enables the intended posture and an alternative at equivalent effort. |
| [MOTE](https://github.com/EddizEge/mote), [Little Providence example](../../game-director/references/integration.md#little-providence) | A single actual event can explain weather, growth and interaction; teach the causal link with existing cues, not a layer that alters the state. |
| [Agent demos](../../game-director/references/agent-demos.md), backyard POV & collision orchestra | Resolved action, timing and perception matter more than an input overlay. Show a meaningful success and failure; don't mistake a film camera for a playable UI. |
| [Gaussian-Splat-Lite flight study](../../game-director/references/flight-study.md) | Separate effort, actual climb and visible feedback. Teach a climb and a glide with real host state, not an animation timer. |
| [IKAR](../../game-director/references/ikar.md) | Map/readiness, timed state and composed camera differ from play; gate tutorials on safe interaction readiness, preserve play state on photo exit. Source study, not validated UI usability. |
| [Ligne Morte](../../game-director/references/station-study.md) | A physical event may teach timing before a HUD does. Compare a human-readable cue, safe return and replay evidence. |
| [Raft or Die](../../game-director/references/river-study.md) | Geometry, whitewater and specific failure/restart can suggest optional mastery. The clip and trophy observations don't establish actual controls. |
| [Sanki '90](../../game-director/references/return.md) | Practice should invite a cheap second attempt and explain material memory only where meaningful. The scripted coast is not evidence of human learning. |
| [World Taste gallery](../../rendering-architect/references/playbooks/world-taste/references/gallery.md) | Train ride and papercraft town require different theme material and levels of UI. Choose by brief rather than moving a template from one world to another. |
| DirectedGames [parts catalogue](https://directedgames.com/) | Inspect modular patterns for control, feedback and starting order. Treat parts as options, not a new engine or required dependency. |

## Interface grammar and tests

Define action name, label, icon meaning, role/name/value, enabled and pressed/selected state, feedback, how to return, and whether the in-world object has a paired accessible control. Keep visual text legible over changing bright/dark backdrops. Preserve visible focus, adequate hit areas, native semantics/keyboard activation, touch cancel and focus restore. Test the actual intended device and browser, minimum size, orientation, RTL, maximum configured text size, reduced motion, sound off and no webgl when promised. Avoid hover-only information and forced cinematic motion. For complex canvas menus, use a real semantic parallel view instead of claiming canvas labels alone make the interface accessible.

See [Apple game controls](https://developer.apple.com/design/human-interface-guidelines/game-controls), [Apple game design](https://developer.apple.com/design/human-interface-guidelines/designing-for-games), [Apple onboarding](https://developer.apple.com/design/human-interface-guidelines/onboarding) and [Xbox UI navigation guideline](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/112). These are judgment references, not a certification or universal game style. Verify applicable platform/version guidance for the actual build.
