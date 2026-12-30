# CPU/GPU strategy

## Contents

- Ownership table
- Data placement
- Compute decisions
- Update boundaries
- Tradeoffs

## Ownership table

| Problem | Default owner | Reason |
|---|---|---|
| pointer input and raycast | CPU | irregular interaction and scene queries |
| BVH traversal | CPU | branchy spatial query |
| path resampling | CPU | event-driven and low volume |
| seeded layout and topology | CPU | one-time generation |
| object identity and undo | CPU | application state |
| thousands of transforms | GPU/instancing | repeated parallel work |
| continuous deformation | vertex GPU | per-vertex parallelism |
| waves, noise, and fields | vertex/fragment GPU | coherent evaluation per sample |
| coverage and emission masks | fragment GPU | appearance-only realization |
| large simulation state | compute candidate | persistent parallel state |
| shading and lighting | GPU | raster pipeline responsibility |

## Choose the boundary by update frequency

Put data where it is cheapest to update and consume:

- **Uniform:** one value or small structured state shared by a draw.
- **Instance attribute/buffer:** stable per-instance variation consumed every frame.
- **Vertex attribute:** stable per-vertex data or a reusable parameterization.
- **CPU object:** irregular state needed for input, selection, serialization, or lifecycle.
- **Compute buffer:** large state that changes in parallel and must persist between frames.

Do not upload a whole buffer every frame when a uniform or shader-derived value is enough. Do not put irregular pointer logic in a shader where the CPU already has the answer.

## Compute decision

Use compute when the workload is both large and repeatedly parallel, when intermediate state must persist, or when the raster stages cannot express the required data flow. Prefer vertex/fragment stages for deterministic deformation, fields, visibility masks, and shading. A WebGPU renderer does not automatically justify a compute pass.

Ask:

1. Is the work repeated every frame?
2. Is it parallel over a large population?
3. Does it need persistent state or scatter/gather?
4. Can a vertex/fragment function express it without a readback?
5. Is the synchronization and buffer management cost lower than the simpler path?

If the answer to 3 or 4 is no, start with instancing or shader deformation.

## Update boundaries

Keep interaction and layout updates event-driven. Keep animation updates frame-driven but cheap. Track dirty flags for geometry, instance matrices, material uniforms, and bounds. Avoid CPU↔GPU readback in the interactive loop.

## Tradeoffs

GPU work is not free: bandwidth, overdraw, shader divergence, node compilation, and synchronization can dominate. A smaller CPU-generated layout with cheap GPU animation often beats a fully GPU-generated design. Measure on the target browser and hardware.
