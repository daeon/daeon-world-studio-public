# Controlled review

Use the host's actual renderer and the shared stage/evidence tooling under `scripts/` when supported. Prefer a local adapter rather than requiring a project to migrate frameworks. Inspect tool help and read-only interfaces; don't expose diagnostic controls on a public production build unnecessarily. Preserve scene state before testing and restore or use isolated instances.

## A/B/A protocol

1. State the disputed claim and observable effect. Set named camera, viewport, display transform, seed, initial simulation state and relevant input history.
2. Capture A at one or more times, including the transition if relevant. Save actual backend and capture context.
3. Apply one candidate variable; repeat initial state and inputs for B. Capture the changed and control regions.
4. Reset through the identical action path for A2. Measure drift between A and A2 before interpreting A/B. Nonzero drift can arise from nondeterminism or incomplete reset; label the comparison limited or repeat under controlled conditions.
5. Compare on an unseen camera, light or action outside the tuning set. Include ordinary speed and intended output size. Visual judgement is separate from numeric drift or frame timing.
6. Give a specific flaw, location and correction owner. Retest the original flaw and an unaffected requirement. Reject improvements that work only under tuning conditions.

## Diagnostic examples

| Symptom | Observational discriminator |
| --- | --- |
| Flat relief | Sweep a strip source; test highlight continuity, actual profile and shadowed depth under equal exposure |
| Floating asset | Render close near contact, then reverse angle and pose extremes; inspect grounding and actual collision separately |
| Stale response | Reset and compare A2, then excite and release identical stimulus; track surface-bound change versus screen-space history |
| Artificial water | Compare tide/wave state, grazing and steep view, refraction or optical depth; inspect wake/contact timing against simulation |
| Shimmering hill | Compare at live speed, not only pause. Isolate material frequency, mip/LOD, temporal filtering and display scaling |
| Slow mobile | Distinguish cold start and live pacing, backend and quality; viewport emulation cannot prove phone hardware framerate |
| Overworked stylization | Judge silhouette and visual rhythm against intended style, not photograph; remove competing highlights rather than raising fidelity dials |

For cinematic delivery, use actual frame rate and mastering targets only when requested; stepped frames don't measure live responsiveness. For sites and interactive worlds compare normal HUD, controls, portrait width and reduced motion or audio as appropriate. Review one least forgiving real view and one ordinary view; close crop is diagnostic, not proof of what a visitor can see.

## Evidence record

Record build/version, source reference and rights, camera/FOV, viewport, backend, state and seed, timing, settings, intended observation, A/B/A comparison links, held-out condition, unaffected control, performance scope, observer verdict, unresolved limits, and the decision owner. Report unavailable evidence explicitly; green console and static image audit are not adequate for a photoreal sign-off. The legacy world-check capture and slop checklist can be used if installed and suitable.
