# Attention & Gaze Director

A courier needs to see the next ledge before finishing a vault. A photographer on the same roof may want the windcatcher to stay still. The first question is whether the person has asked the camera to help. A manual look or a reset is strong evidence. A landmark merely entering the frustum is weak evidence.

## Separate aim, travel and interest

Record the accepted heading, velocity, eye pose, current subject, next reachable opening and visible horizon on a common clock. Start with a heading-only control. Use a moving body's final local attachment transformed to world space when the body is the subject. When the goal is to pass under a bridge, track the usable aperture. A bird crossing that opening should rarely inherit focus.

Project both sides of the aperture through the final view. Check the narrower margin after safe areas and critical overlays. Forecast over the time the player can still correct. A soft look toward the exit is useful only while it keeps this margin and improves early recognition. Bound the offset in angle, expire it when the target goes behind the eye and avoid reselecting competing candidates every frame. A consistent target ID and a brief preference for the incumbent can prevent flicker. A deliberate reversal should override that preference immediately.

## Change one cause

- If the player wants to see around a column, move the eye to expose parallax and check near collisions. A wider lens from the same blocked point may only shrink the opening.
- If the opening is visible but a portrait crop clips the edge, test framing with the same eye and bearing. Protect the touch region.
- If the wing banks and the horizon follows twice, compare body roll and the camera parent. Remove inherited motion before tuning damping.
- In reduced motion, retain the steering reference, use a stable bearing cue and permit a fully manual view. Compare the same warning and control timing.

Repeat from each side, pause at the fork and re-enter under a lower frame rate. Compare time until both edges are usable, overshoot, corrections and reported comfort. An observer can dislike a mathematically stable view. If acceptance is late in both runs, inspect [camera control](camera-control.md). If only the label slips, use [Spatial Information](spatial-information-director.md). For a directed take agree exactly when the play camera resumes ownership.
