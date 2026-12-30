# Instancing and population control

## Contents

- When instancing wins
- Per-instance state
- Stable visibility
- Matrix and bounds updates
- When not to instance

## When instancing wins

Use instancing when many elements share topology and material logic but differ in transform, phase, color, scale, or visibility. It reduces draw-call and object-management overhead while keeping variation in instance data.

It is a poor fit when every element has unique topology, unique material state, heavy per-object interaction, or a population so small that the added data path is more complex than ordinary meshes.

## Per-instance state

Generate a stable record once:

```ts
type InstanceRecord = {
  rank: number;
  distance: number;
  scaleRnd: number;
  rotationRnd: number;
  leanRnd: number;
  colorRnd: number;
  phaseRnd: number;
};
```

Store only what the GPU cannot cheaply derive. Use instance matrices for coarse transforms and custom attributes/buffers for stable variation. Keep `rank` independent from array order if controls should produce spatially coherent subsets.

## Stable visibility

Choose a visibility mechanism deliberately:

- zero scale for opaque repeated bodies when retaining a fixed population is acceptable;
- a rank mask in the vertex stage for cheap logical visibility;
- fragment/material masking for appearance-only coverage;
- actual instance-count changes only when draw bounds and update cost justify rebuilding.

Do not splice instance arrays or rebuild geometry for every slider tick. If hidden instances still cost too much, use a coarse set of prebuilt tiers and switch tiers at controlled boundaries.

## Matrix and bounds updates

If matrices are changed on the CPU, update the instance matrix buffer only when dirty and set the appropriate update flag. Recompute or conservatively expand bounds when animated instances can leave the original volume; incorrect bounds cause popping even when the shader is correct.

Keep per-frame matrix work proportional to the active animated subset. Prefer GPU deformation for motion common to every instance and CPU matrix updates for sparse, irregular changes.

## Materials and batching

Group instances by material and render state. Encode small appearance variations as attributes or shader parameters rather than creating one material per instance. Split into a few batches when materials are genuinely incompatible.

Profile overdraw and fragment cost; a single instanced draw can still be slow if every instance is translucent, large on screen, or heavily shaded.
