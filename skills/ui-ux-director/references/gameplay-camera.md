# Play Camera Director

The player loses the next opening, feels detached from the body, or experiences motion discomfort during continuous play. Use the Perception Director decision (`perception`) in Experience Design (`ui-ux-director`). Keep its existing view-only authority and evidence requirements.

Check [camera control](camera-control.md) first if steering itself may be missing. Replay a fixed host trajectory and compare the same lens with and without heading damping. Identify the instant the exit disappears. If the view trails a reversal, reduce heading lag before widening the lens. If the silhouette clips on tall screens, solve framing before adding bank. Keep the horizon as a steady reference where motion sickness is likely.

Separate velocity, body attitude and gaze. A bird in rising air can climb with a level nose; couple only enough roll to explain the turn. Reset springs after relocation, teleport or pause. Compare portrait, landscape, abrupt reversal, low frame rate and reduced motion. Reject any view change that shifts contact timing or hides a landing.

For authored cuts, photo modes or directed shots, hand off explicitly to Cinematography Director (`cinematic-camera` in Visual Studio) and verify that input, projection and camera ownership restore cleanly on exit. Deliver paired frames with exit visibility and subject bounds.
