# Failure-mode library

## Contents

- Sampling and anchoring
- Determinism and interaction
- Frames and transforms
- Population and GPU work
- Materials and lifecycle

## Sampling and anchoring

| Failure | Cause | Fix |
|---|---|---|
| pointer speed changes visual density | event-frequency sampling | resample by accumulated arc length |
| painted geometry slides off a moving object | world-space persistence | capture anchors in object-local coordinates |
| path has gaps after fast movement | one sample per event | interpolate along each segment and preserve residual distance |
| stroke follows the wrong mesh | missing object identity | store target object ID with local samples |
| path becomes noisy | raw event jitter | resample, simplify with error tolerance, then realize |

## Determinism and interaction

| Failure | Cause | Fix |
|---|---|---|
| geometry flickers when a slider moves | RNG rerun during rebuild | persist seeded latent parameters |
| undo/replay differs | `Math.random()` or unstable iteration order | derive seeds from stable IDs and serialize state |
| density slider causes frame spikes | buffer recreation/allocation | generate maximum layout; change rank threshold or uniform |
| changes affect the wrong instances | rank tied to array order | persist independent stable ranks |
| active effect keeps animating after removal | stale update registration | remove lifecycle callback and dispose resources |

## Frames and transforms

| Failure | Cause | Fix |
|---|---|---|
| instances disappear near poles | tangent cross product is near zero | choose a nonparallel reference axis and validate the basis |
| crystals flip between samples | independent frame construction | transport the previous tangent/frame or apply a consistent sign |
| normals look inverted | wrong winding or normal transform | inspect winding and use inverse-transpose for normals |
| deformation points in the wrong direction | mixed local/world offset | label spaces and convert exactly once |
| effect misses an animated mesh | stale `matrixWorld` | update matrices before raycast and capture |

## Population and GPU work

| Failure | Cause | Fix |
|---|---|---|
| 5,000 objects destroy performance | individual meshes and draw calls | instance or batch shared topology |
| one instanced draw is still slow | overdraw or heavy fragment shader | reduce screen area, transparency, and fragment work |
| GPU version is slower | unnecessary uploads, divergence, or synchronization | measure; move only repeated parallel work to GPU |
| compute pass adds complexity without gain | compute chosen by API availability | prefer vertex/fragment or CPU generation until the workload demands compute |
| animated instances pop at edges | stale or undersized bounds | recompute or conservatively expand bounds |

## Materials and lifecycle

| Failure | Cause | Fix |
|---|---|---|
| translucent object looks black | material/environment mismatch | validate opaque lighting first, then add transmission |
| glow hides the shape | postprocessing compensates for weak geometry | fix silhouette, emission mask, and lighting order |
| GUI change compiles shaders repeatedly | node/material graph rebuilt per input | keep graph stable; update uniforms |
| memory grows after strokes are removed | geometry/material/event leak | implement and call `dispose()` |
| effect works in one renderer only | untested TSL/WebGPU version assumptions | inspect installed version and validate a minimal scene |

## Recovery order

When several failures appear, disable postprocessing and animation, render one instance with a neutral material, validate coordinates and frames, validate deterministic layout, then reintroduce population, fields, material complexity, and postprocessing one layer at a time.
