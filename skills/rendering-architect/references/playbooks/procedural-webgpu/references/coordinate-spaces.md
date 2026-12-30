# Coordinate spaces

## Contents

- Space inventory
- Conversion rules
- Persistent anchors
- Tangent frames and normals
- Debugging checklist

## Space inventory

| Space | Meaning | Use it for |
|---|---|---|
| object/local | vertices relative to an object | persistent procedural anchors |
| world | scene-wide coordinates | shared spatial fields and cross-object effects |
| view/camera | camera-relative coordinates | view-dependent effects |
| clip/NDC | post-projection coordinates | rasterization and screen tests |
| UV | surface parameterization | texture lookup, not universal geometry position |
| tangent | `T`, `B`, `N` basis at a surface point | local orientation and offsets |
| screen | pixels or normalized pointer coordinates | input and UI composition |

Name variables with a suffix or type that exposes the space: `localPosition`, `worldNormal`, `screenPointer`, `tangentFrame`. Do not pass anonymous `Vector3` values across the architecture.

## Conversion rules

For a local point `p` and object world matrix `M`:

```text
worldPosition = M · vec4(localPosition, 1)
```

For a local normal under arbitrary scale, use the inverse-transpose of the upper-left 3×3 matrix, then normalize. A direction uses `w = 0`; a point uses `w = 1`.

Raycasts normally return world-space hits. Persistent geometry attached to an animated object should capture:

```text
localPosition = inverse(object.matrixWorld) · worldHit
localNormal   = normalize(normalMatrix(object.matrixWorld) · worldNormal)
```

Do this once at capture time, not on every render path. Recompute world values from the local sample when the object moves.

## Object-local anchors

Use local anchors when the effect belongs to a mesh: paint, cracks, frost coverage, fungal growth, decals, embedded crystals, and wounds. Use world anchors when the effect belongs to the environment: wind, weather, global magic pulses, world trails, or a tool that should not follow an object.

If an effect crosses multiple objects, store `(objectId, localAnchor)` per segment or explicitly convert to a common world representation. Do not silently mix local points from different objects.

## Tangent frames

Given a normalized surface normal `N`, choose an axis `A` with the smallest absolute dot product with `N`. Compute `T = normalize(A × N)` and `B = normalize(N × T)`. The frame should satisfy:

```text
dot(T, N) ≈ 0
dot(B, N) ≈ 0
dot(T, B) ≈ 0
cross(T, B) ≈ N
```

For a path, prefer a transported frame or previous tangent to avoid twisting. Reinitialize the frame when curvature or numerical conditioning becomes unsafe.

## Debugging checklist

When geometry slides, flips, disappears, or deforms incorrectly:

1. Log one anchor in local and world space before and after object motion.
2. Draw the local `N`, `T`, and `B` as colored lines.
3. Check that the object matrix is current before raycasting or transforming.
4. Check normal transformation under non-uniform scale.
5. Check whether a shader expects `positionLocal`, `positionWorld`, view space, or UV.
6. Verify one instance without animation, then add the field and material.
7. Search for a second implicit conversion in the render path.
