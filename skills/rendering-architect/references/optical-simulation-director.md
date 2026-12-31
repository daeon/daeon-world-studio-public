# Optical Simulation Director

An eagle passes in front of a hot valley. If both the leading feather and distant ridge wobble together, the image suggests that the observer is inside the disturbance. That could be correct for a wet visor. It is unlikely for a heat plume several metres beyond the wing.

## Decide which rays can change

Start with one straight background edge crossing the proposed region and a moving foreground card. Save an undistorted view, a coverage view and the final view. For a solid lens use the projected aperture, frame and visible front surface. For a volume use only the valid segment in front of the background and behind the eye. Stop at opaque depth. Compare distances in consistent units. A lens effect belongs to the eye only when its mounting and movement justify that.

A screen-space offset can pull a foreground pixel into a valid ray even when the original mask is correct. Validate the displaced sample against depth, bounds and coverage. Fall back to the clean source or reduce the offset near unsupported regions. For nested glass, check which layers were actually rendered in the source. A second sample of the same flat colour cannot reveal a missing background. Treat a colour fringe as a separate hypothesis and compare with a quiet centre.

## Choose the cheapest convincing cue

On Hormuz, test a narrow moving water highlight before paying for a transmission pass. In Shahdad, compare surface-aligned heat with world-aligned air moving over the same surface. A terrain UV ripple climbing a cliff with the camera can make hard rock look liquid. If a physical bend is essential to a puzzle, preserve a lower-cost equivalent or a clear alternate cue through a quality change. If the bend is purely atmospheric, dropping it can be the most truthful option.

Inspect both sides of the line during entry, at a grazing angle, while the foreground crosses and after exit. Repeat with the near plane changed and the cheapest tier active. If the clean image already loses the object use [Visibility Intelligence](visibility-intelligence.md). If the wrong layer persists only after a fast turn, inspect temporal history. A mask test detects leakage. Judging plausible glass or heat still needs the delivered image.
