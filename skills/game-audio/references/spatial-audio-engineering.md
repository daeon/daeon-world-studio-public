# Spatial Audio Engineering

Which sound changes the next decision, and where should it appear? Compare a fixed source, a moving source and a turning listener. An exterior chase camera may need a listener near the actor for threat timing and a separate camera-relative mix for scenery. Declare that choice before measuring distance falloff.

## Why a warning vanished

Follow the accepted host ID, eligibility, requested playback ID, confirmed start, spatial updates and end. If admission succeeded but the listener misses the cue, solo the critical band before increasing level. Reduce competing chatter, vary entry times or reserve a brief space. If the event is late even in silence, fix scheduling or ask the encounter owner to reconsider lead time.

A recycling pool can grow while sounds play. Budget active voices explicitly, including pending starts. Use per-category limits, deduplication and a stable priority rule. A nearby warning may replace distant texture. Give equal-priority loops hysteresis. Stop or fade a displaced voice and release its handle, accounting for overlap during fades. Release on failure, stop and end. Keep a continuous synthesizer where engine load or wind requires ongoing modulation.

## When the world jumps

Project both endpoints through one frame. A smoothed listener and an immediate source can sweep across the head during a rebase. Try positions relative to a listener at zero. If rotating vectors into head space, leave the listener orientation fixed. Test left, right, above, behind and a 180° turn.

After a gesture, confirm playback success or handle rejection. On interruption, invalidate pending callbacks, map the simulation tick to the resumed audio clock and reconcile desired loops exactly once. Expire stale impacts. A mute can still advance the host. A seek may deliberately replay a fresh event epoch. Check actual Web Audio spatial support before trusting an HTML media fallback.

**Evidence.** A mock proves scheduling. Test on headphones and a small speaker, then mute. If an important directional warning collapses, ask Experience Design for an independent cue. Study [Howler allocation and unlock](https://github.com/goldfire/howler.js/blob/1d3053576a860e9854645493ad6c4a72c6cc6e45/src/howler.core.js) and [listener and source handling](https://github.com/goldfire/howler.js/blob/1d3053576a860e9854645493ad6c4a72c6cc6e45/src/plugins/howler.spatial.js).
