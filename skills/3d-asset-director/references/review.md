# Measure, critique, correct

Use a fresh directory per trial. Run commands from the skill root, with O set to a scratch output directory. Use Python 3.10+ and install NumPy and Pillow only where appropriate for visual measurements. Other mesh commands use the standard library. Never silently treat an unavailable visual check as passing.

## Engineer the reference

1. Establish one measured baseline and a shared datum. Make separate front, side, top and optional back files. Example generation prompt — “One orthographic right elevation of the original object, camera at +X looking toward its origin, Y up, front pointing left. Entire outline, constant scale, plain white, no shadows, no lens perspective. Keep every joint on the supplied construction lines.” Repeat with the correct camera for each view. A generated view is a hypothesis. For characters use relaxed A-pose, hands empty, named left and right markers and consistent hair, garments and scale.
2. Prefer real dimensions to image inference. Put the same physical points in each visible view. Copy assets/views.json and record image coordinates from the top left, baseline endpoints, true length and projection of the *same* 3D origin. Run `python3 scripts/vision.py calibrate views.json landmarks.json --tolerance .003`. The example permits 3 mm difference. Inspect metres per pixel and contradictory axes. A missing coordinate stays unknown. Resolve conflicts from a reliable length or an additional view before building. For perspective lenses match a real camera with landmarks, or rectify a known plane only. Do not assume a single depth from pixel width.
3. Set acceptance tolerances from uncertainty, construction clearance and the closest actual screen size. Keep design anchors independent of the implementation. For revisions use a known-good reference. A self-comparison tests repeatability only.

To align an external axis-aligned silhouette to a rendered camera, first resolve conflicts, then run `python3 scripts/vision.py register photo-mask.png front views.json frame.json registered.png --channel dark`. Supply the calibration input with its original pixel datum and the locked camera from project. This resamples a measurement mask, preserving the known scale. It cannot recover depth, lens distortion or rotation. Allow for pixel quantization and compare on the common grid.

## Produce registered views

```sh
python3 scripts/vision.py project "$O/ref.glb" "$O/reference"
python3 scripts/vision.py project "$O/test.glb" "$O/candidate" --frame "$O/reference/frame.json"
python3 scripts/vision.py compare "$O/reference/front.png" "$O/candidate/front.png" "$O/front" --iou .98 --px 3
```

Projection reads meshkit GLB only. It produces exact triangle coverage rasterized into binary silhouettes, with one fixed square camera scale for front, side, back and top. Use --only PART on both projections to isolate occluded components. Reuse the frame between trials. Positive Z points toward the front camera. Top has positive Z down. Fail on clipping. For arbitrary assets, export registered object masks from the native renderer at the same frame, scale, seed, time, camera and resolution. Compare only corresponding pixels. Disable motion blur, shadows and post-processing for masks. Inspect lit beauty renders separately. Use fixed exposure and matched perspective for those.

Compare accepts any aligned pair of PNG masks. Foreground defaults to light. Use --reference-channel dark for dark on white or --candidate-channel alpha for transparent renders. Supply --mpp for metres per pixel from calibration or frame span divided by pixel size. Optional --density-min .8 implements the article's occupancy heuristic for comparable masks. This is candidate foreground fraction within its box divided by the reference fraction. It is unreliable under different lighting or unrelated silhouettes. Set thresholds per task. Compare each required view in a loop that retains failed evidence.

Select the distance criterion before a run. The default --metric rows gates the maximum horizontal envelope shift and landmark drift, useful for profile widths and component alignment. For arcs, hair, handles or near-horizontal tangents, a one-pixel vertical difference may shift a row intersection many pixels. Use --metric contour to gate the symmetric Euclidean Hausdorff distance between boundary pixels instead, retaining row and landmark diagnostics. The IoU and optional density limits apply in either mode. SciPy accelerates contour measurements and is needed above 50 million boundary point pairs. Calibrate thresholds on a separate example and retain the original report when diagnosing a mismatch.

Inspect metrics.json, reference.png, candidate.png, difference.png. Coral marks missing area and cyan excess. IoU measures overlap, the largest row envelope shift locates local errors, and silhouette extrema plus centroid are automatic geometric landmarks. Label anatomical joints separately. Top/bottom and side extrema can jump between equal peaks. Check the actual masks. A low error at one view says little about an obscured surface. For artifacts under several pixels, inspect a higher resolution and reproject to real size.

## Independent critique

Use this workflow for important changes without creating another project review cycle. Prepare a short neutral brief with the target, measured scale, views, tolerances and constraints. Keep diagnostics, previous opinions and builder code out of the initial review. Use `python3 scripts/review.py pack "$O/packet" brief.txt --view front "$O/front" --view side "$O/side"`. The command prints the manifest digest. Include additional raw lit views in the critic's context when available. Keep each trial distinct.

When delegation is available and authorized, give a fresh reviewer only the packet and necessary raw views. Otherwise do a separate self-review, disclose that limitation and record self-review. The checker cannot certify reviewer identity. The critic should inspect the reference and candidate before metrics. Ask for evidence against the brief and a concrete measurement for each fix. Return at most five actionable discrepancies in a JSON file outside the packet.

```json
{
  "packet":"SHA256 of manifest.json",
  "mode":"independent",
  "inspected":["front","side"],
  "decision":"revise",
  "findings":[
    {"view":"side","severity":"major","location":"rear bracket","evidence":"underside 6 px above mount","fix":"move bracket down by 6 px at reference scale","retest":"gap at rest and full travel"}
  ]
}
```

Use accept, revise or blocked and blocker, major or minor. Run `python3 scripts/review.py check "$O/packet" critique.json`. The command rejects altered evidence, skipped views, failed thresholds and unresolved major defects. For the next trial include retests as one result string per prior issue in order and pass --previous old-critique.json. Correct the highest impact cause in the source. Rerender matching views plus an untrained angle. Retain new references only when the brief changes. Report open defects at the review cap. Preserve reliable fixes in the project's local rules or tests within scope.
