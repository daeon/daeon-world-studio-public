# Procedural generation and stable latent state

## Contents

- Latent geometry principle
- Deterministic randomness
- Ranks and thresholds
- Representation choices
- Regeneration policy

## Generate possibility space once

The safest interactive architecture is:

```text
maximum useful topology/layout
          ↓
stable deterministic parameters
          ↓
uniforms, thresholds, transforms, masks
          ↓
current visual realization
```

Do not destroy and recreate geometry every time density, growth, damage, or complexity changes. This preserves identity, eliminates flicker, and moves work out of input handlers.

Regenerate only when the representation itself changes: a new stroke, a different mesh, a topology-changing mode, a deliberate seed change, or a control that exceeds the preallocated possibility space.

## Deterministic randomness

Derive random state from stable inputs such as `sceneSeed`, `strokeId`, `branchId`, and `instanceId`. Store the resulting values in the procedural record:

```ts
interface ProceduralInstance {
  rank: number;
  scaleRnd: number;
  rotationRnd: number;
  colorRnd: number;
  leanRnd: number;
  phaseRnd: number;
}
```

Use a seeded hash or PRNG for generation. Never call `Math.random()` inside an animation loop or a settings rebuild. A changed slider should alter the realization of the same instances, not reroll their identities.

## Ranks and thresholds

Assign a stable normalized `rank` to every candidate. Use it for cheap controls:

```text
visible = rank < density
grown   = smoothstep(front - width, front, distanceAlongPath)
snow    = step(rank, coverage)
```

Ranks can be stratified so low settings retain a useful spatial distribution rather than clustering by generation order. Shuffle deterministically or use a low-discrepancy order, then persist the result.

## Representation choices

| Need | Representation |
|---|---|
| repeated independent bodies | instanced base geometry + instance records |
| connected path with width | ribbon/grid or tube |
| sparse line detail | segments or particles |
| branching structure | graph/tree + segment instances |
| continuous surface response | scalar/vector field sampled in shader |
| high-volume dynamic particles | GPU buffers or compute simulation |

Choose topology that matches the control surface. If width, twisting, or deformation must change continuously, a ribbon or grid is usually better than thousands of tiny meshes.

## Regeneration policy

Classify controls:

- **Realization controls:** density, growth, hue, pulse, wind, scale range. Keep allocation-free.
- **Layout controls:** spacing, maximum count, branch depth, segment resolution. Rebuild only when needed, ideally behind an explicit apply action.
- **Identity controls:** seed, source stroke, target mesh. Rebuild and explain that identity changes.

When rebuilding is unavoidable, preserve the seed and settings snapshot, dispose the old resources, and avoid rebuilding on every pointer or GUI event.
