# 8849 · Can a player trust the ridge?

A pilot sees a saddle through blowing snow. The pilot banks, the wing clears the visible lip, and the game reports a collision. Start with the signed gap along the swept wing. Changing the camera can hide the discrepancy while leaving every later attempt unfair.

The [public experience](https://yidakra.github.io/8849/) credits measured elevation, satellite cover and scanned materials. Its [source](https://github.com/yidakra/8849/tree/main/js) connects reconstructed relief in world.js with contact in skier.js, shadows in render.js, local traces in gear.js, synthesized sound in audio.js and chapter timing in game.js. The resolution probe in main.js can undo an ineffective reduction. These observations motivate original comparisons. No runtime measurements, artwork, terrain data or source code from the game are included.

## Choose the earliest broken prediction

- [Geological Reconstruction](../../world-director/references/geological-reconstruction.md) — A coarse survey erases saddles that determine the route.
- [Atmospheric Simulation](../../world-director/references/atmospheric-simulation.md) — Wind moves snow east but a stationary haze boundary hides the exit at every altitude.
- [Adaptive Performance Controller](../../visual-critic/references/adaptive-performance-controller.md) — Lower resolution makes the ridge blurrier while late frames persist.
- [Embodied Camera](../../game-dev-techniques/references/embodied-camera.md) — Wingbeats feel disconnected from lift even though steering responds immediately.
- [Surface Memory](../../game-dev-techniques/references/surface-memory.md) — Old tracks appear on untouched sand after crossing a streaming boundary.
- [Procedural Soundscape](../../game-audio/references/procedural-soundscape.md) — A bird in a tailwind sounds faster than the same bird in still air at equal airspeed.
- [Journey Director](../../world-director/references/journey-director.md) — Taking a shortcut makes the guide describe a ridge already behind the player.
- [Physiological Simulation](../../game-dev-techniques/references/physiological-simulation.md) — Repeated short climbs exhaust a creature even after a long sheltered rest.

## Test transfer

For Damavand, hold the crater profile fixed while adding small gullies. Over Shahdad, compare wind-aligned fins against isotropic detail at the same triangle budget. On Hormuz, ask whether exposed strata already identify a ridge before adding relief. For a rooftop race, substitute a parapet for the crest and inspect the landing from both directions. In every case preserve the simplest variant that supports the intended choice.

[Run the ten phases and twelve comparisons](../../visual-critic/references/playbooks/replay-verification-director/references/descent-lab.md).
