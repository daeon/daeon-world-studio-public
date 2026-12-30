# Evaluation guide

## Contents

- Trigger prompts
- Capability rubric
- Regression checks

## Trigger prompts

Use these to check whether the skill is selected for the right requests:

| ID | Should trigger | Prompt |
|---|---:|---|
| 01 | yes | Paint procedural mushrooms across a moving asteroid in Three.js. |
| 02 | yes | Generate thousands of crystals along a user-drawn path. |
| 03 | yes | My Three.js density slider rebuilds geometry and stutters. |
| 04 | yes | Create animated energy veins crawling across this mesh. |
| 05 | yes | Build GPU-driven grass that bends in a shared wind field. |
| 06 | yes | How should I generate coral colonies using WebGPU? |
| 07 | yes | My procedural decals slide when the model rotates. |
| 08 | yes | Optimize these 6000 repeated Three.js meshes. |
| 09 | no | Add OrbitControls to my Three.js scene. |
| 10 | no | Load a GLTF model and rotate it. |
| 11 | no | Make my Three.js background black. |
| 12 | no | Explain what a vertex shader is. |

## Capability rubric

For a request such as “build frost spreading over a rotating rock with an intensity slider,” score each dimension independently:

| Dimension | Strong answer |
|---|---|
| outcome | produces the requested visual and interaction |
| process | names representation, local anchors, deterministic state, and CPU/GPU split before implementation |
| stability | slider changes thresholds/materials/uniforms without rerolling or reallocating |
| geometry | uses stable candidates, ranks, instancing, or an appropriate ribbon/field |
| coordinates | captures local anchors and transforms normals correctly |
| performance | states scale, profiles likely costs, and avoids needless compute/draw calls |
| lifecycle | removes updates and disposes resources |
| style | keeps input, representation, and GPU realization as separate seams |

## Regression checks

Inspect generated code or traces for:

- `Math.random()` in animation or settings paths;
- geometry/material allocation inside slider or frame loops;
- one `Mesh` per repeated element without justification;
- world-space persistence for object-attached geometry;
- one sample per pointer event;
- a tangent cross product without a nonparallel-axis fallback;
- a giant class or shader containing input, layout, and realization together;
- missing `dispose()` or stale animation registration.

Pass only when visual correctness, process quality, efficiency, and cleanup are all acceptable. A visually similar result that violates the architecture is not a strong pass.
