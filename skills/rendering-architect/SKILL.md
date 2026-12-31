---
name: rendering-architect
description: "Direct procedural film, transitions, local optics and animated graphics. Choose rendering pipelines, shader/material math, material history and weathering, procedural GPU execution, detail streaming, visual taste targets, and authored cinematography shots. Use for visual representation and authored cameras; skip for continuous player-steering camera comfort (Experience Design) or independent build QA (Verification Studio)."
---

# Visual Studio

Begin with Full Studio Intelligence. Consult game-director at references/full-studio.md and references/studio-index.md once per request, or use its local full_studio.py survey. Keep a named specialist in charge. Check the earliest pass that disagrees with the clean image. A fault that follows the asset across every pass can change the owner. Keep a direct shader request focused.

Find the first pass that loses a cue under an unchanged camera. If the exit is already missing during player steering, inspect framing in Experience Design. Keep authored shots here. Compare the approach with the establishing shot. If an attractive light steals the last readable turn, find which layer can yield. Freeze exposure and move the sun. If the path still pulses with a fixed sun, isolate shadow updates and history rejection. For a disappearing detail compare the fresh frame with the moving view. Use [Geometry Intelligence](references/geometry-intelligence.md) for missing shape, [Perceptual Sampling](references/perceptual-sampling.md) for lost coverage and [Temporal Stability](references/temporal-stability-director.md) for stale colour. Orbit the landmark during a half-finished transformation. Check whether a mark belongs to the surface or the lens before choosing its coordinates.

When a cut feels wrong, inspect [what the shot establishes](references/procedural-film-director.md), then compare the seam without effects. A displaced edge may instead belong to a lens or an undersampled motif. For broad redesigns, translate the scene direction into coordinated light, materials, atmosphere and motion before isolating defects.

For an automatic highlight, [choose the event](references/cinematic-event-director.md), [check the sightline](references/witness-perspective-director.md) and [defend each extra frame](references/editorial-intelligence-director.md). Keep continuous play when the approach was never captured.

## Choose a playbook

| Specialist identity | When to use | Read (package-local) | When to skip |
|---|---|---|---|
| Rendering Architect (`rendering-architect`) | Select a pipeline or resolve a defect crossing render passes and temporal history | [rendering-architect playbook](PLAYBOOK.md) | A single material, fixed light or known buffer needs a local fix. |
| World Taste (`world-taste`) | Set a reference target, calibrate framing, or prepare controlled visual comparisons | [world-taste playbook](references/playbooks/world-taste/PLAYBOOK.md) | For a verdict on an integrated build choose Visual Critic. |
| Shader Atlas (`shader-atlas`) | Develop a material, field, displacement function or shader port | [shader-atlas playbook](references/playbooks/shader-atlas/PLAYBOOK.md) | Light placement or a host rendering setting suffices. |
| Procedural Rendering (`procedural-webgpu`) | Scale a population or change buffers, scheduling or fallback | [procedural-webgpu playbook](references/playbooks/procedural-webgpu/PLAYBOOK.md) | Only an individual form or material equation changes. |
| World Streaming Director (`world-streaming-director`) | Choose working sets, loading order, fallbacks and eviction for moving viewpoints or streamed worlds. | [world-streaming-director playbook](references/playbooks/world-streaming-director/PLAYBOOK.md) | Everything fits and the steady frame is slow. Start with Performance Director. |
| Cinematography Director (`cinematography-director`) | Design authored shot blocking, photo modes, directed shots, camera cuts, capture and reversible transitions into and out of play. | [cinematography-director playbook](references/playbooks/cinematography-director/PLAYBOOK.md) | Continuous steering comfort belongs to Perception Director. |

## Focused capabilities

