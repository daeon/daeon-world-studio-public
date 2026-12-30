# Mobile Ergonomics Director

A well-sized button can fail while the other thumb holds a turn. Reconstruct the grip at commitment. Mark the visible target, its hit region, finger pad, destination and the system gesture edge on the same viewport. Consider reach, occlusion and simultaneous ownership separately.

For a one-handed flight compare a reachable landing control with a tap on the ledge. The direct gesture has spatial meaning but can cover a small perch. The fixed control can steal steering. Hold speed and approach constant, reverse hands and rotate mid-drag. Log pointer identity, capture, cancel, release and the next accepted heading. If a held turn persists after interruption, hand it to the input owner. Moving the button cannot clear a latched axis.

Use [auditLayout](../scripts/player-experience.mjs) with measured CSS rectangles after safe insets, zoom and OS bars. Supply task-specific hit minimum, protected rectangles and a reach radius measured from the grip. The circle screens target centers. It cannot measure strain. Check pressed and expanded states, alternate layouts and the smallest useful target on hardware. Never move a live control under a finger. A larger invisible target that overlaps brake is a regression.

If the problem happens only at speed, compare time from first usable cue to last safe action. An earlier cue may recover more decisions than a larger control. Keep a non-pinch path and respect the player’s saved hand preference independently of text direction.
