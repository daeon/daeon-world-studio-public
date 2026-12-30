# Volumetric Rendering

Begin with a point the observer must pass. Can a graded horizon and layered haze describe it? Entering a storm, receiving a moving shadow or crossing a clear gap between cloud decks may justify sampling a volume.

## One medium, three different failures

| Observation | Discriminating comparison | Likely repair |
|---|---|---|
| A ridge vanishes in clear air | Hold exposure fixed, toggle atmospheric extinction only | Check world units, ray length, reconstructed depth and whether fog is applied twice |
| The sky looks heavy but sunlight stays flat | Track an isolated weather texel and its projected shadow through noon | Share light direction and coverage, then account for sun angle and altitude |
| Clouds leave a second outline after banking | Repeat the camera turn with history weight zero | Inspect reprojection and disocclusion before raising step count |

Sample the physical weather field in its declared coordinates. Wind may differ by altitude. Convert metres per second into texture offsets using repeat distance, sign and basis. Hold observer position fixed while reversing wind. Doubling travel speed should change relative flow, without automatically advancing the solar clock.

## Spend samples where the player enters

Intersect the ray with occupied intervals and clip to opaque depth. March front to back, accumulating scattered light with remaining transmittance. Use exponential extinction so halving the step does not double opacity. Skip empty gaps. Evaluate early termination against a thin bright opening. A single mean depth can hide separation between two banks. Check a clearing using two layers before trusting that shortcut.

Try reducing shaft work, fine erosion, ground bounces or shadow coverage individually. Compare an entering, immersed and exiting shot. Rebuild or reject stale history on a cut, resize, discontinuous time change or unsupported frame transform. Switching quality should leave the physical wind and hazard unchanged. For gameplay-critical visibility check a fallback through the same obstacle.

**Study.** [Cloud history](https://github.com/takram-design-engineering/three-geospatial/blob/b012ad06d858fc035d88aacfd73f092f93c994e4/packages/clouds/src/CloudsPass.ts) and [quality choices](https://github.com/takram-design-engineering/three-geospatial/blob/b012ad06d858fc035d88aacfd73f092f93c994e4/packages/clouds/src/qualityPresets.ts). Use [image composition](image-pipeline-architecture.md) when the error follows transparent surfaces.
