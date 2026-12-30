# From a visual error to a choice

## Footprint

For a Gaussian with positive local radii s and orthonormal basis R, build covariance R diag(s²) Rᵀ in world units. Rotate to camera coordinates. With forward-positive depth z and a projection (fx x/z, fy y/z), use rows (fx/z, 0, −fx x/z²) and (0, fy/z, −fy y/z²) in the Jacobian J. Transform signs consistently if the camera looks down negative Z or pixels grow downward. The local screen covariance is J C Jᵀ. A round puff elongated along a vector a can use C = r² I + a aᵀ. If an axis is already in units of standard deviation, avoid applying scale twice.

Factor the symmetric screen matrix into axes. At normalized offset u, weight by exp(−u·u/2) within a chosen support. A three-deviation cutoff still has about 1.1% of peak at its edge. Test edge taper against dark backgrounds. Reject invalid depths. Near-plane intersections and broad nearby samples can invalidate the local projection. Fade a decorative wisp before it dominates the view, split a close subject or keep a mesh for a critical surface. For subpixel support widening, a first-order integrated-opacity correction scales peak by sqrt(det(original)/det(widened)). This assumes normalized coverage and ignores saturation. Verify against a distant motion sequence.

## Visibility and light

A sample centered behind a wall can straddle its edge. Check an opaque slat, a thin foreground object and an actor moving through the medium. Keep the same output transform across passes. Sorted alpha needs consistent color conventions. Two equal-tint translucent layers can commute under identical blending, different colors generally cannot. A sparse air layer may tolerate a fixed group order. A dense, colorful capture needs a sorted reference before assessing approximate bins or stochastic transparency. Test a stationary head, rapid turn and disocclusion for noise and latency. If observers see an afterimage, compare a frame with temporal reconstruction disabled.

## Streaming and execution

A single local batch, tiled procedural data, partitioned captures and hierarchical paging solve different problems. Test the worst camera path before adding another scheduler. For Gaussian-Splat-Lite v2.0.0, check the Three.js peer requirement, active backend and modifier support first. Plan a migration separately from a proof of value. A single-file RAD source requires byte-range access. If the host serves whole files, test split pages. Manifests can resolve earlier than drawable coverage. Keep updating and rendering until visible data arrives. Include all enabled inputs, transition overlap, unpacked source and scratch allocations. Measure the peak at a cold reversal. Avoid stale page commits by tagging requests with source identity and generation. Handle teardown and visible load failures separately.

## Local estimate

Run `python3 scripts/footprint.py < sample.json` in the skill root. A group describes identical projected quads in pixels. Supply two half-axis vectors including the support cutoff and a count. The determinant measures parallelogram area before clipping or alpha rejection. Supply maximum allocated records separately. Raw buffer and transition sums describe only the fields you include. The estimated screens are neither unique pixels nor recorded GPU time.

```json
{"viewport":[390,844],"groups":[{"n":20,"u":[8,2],"v":[-1,4]}],"capacity":512,"stride":40,"extra_bytes":[0]}
```

Sources · [Procedural inputs](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/blob/main/docs/ProceduralSplats.md) · [Renderer](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/blob/main/docs/GaussianSplatRenderer.md) · [Streaming](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/blob/main/docs/RadStreamScheduler.md) · [Conversion](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/blob/main/docs/BuildRad.md)
