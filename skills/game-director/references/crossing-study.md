# Ridge crossing · 5.2

A distant traveler should reach the bend with enough time to choose a path. If the traveler disappears, decide whether the event occurred, whether the right data arrived, whether it reached the picture and whether it was understandable. Keep the host in charge of consequences and let each observer test one boundary.

## The ten changes

| Question | Where to look | What can falsify the improvement |
|---|---|---|
| 1. What reached the frame? | Render Diagnostics, inspect and validate | A valid pass graph with the wrong visible surface |
| 2. Can a run reproduce the defect? | Autonomous Playtesting, play and compare | Same endpoint after an extra event |
| 3. Which cost can shrink? | Adaptive Quality, governor | Resolution falls while CPU poses remain the bottleneck |
| 4. Is the weather believable? | Environmental Consistency, atmosphere | A sheltered patch floods or a seek changes drift |
| 5. Which geometry matters? | Perceptual Geometry, detail | A critical notch vanishes on a distant ridge |
| 6. Which arrivals should wait? | World Streaming, stream | An old token publishes after a reverse turn |
| 7. Which movement can skip updates? | Procedural Rendering and Motion, crowd | A shortcut delays the supporting pose or duplicates a root event |
| 8. Which passes can coexist? | Render Diagnostics, pipeline | Stale temporal history after a cut or missing resolve |
| 9. Can the checks fail? | Simulation Lab, crossing-lab.mjs | A deliberately faulty condition stays green |
| 10. Does the method draw? | Ridge crossing, ridge.html and ridge.mjs | The browser silently chooses the fallback |

For a single diagnosis use the narrow named capability. For a repeatable experiment select Verification Studio, Replay & Verification Director, `references/playbooks/replay-verification-director/references/lab.md`. Its adjacent scripts include a portable policy library and a small interactive renderer. The reference scene uses CPU projected triangles, depth-tested WebGPU shading and a painter’s algorithm fallback. It demonstrates the tradeoffs. It makes no claim of game integration, photorealism, driver parity or mobile speed.

## Source observations and departures

Studied [RaySynapse](https://github.com/georgevibing/raysynapse) at [32c3df6](https://github.com/georgevibing/raysynapse/tree/32c3df6533b6d840f5e05ccd34e5cd9bac03b2d3). The following are independent experiments. No renderer dependency is required.

- [District](https://github.com/georgevibing/raysynapse/blob/32c3df6533b6d840f5e05ccd34e5cd9bac03b2d3/examples/district/check.mjs) tests repeated arrivals, multiple views and equivalent poses. Its useful question is whether one view changes another. Identical pixel thresholds across unrelated drivers would hide the distinction between arithmetic drift and a missed cue.
- [Meridian](https://github.com/georgevibing/raysynapse/blob/32c3df6533b6d840f5e05ccd34e5cd9bac03b2d3/examples/meridian/README.md) spends on nearby materials and approximates distant scenery. Cross a beam and fly sideways before reusing a courtyard trick in a flight scene.
- [Weather](https://github.com/georgevibing/raysynapse/blob/32c3df6533b6d840f5e05ccd34e5cd9bac03b2d3/engine/render/weather-sky.hpp) and [terrain](https://github.com/georgevibing/raysynapse/blob/32c3df6533b6d840f5e05ccd34e5cd9bac03b2d3/engine/render/terrain.hpp) motivate consistency tests. Local shelter, intentional showers and contact patches deserve explicit exceptions.
- [Browser tuning](https://github.com/georgevibing/raysynapse/blob/32c3df6533b6d840f5e05ccd34e5cd9bac03b2d3/examples/starter/template/host/web/support.js) illustrates a practical trap. A strict threshold above 25 ms misses exact 40 Hz cadence. Resetting on every long interval can erase repeated stalls. Use the target cadence, explicit visibility and measured cause.
- [Feature combinations](https://github.com/georgevibing/raysynapse/blob/32c3df6533b6d840f5e05ccd34e5cd9bac03b2d3/docs/features.md) show why a switch being present is insufficient. Build a compatibility table from actual resources and commissioned variants. Keep each backend’s real constraints local.

## Transfer cases

On a mountain flyover, compare the silhouette at two heights before refining terrain. For a buggy, stress wheels crossing a seam during a late page arrival. For a street crowd, turn back while agents enter and count the first actionable cue. At a monument, walk from glare to shade twice with different exposure histories. In a village, revisit sheltered and exposed paving after a shower. These are experiments to run in the target game. A successful example is evidence only for its own setup.
