# Planetary Rendering

Use when the player relies on a real bearing, horizon, height, or change of light over distance. Geospatial World Director owns the mapping. The renderer consumes the result. A courtyard with a painted mountain can usually use a local sun and a well placed silhouette.

## A summit lines up but the route bends

Fix two non-collinear anchors and a surveyed height control. Record source resolution, datum, attribution, uncertainty, angle unit, time zone and the visual promise. An ellipsoid height and an elevation above mean sea level need a documented geoid adjustment to be comparable. With unknown datums, bracket the offset and avoid promising exact clearance.

1. Transform geographic coordinates to Earth-centred Earth-fixed metres. Subtract the local origin in high precision before projecting onto east, north and up. For a right-handed Y-up scene a useful mapping is east, up, negative north. Validate it with unit basis probes, especially for a model with a different forward axis.
2. Transform directions through the same rotation without the translation. Derive the sun once per world instant, then compare shadow direction on flat ground with a known heading. At high latitudes guard the degenerate east axis. A small bounded site rarely earns a moving origin.
3. If nearby edges jitter with distance from the origin, recenter a test view. An improvement suggests precision loss. A fixed vertical error points to elevation reference or sampling. If only a cliff face shimmers, inspect depth range and coplanar geometry before moving the world.

## Stationary shift

At a constant Earth position, change the local frame. Re-express contacts, previous poses, emitters and listener-relative vectors in one revision. Rotate velocities when the basis changes. Preserve authoritative global locations. Reproject optical history only when both matrices are known. Otherwise discard it. A stationary point must not earn a metre of travel. Check the reverse flight at low and high speed with terrain detail disabled separately.

**Study.** Takram’s [ellipsoid frames](https://github.com/takram-design-engineering/three-geospatial/blob/b012ad06d858fc035d88aacfd73f092f93c994e4/packages/core/src/Ellipsoid.ts) and [celestial directions](https://github.com/takram-design-engineering/three-geospatial/blob/b012ad06d858fc035d88aacfd73f092f93c994e4/packages/atmosphere/src/celestialDirections.ts) supply frame math. Choosing accurate terrain and preserving a navigable sightline remain project decisions.
