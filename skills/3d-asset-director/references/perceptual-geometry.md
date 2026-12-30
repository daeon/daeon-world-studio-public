# Perceptual Geometry

Use with Asset Studio when two representations disagree at a meaningful outline, opening or contact. A large smooth foreground slab may need fewer vertices than a narrow distant pass.

## Place the error in the picture

For a perspective camera near the optical axis, estimate the vertical displacement in pixels as `deviation × drawableHeight / (2 × nearestDepth × tan(verticalFov/2))`. Use consistent distance units, radians and actual render pixels. Near the clipping plane or on an oblique edge project both endpoints directly. For orthographic views use world units per pixel. Evaluate each significant camera and include shadow silhouettes if they teach distance.

Compare the result with a task-specific tolerance. A relaxed threshold on a plain surface may be inappropriate for the same size step at a doorway. Keep an entry and exit band to suppress oscillation. During a fast approach evaluate predicted depth at the end of the measured preparation delay.

## When a pixel is too much

- For a far ridge, inspect the skyline against the sky at the lowest output size. Losing a notch that signals the pass is a failure even when mean error is small.
- For a supporting patch, compare the planted foot, drawn surface and host contact in world units. Protect a local patch if the error crosses the sole. A skirt hides a seam but cannot provide support.
- For a distant flat layer, replace geometry with a cheaper representation and move sideways. Keep relief if parallax exposes a false surface. A cave may need a separate mesh even at zero heightfield error.

The replay playbook in Verification Studio includes `detail` in `scripts/budgets.mjs` for this estimate. Its factors are experimental choices. Measure at both sides of a boundary, while reversing and after a scale change. Report the worst local discrepancy, any budget exhaustion and which cue survives a missing fine mesh. Residency policy stays with World Streaming.
