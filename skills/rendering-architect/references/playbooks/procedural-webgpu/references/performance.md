# Performance and lifecycle

## Contents

- Budget first
- Common costs
- Interactive controls
- Profiling loop
- Disposal

## Budget first

Estimate before generating:

| Quantity | Record |
|---|---|
| active effects | count and lifetime |
| instances per effect | maximum and typical |
| vertices per base/segment | topology scale |
| draw calls | material/batch count |
| per-frame uploads | matrices, attributes, uniforms |
| pixel cost | screen area, transparency, post |
| CPU work | raycasts, generation, matrix updates |

The right architecture differs for 100 crystals, 10,000 crystals, and 10,000 translucent crystals. State the expected scale in the implementation plan.

## Common costs

- thousands of `Mesh` objects and draw calls;
- recreating `BufferGeometry`, materials, or textures during sliders;
- CPU matrix updates for an entire population every frame;
- large attribute uploads for a uniform change;
- transparent overdraw and expensive fragment nodes;
- shader compilation or node graph changes during interaction;
- unbounded stroke/sample history;
- stale animation callbacks and undisposed GPU resources.

Instancing solves object/draw overhead, not fill rate. GPU deformation solves repeated CPU transforms, not excessive topology or overdraw.

## Interactive controls

Classify controls as realization, layout, or identity. Realization controls should update uniforms, thresholds, or existing attributes without allocation. Layout controls may rebuild behind an explicit boundary. Identity controls should deliberately reset deterministic state.

Instrument allocation-sensitive handlers. A density slider should not allocate arrays, create materials, reroll seeds, or upload unrelated buffers on every input event.

## Profiling loop

1. Establish a baseline with the effect disabled.
2. Measure one effect at minimum settings.
3. Increase instance count, vertex count, and screen coverage independently.
4. Compare CPU frame time, GPU frame time, draw calls, and uploads.
5. Toggle transparency, shadows, postprocessing, and fields separately.
6. Test object motion and GUI interaction, not only a static camera.
7. Record target hardware/browser and renderer path.

Use browser GPU/CPU profilers and project telemetry where available. Do not infer GPU speed from fewer JavaScript lines.

## Disposal

Every mode should have an explicit `dispose()` lifecycle. Dispose geometry, materials, textures, render targets, node resources where applicable, and event subscriptions. Remove the mode from the animation registry when inactive. Keep shared resources reference-counted or owned by a higher-level resource manager.
