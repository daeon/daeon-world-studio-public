# Mental model

## Contents

- Phenomenon to representation
- Three-layer architecture
- Observe–model–generate loop
- Worked decomposition
- Representation selection

## Phenomenon to representation

Translate visual language into a mathematical object before choosing an API.

| Visual request | Useful representation | Typical realization |
|---|---|---|
| A mark follows a surface | local surface samples | instanced or ribbon geometry |
| A line grows along a stroke | arc-length centreline + frames | tube, ribbon, particles |
| Many repeated bodies | latent instance records + ranks | `InstancedMesh` or attributes |
| A surface changes continuously | scalar/vector field `F(p,t)` | vertex deformation or shading |
| Cracks, veins, roots | graph or branching paths | segments, ribbons, decals |
| Frost, moss, infection | coverage scalar + threshold | material mask, scale, spawn |
| Cloth-like motion | strips with width and phase | vertex deformation |

The representation determines what can remain stable, what can be edited cheaply, and which side of the CPU/GPU boundary should own the work.

## Three layers

Keep the system split into:

1. **Domain/input:** pointer events, raycasts, object identity, camera, and captured samples.
2. **Procedural representation:** paths, tangent frames, seeds, ranks, instance parameters, and topology.
3. **GPU realization:** transforms, deformation, visibility, animation, fields, shading, and emission.

The interaction layer should not know whether a stroke becomes a crystal, ribbon, fungus, or crack. A mode should not perform pointer raycasts. A shader should not own domain state that the CPU needs for selection or undo.

## Observe → model → generate → partition → stabilize → realize → profile → refine

Use this loop for complex work:

- **Observe:** inspect the renderer, object motion, input, assets, and budgets.
- **Model:** identify the phenomenon, anchors, invariants, and mathematical representation.
- **Generate:** create persistent topology and deterministic latent parameters.
- **Partition:** decide which state belongs to CPU, vertex/fragment stages, or compute.
- **Stabilize:** make coordinates, random state, ranks, and update ownership explicit.
- **Realize:** turn state into transforms, deformation, material response, and light.
- **Profile:** measure allocation, draw calls, CPU/GPU time, and uploads.
- **Refine:** improve geometry first, then motion, light, material, and post.

## Worked decomposition

For “glowing alien fungus grows across a moving asteroid”:

| Concern | Decision |
|---|---|
| Interaction | raycast stroke onto asteroid |
| Anchor | asteroid-local sample positions and normals |
| Structure | distance-resampled centreline with tangent frames |
| Population | stable instanced fungal bodies along the path |
| Variation | seeded scale, lean, phase, color, and rank |
| Animation | growth front from path distance; shared world-space motion field |
| Rendering | emissive material, restrained transmission, scene lighting |
| Controls | growth/density/color uniforms and thresholds |

If the visual cannot be described this way, the representation is probably still underspecified.

## Invariants to write down

Before coding, identify what must not change when a control changes: anchor positions, instance identity, random variation, topology, object attachment, and coordinate conventions. Treat these as contracts and test them explicitly.
