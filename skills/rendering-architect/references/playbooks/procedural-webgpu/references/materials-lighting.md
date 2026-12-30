# Materials, lighting, and appearance

## Contents

- Order of operations
- Emission and energy
- Transparency and transmission
- Surface readability
- Debugging appearance

## Order of operations

Tune in this order:

1. geometry and silhouette
2. animation and deformation
3. lights, environment, and exposure
4. material response
5. postprocessing

Complex materials cannot rescue an unstable silhouette, bad normals, or an unlit scene. Establish a neutral material and a readable key/fill/environment setup before adding glow or transmission.

## Emission and energy

Use emission as a controlled contribution, not as the only light source. Bloom should be a restrained post effect applied after the base object reads correctly. Keep color space and exposure consistent with the project's renderer; apparent brightness is not the same as physical light contribution.

For energy fields, separate:

- core geometry or line that provides the shape;
- emission mask that provides local intensity;
- optional bloom/post that provides the halo.

This makes intensity controls cheap and prevents a blurry halo from hiding missing geometry.

## Transparency and transmission

Transparent and transmissive materials are fragile because sorting, thickness, environment, refraction, and lighting all interact. If a translucent object looks black or flat:

1. test an opaque neutral material;
2. verify normals and winding;
3. add environment/light contribution;
4. verify thickness and attenuation assumptions;
5. add transmission or alpha last.

Avoid thousands of individually transparent meshes when an opaque or dithered approximation communicates the effect better. Sort and overdraw can dominate before vertex work matters.

## Surface readability

Use curvature, rim light, normal variation, roughness variation, and contact shadow to separate procedural elements from their host surface. Keep variation correlated with the deterministic instance record; random material changes should not flicker when controls move.

For frost, coral, and vegetation, a small amount of host-surface occlusion is often more valuable than another layer of noise. For crystals, facet normals and a clean silhouette usually matter more than physically elaborate refraction.

## Debugging appearance

Render diagnostic modes:

- flat unlit base color;
- normals as RGB;
- rank or coverage as grayscale;
- world position as color;
- emission mask only;
- overdraw or bounding-volume visualization.

Debug one cause at a time. Do not change geometry, material, color management, and postprocessing simultaneously.
