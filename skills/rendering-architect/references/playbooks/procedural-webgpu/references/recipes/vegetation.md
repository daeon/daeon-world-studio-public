# Recipe: vegetation and grass

## Representation

Use stable surface or path sites with one or a few shared blade/plant topologies. Store rank, scale, azimuth, lean, phase, hue, and root anchor. Instance the base blade or plant; deform tips in the vertex stage.

## Pipeline

1. Sample the host surface or use a deterministic terrain distribution.
2. Reject sites by slope, height, masks, or a seeded rank.
3. Generate one blade/cluster topology with a root-to-tip parameter.
4. Orient roots to the surface normal and apply stable azimuth/lean.
5. Bend tips from a world-space wind field plus local phase.
6. Reveal by density/growth threshold without changing the layout.

## Controls

Density, wind, bend, color, and growth are realization controls. Terrain resolution, maximum capacity, and blade topology are layout controls.

## Watch for

Do not use one mesh per blade. Avoid perfectly identical phase and orientation; derive variation from stable records. Keep roots attached in local space while wind is usually evaluated in world space.
