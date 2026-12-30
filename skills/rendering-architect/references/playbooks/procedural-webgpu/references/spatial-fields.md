# Spatial fields

## Contents

- Field-first animation
- Field types
- Coordinate choice
- Shared world behavior
- Stability and cost

## Field-first animation

Replace isolated object clocks with a function sampled at position and time:

```text
F(x, y, z, t) → scalar, vector, color, or mask
```

An object can then respond to the same environment as every other object. A field can drive displacement, lean, phase, emission, growth, opacity, or spawn probability.

```text
wave = sin(dot(worldPosition, direction) * frequency - time * speed)
```

Use several low-cost fields rather than unrelated per-object noise when the scene should feel physically or magically connected.

## Useful field types

| Phenomenon | Field | Typical response |
|---|---|---|
| wind | directional vector + layered noise | bend tips, offset ribbons |
| heat | distance from source with falloff | glow, distortion, growth |
| pulse | wavefront from source/time | emission and scale |
| infection | distance or flood value | material mask and branching |
| snow | height/noise/normal test | coverage and whitening |
| gravity | vector toward source | lean and particle velocity |
| electricity | signed distance to veins | flicker and emission |
| growth | path distance/front position | reveal and scale |

## Coordinate choice

Choose field space deliberately:

- **World space:** a shared environment. Wind should cross objects; a pulse should pass through the scene.
- **Object local space:** a field painted into or attached to a moving object.
- **Path space:** distance and lateral offset along a stroke or ribbon.
- **View/screen space:** effects tied to the camera, such as lens distortions or screen trails.

If a world field is evaluated with local coordinates, it will appear to travel with each object. If a painted field is evaluated in world space, it will slide when the object moves.

## Shared world behavior

Pass one clock and one field configuration to related materials. Evaluate world position consistently and transform offsets into the correct position-node space. Keep field parameters small and stable: direction, frequency, speed, amplitude, source position, radius, and seed.

For objects with different scales, normalize field frequencies or define the intended scale explicitly. Avoid a single noise scale that makes small objects rigid and large objects chaotic.

## Stability and cost

Use smooth, bounded functions for visual fields. Clamp or saturate masks. Avoid high-frequency noise at low resolution; it aliases and creates flicker. Prefer analytic gradients or sampled textures when a field is expensive and reused widely.

Do not move simulation state into a field if the effect needs collision, persistent history, or nonlocal interactions. A field is a compact realization function, not a replacement for every simulation.
