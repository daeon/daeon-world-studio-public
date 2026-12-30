# Recipe: particle and energy fields

## Representation

Use a stable particle record with position or anchor, velocity/phase, rank, color, size, and lifetime. Choose CPU integration for modest, irregular populations; use GPU buffers or compute for large persistent simulations.

## Pipeline

1. Define whether particles are world-, object-, path-, or screen-attached.
2. Generate deterministic initial state and stable ranks.
3. Apply a shared scalar/vector field for flow, gravity, curl, heat, or pulse.
4. Render as instanced billboards, oriented quads, trails, or mesh particles.
5. Use soft masks and emission separately from motion.
6. Bound the population and recycle slots without changing identity unexpectedly.

## Controls

Field strength, time, density threshold, color, and emission should be allocation-free. Simulation capacity and trail length are layout controls.

## Watch for

Do not use a field when particles need collision or persistent interaction history. Avoid CPU↔GPU readback for feedback. Transparent particles can be fill-rate bound; measure screen coverage and sorting requirements.
