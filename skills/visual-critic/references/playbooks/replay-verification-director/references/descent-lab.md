# Descent Lab · Which cue failed first?

Serve this scripts directory locally with `python3 -m http.server 8080 --bind 127.0.0.1 --directory scripts` from the playbook. Open [descent.html](../scripts/descent.html) at http://127.0.0.1:8080/descent.html to read back the vertex shader, inject an error and export either sample set.

Run `node scripts/descent.mjs` from this playbook with Node 22+, or `python3 -B tools/world_studio.py descent` from the repository. [Reference models](../scripts/descent-model.mjs) are independent of a game engine. Each comparison accepts a control and rejects a specific mutation. The extra assertions cover reserve integration, reduced motion, free exploration, invalid inputs and cue protection. A pass establishes sensitivity only for these fixtures.

| Phase | Controlled variation | Production check that could overturn the result |
|---|---|---|
| 1. Reconstruction | Flatten a four-segment crest with fixed endpoints. | Use an independently surveyed section. Check saddle connectivity and both sight lines. The toy profile is analytical. |
| 2. Contact | Perturb one float sample by 25 cm. | Read actual vertex heights back at the same world coordinates including negative tiles, seams and LOD transitions. Inspect swept contact separately. |
| 3. Air | Insert an extinction discontinuity on a continuous ascent. | Lock exposure, sample a distant target and reverse the flight. A real cloud edge may justify a sharp transition. |
| 4. Temporal stability | Unsnap a shadow projection and reuse exposed history at 1–64×. | Inspect moving edges in aligned frame sequences. Clear history on camera cuts. Reject disoccluded samples before blending. A speed multiplier alone cannot predict screen motion. |
| 5. Performance | Compare responsive, flat and drifting timing windows. | Warm the same path and alternate baseline, lower cost and restored baseline. Repeat in reverse order. Revert a losing probe and hold the tier during transitions. |
| 6. Camera | Drive a reversal at 30 and 120 Hz with correct and fixed integration steps. | Preserve input timestamps. Compare gaze recovery, aim error and comfort with motion disabled. |
| 7. Audio | Replace relative airflow with ground speed. | Feed the optional windVoice a user-enabled context and a gain-limited bus. Stop on teardown. Check masking and silence with listeners. |
| 8. Memory | Reuse a negative cell after wraparound. | Verify trail decay and memory under repeated jumps. Use separate grids per surface. Save navigational marks outside the cache. |
| 9. Journey and exertion | Skip two markers, reverse and restore. Drop remembered crossings in the fault. | Test free travel and equal-work recovery on different clocks. The reference returns only the final crossed cue. Persist host facts before issuing rewards. |
| 10. Endurance and fallback | Inject a slow final minute and a false float-target capability. | Test the intended hardware for at least 20 minutes. Validate framebuffer completeness, use LDR if float targets fail and supply a navigable map when WebGL2 is unavailable. |

## Bring independent measurements

Use `node scripts/descent.mjs --parity samples.json` with rows like `[[0.5,100,100,8,108]]`. Each row supplies normalized position, left and right elevations, relief and observed GPU height in metres. With terrainGLSL capture the final displaced height using transform feedback. For a custom terrain kernel replace the CPU oracle too. The example fails above a 2 cm maximum residual. Choose a tighter bound where contact depends on finer clearance. Never generate both columns from the same CPU function for a GPU claim.

Use `node scripts/descent.mjs --frames intervals.json` with consecutive foreground frame intervals in milliseconds such as `[16.6,16.8,33.3]`. Preserve long frames. Record device, browser, refresh rate, battery mode, tier changes, route, build and thermal conditions beside the capture. Separate hidden-tab gaps into different runs. The report includes overall percentiles, fraction above 16.87 ms and worst full-minute p95. Short runs cannot establish sustained pacing. Inspect the final partial window in the raw trace too. Compare repeated routes on real devices before accepting a quality change.

The [study](../../../../../game-director/references/descent.md) explains how to choose a control. No renderer, audio device or physical phone is exercised by the default run.
