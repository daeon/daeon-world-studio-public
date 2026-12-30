# Surface painting and path capture

## Contents

- Capture pipeline
- Local-space persistence
- Distance resampling
- Surface frames
- Projection and simplification
- Acceleration and edge cases

## Capture pipeline

Use this ownership boundary:

```text
pointer event → raycast/BVH → world hit + world normal
             → inverse(object.matrixWorld)
             → local position + local normal
             → distance resampling
             → SurfaceSample[]
             → mode-specific realization
```

Store the object identity with each stroke. A local point without its anchor object is not enough to re-render after scene motion.

## Local-space persistence

At capture time, convert the hit into the target object's local frame. For positions use the inverse world matrix. For normals use the inverse-transpose normal matrix, then normalize. If the object has non-uniform scale, never transform normals with the position matrix alone.

Local-space persistence prevents painted geometry from sliding when the object rotates, translates, or animates. Recompute world-space position and normal from the local sample when the effect is realized.

## Distance resampling

Pointer events are transport samples, not geometry samples. Speed, browser scheduling, input device, and frame rate change event density. Emit points at a target spacing using accumulated arc length:

```ts
carry += current.distanceTo(previous);
while (carry >= spacing) {
  const alpha = spacing / carry;
  const point = previous.clone().lerp(current, alpha);
  emit(point);
  previous.copy(point);
  carry -= spacing;
}
```

For robust production code, use segment-local interpolation and preserve the residual distance. Decide whether normals are linearly interpolated and normalized or reprojected to the surface; the latter is safer on high-curvature meshes.

Apply spacing in the coordinate space where the path is interpreted. Object-local spacing is usually stable for a painted object; world-space spacing is appropriate when the stroke is a world tool independent of object scale.

## Surface frames

For each sample, build an orthonormal frame:

```text
N = surface normal
T = normalize(reference × N)
B = normalize(N × T)
```

Choose the reference axis least parallel to `N`. If `|reference × N|` is below an epsilon, choose another axis. Reject non-finite values and normalize after every cross product. See `failure-modes.md` for the pole case.

Use the frame to orient crystals, grass, petals, decals, crack width, tube rings, and ribbon offsets. A frame is more reusable than a hard-coded “up” direction.

## Projection and simplification

When a mode requires exact surface attachment, project generated points back to the surface or query the closest point on the mesh. Keep the original stroke representation separate from the projected realization so simplification does not destroy undo data.

Simplify only after resampling. Use a curvature- or error-based tolerance, and preserve endpoints, sharp turns, and semantic markers. Do not simplify by deleting every Nth event.

## Acceleration and edge cases

- Use a BVH or spatial index for large meshes and many raycasts.
- Prefer one raycast per input sample, not one raycast per generated instance.
- Handle missed rays, backfaces, holes, and transitions between objects explicitly.
- Reset distance state when the pointer leaves the surface or the target object changes.
- Keep sample count bounded; downsample old history if the effect has a finite visual horizon.
- Update matrices before raycasting against moved objects.
