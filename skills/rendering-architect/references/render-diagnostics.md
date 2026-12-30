# Render Diagnostics

Use with Rendering Architect when a change survives in state but disappears on screen. Start with the last image that a player could use. Hold tick, lens, viewport, internal size and exposure constant. Record requested settings beside the path that actually ran. A missing attachment needs a different repair from a valid dark frame.

## Find the first broken boundary

| Experiment | Interpretation | Next decision |
|---|---|---|
| Inspect flat colour, depth and ID at a disputed pixel | Missing in all three suggests a bad transform or culling | Check pose bounds and origin before changing lighting |
| Toggle the second view while freezing the first | Only the combined frame changes | Split history keys and test target aliasing |
| Freeze exposure while the camera crosses a door | The surface returns but the transition remains harsh | Tune adaptation and inspect the first actionable frame |
| Restore the previous pass with its inputs held fixed | An image returns only on one device | Check actual attachment support, sampling and fallback |

## Make compatibility explicit

Declare the pass inputs and outputs in draw order. The Simulation Lab checker in Verification Studio, replay playbook, `scripts/observations.mjs`, reports missing resources, unsupported features, feedback, conflicting passes, unresolved multisampling, compute on other paths, invalid history and a missing or repeated presentation transform. Name an imported input with an explicit source pass. Declare single-sample consumers and write a resolved resource after resolving. For a cut, verify a reset actually occurred. A clean declaration still needs shader compilation and a moving capture.

Prefer separate history for a reflection and the main camera. If allocation fails, keep a valid earlier view or use an authored probe. Exercise the fallback when the subject moves off screen. Restore automatic exposure and confirm the change still helps. CPU encode time, GPU timestamps and display intervals answer different questions. Label unavailable data and keep readbacks out of timing runs.

Return the earliest failed boundary, the smallest alternative that preserved the protected cue, its cost and a reverse-view counterexample. Use [Image Pipeline Architecture](image-pipeline-architecture.md) only when the topology must change.
