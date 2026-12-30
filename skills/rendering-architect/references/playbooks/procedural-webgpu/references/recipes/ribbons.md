# Recipe: ribbons, trails, and cloth-like strips

## Representation

Use an arc-length centreline with a width profile and a transported lateral frame. Build a grid with two or more vertices across width when deformation, folds, or lighting matter. Use particles or a line only when the effect is genuinely thin.

## Pipeline

1. Capture or generate the centreline in the intended space.
2. Resample at uniform distance and compute tangent/side vectors.
3. Generate stable longitudinal and lateral coordinates once.
4. Deform vertices from a shared spatial field and per-ribbon phase.
5. Reveal with a distance mask; vary width and color from stable parameters.
6. Use double-sided or corrected winding only when required by the visual.

## Controls

Width, wave amplitude, speed, opacity, and reveal should be uniforms. Resolution, segment count, and topology are layout controls.

## Watch for

Fast turns can twist the frame. Use parallel transport or a constrained up vector. High transparency and screen coverage can dominate cost. Avoid evaluating an object-local field when the ribbon should move through a world wind field.