| Guide | Decision owner | Use when |
|---|---|---|
| [Cinematic Camera Director](references/camera-director.md) | `cinematography` | Authored shot blocking, photo modes, camera cuts, capture or reversible transitions into and out of gameplay. |
| [Volumetric Rendering](references/volumetric-rendering.md) | `rendering` | Depth inside a medium, cloud shadows or temporal ghosts change the reading of a moving scene. |
| [Particle & VFX Direction](references/particle-vfx-direction.md) | `rendering` | Decide what emits, follows or lingers and how to afford a transient effect. |
| [Image Pipeline Architecture](references/image-pipeline-architecture.md) | `rendering` | Several layers disagree about depth, light, output colour, history or pass order. |
| [Render Diagnostics](references/render-diagnostics.md) | `rendering` | A cue disappears only in the composed image, on a second camera or after a quality switch. |
| [World Streaming](references/world-streaming.md) | `streaming` | A turn, fast approach or cancelled load exposes a gap, stall or stale replacement. |
| [Analytical Effects](references/analytical-effects.md) | `shader` | Seeking or changing cadence breaks a predictable effect. |
| [Observer Dynamics](references/observer-dynamics.md) | `cinematography` | An authored tracking shot or spectator pan loses its subject during a bank. |
| [Material History & Weathering Director](references/material-history-weathering-director.md) | `shader` | Use, shelter and repairs should leave distinct surface histories under changing light. |
| [Cinematic Composition](references/cinematic-composition.md) | `art` | The postcard works but the approaching player follows the wrong landmark. |
| [Visual Identity](references/visual-identity.md) | `art` | A recurring shape or material should carry a stable meaning across scenes and controls. |
| [Geometry Intelligence](references/geometry-intelligence.md) | `rendering` | A ridge breaks up as the lens narrows or a dense block overwhelms submission. |
| [Visibility Intelligence](references/visibility-intelligence.md) | `rendering` | A reveal, reflection or shadow disappears when its source leaves the eye view. |
| [Temporal Stability Director](references/temporal-stability-director.md) | `rendering` | A cue trails, crawls or doubles during motion. |
| [Illumination Systems](references/illumination-systems.md) | `rendering` | A shaded space loses readable contact or a shadow detaches as the sun moves. |
| [Perceptual Sampling](references/perceptual-sampling.md) | `rendering` | Small lights pulse or a fine cable vanishes between samples. |
| [Artistic World Transformation](references/artistic-world-transformation.md) | `art` | A painted district loses its character as soon as the camera orbits. |
| [Environmental Transition Director](references/environmental-transition-director.md) | `streaming` | Turning back halfway through a reveal duplicates the destination event. |
| [Procedural Film Director](references/procedural-film-director.md) | `cinematography` | A sequence of clear actions leaves the cause of a change unclear, especially on skip or reordering. |
| [Motion Design Director](references/motion-design-director.md) | `cinematography` | A change of shot jumps in scale or leaves optical fringes after the lens settles. |
| [Optical Simulation Director](references/optical-simulation-director.md) | `rendering` | A refractive region displaces a foreground edge, leaks across a boundary or loses its background. |
| [Procedural Graphics Director](references/procedural-graphics-director.md) | `shader` | A reveal loses a letter opening, or a surface pattern swims and changes apparent weight at distance. |
| [Cinematic Event Director](references/cinematic-event-director.md) | `cinematography` | An automatic replay loses the initiating action, follows incidental debris or misses a decisive moment. |
| [Witness Perspective Director](references/witness-perspective-director.md) | `cinematography` | A street observer or photograph must show a real subject and its consequence from a plausible position. |
| [Editorial Intelligence Director](references/editorial-intelligence-director.md) | `cinematography` | A set of high-scoring images repeats a viewpoint, drops context or overrides an explicit pick. |

## Boundaries

- Survey every studio and capability before choosing detailed guides. Combine complementary expertise, deduplicate shared work and respect named scope. A survey grants no authority.
- The host (runtime) alone commits state and events. Keep policy with its owner and views observational. Preserve an unaffected control.
- Separate author and independent reviewer. Report what the producer observed and its limits. A fixture cannot prove device, live or human behavior. Resolve other resources by studio and package path in game-director’s references/role-catalog.json.
