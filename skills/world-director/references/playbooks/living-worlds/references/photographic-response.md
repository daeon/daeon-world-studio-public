# Photographic lighting and responsive atmosphere

Engine-neutral transfer from Felix Yang's MIT Vitrine [rendering skill](https://github.com/felixpy/vitrine/blob/main/skills/vitrine-threejs-webgpu/SKILL.md), [hybrid light transport](https://github.com/felixpy/vitrine/blob/main/skills/vitrine-threejs-webgpu/references/hybrid-light-transport.md), [controlled comparisons](https://github.com/felixpy/vitrine/blob/main/skills/vitrine-visual-qa/references/controlled-comparisons.md) and [soundscape](https://github.com/felixpy/vitrine/blob/main/skills/vitrine-soundscape/SKILL.md). MIT notice: https://github.com/felixpy/vitrine/blob/main/LICENSE. Adapt to installed runtime, target art and devices; no default migration.

## Observe before increasing fidelity
Match reference and candidate scale, lens, time, source size, direction, exposure, color space and output. Look at the reflected line, contact shadow, thin edge or gradient that reveals construction. Use one cause and anticipated response. Light source angular size changes penumbra even at same position; exposure may hide a change. Compare fixed exposure then vary separately. Distinguish texture albedo from baked outgoing light. Moving parts require live contact or a valid dynamic approximation; test removed occluder so baked shadow cannot mislead.

## Build one optical relationship
For architecture: source opening → path through air → receiving surface → local bounce. Establish coherent direct sun/sky and a believable diffuse contribution before expensive transport. Record which approximation captures off-camera contributors, what is baked and what changes with motion. A static irradiance cache cannot represent a changed partition; invalidate or use live response where necessary. For historical subjects, keep geometry/reference provenance explicit; plausible atmospheric behavior is not proof of reconstruction accuracy.

For media: trace optical depth, not arbitrary opacity per sample. In a homogeneous step transmittance T=exp(-sigma_t*distance) with sigma_t in inverse length. Keep physical units and integrate independent of sampling density. If approximating multiple scattering, label approximation, compare a finer reference and check near/far depth transitions, view motion and shadow. Standard fog gradient may be enough; compare actual route at matched exposure and use cheaper half-res/depth-aware alternative if appropriate.

For water: reflect sky and scene where geometry/view allow, transmit with absorption over path length, keep wave slope and normals stable at varied footprint. Caustic patterns track a source and receiving surface; no emissive decoration through opaque obstacles. Compare shoreline depth, grazing horizon and moving submerged objects; use cheaper approximations on low tier but preserve visible navigation and any simulation-driven signal.

## Time and acoustics
Use host time/seed and state. Let wetness recover slower than first rain response and wind gust shared across vegetation, spray and audio. For coherent response, derive separate attack/release smoothers (exponential rate in inverse seconds). Avoid per-effect wall-clock timers that desynchronize pause/replay. In a space let listener direction and acoustic access change with openings; use Game Audio's filters and cue graph. Keep sound placement distinct from authored sound and state. No render-dependent reward.

## Proof
Choose one matched condition, predicted affected region and unaffected control. A/B/A repeats expose state drift; add withheld angle, normal-speed route and transitions both directions. Reset stale history on cut/disocclusion; compare prior vs settled frame. Compare actual hardware median and p95, first load and low tier, resource disposal and replay. Report visual evidence independently of frame pacing and user preference. A still cannot prove motion or acoustic continuity. No automatic pass from clean console or forced ray tracing. A cheap fallback is valid only if the intended visible/audible cue survives.

## What does moving the camera reveal?

A slow sideways move lets a nearby mast slide across a distant headland. That separation helps a viewer judge the harbor’s depth. A lens zoom from the same position enlarges the view while leaving the mast aligned with the headland. Choose the zoom when a distant detail deserves attention and the relative positions already read clearly. In a steering view, preserve the operator’s control and let the boat supply the movement.

Compare both shots at the same final headland size. Watch where the mast crosses the harbor entrance. If it hides the turn just as steering matters, change the framing or hold the view. For reduced motion, try a still angle with a clear gap between mast and entrance.
