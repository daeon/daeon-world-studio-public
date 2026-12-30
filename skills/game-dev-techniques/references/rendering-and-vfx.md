# Rendering and VFX

## Contents

- [Choose the visual contract](#choose-the-visual-contract)
- [Camera and readability](#camera-and-readability)
- [Technique selection](#technique-selection)
- [Implementation recipes](#implementation-recipes)
- [Foil and masked highlights](#foil-and-masked-highlights)
- [Transparency and ordering](#transparency-and-ordering)
- [Budgets and degradation](#budgets-and-degradation)
- [Failure diagnosis and proof](#failure-diagnosis-and-proof)
- [Sources and attribution](#sources-and-attribution)

## Choose the visual contract

Start from the information players must perceive, the target hardware, and the chosen art direction; select the cheapest adequate representation.
Write down camera range, minimum readable object size, color pipeline, transparency policy, target frame time, and intended quality settings before building effects.
Separate authoritative simulation from rendering: visual trails, particles, camera shake, and lighting must not silently change collision, targeting, or outcomes.
Treat a technique as optional until it improves a representative scene in motion and stays within the measured budget.
Use the original Sprite Fusion atlas as conceptual inspiration for selected techniques; follow the attribution and licensing boundary in [Sources](#sources-and-attribution).

| Representation | Establish first | Common failure | Minimum proof |
|---|---|---|---|
| Text, parser, terminal, audio-first | Typography or acoustic hierarchy; semantic state; optional illustrations | Adding decoration that obscures choices or duplicates scarce production work | Complete the core loop with visual effects disabled |
| Pixel art | Logical resolution, pixel density, camera snapping, palette, filtering | Uneven pixel sizes, shimmering scrolling, blurry rotated sprites | Scroll and rotate at target display sizes |
| Vector or illustrated 2D | Stroke scale, shape language, layering, tessellation policy | Stroke widths change unpredictably; transparency grows expensive | Compare extreme zooms and dense overlaps |
| 2.5D, isometric, sprites in 3D | Projection, ground plane, depth convention, pivot placement | Objects sort incorrectly; feet float; sprites intersect walls | Traverse behind, in front of, and around tall props |
| Stylized 3D | Silhouettes, value groups, light response, outline rules | Realistic highlights fight authored shapes or palette | Read characters against several backgrounds |
| Realistic 3D | Physical scale, material response, exposure, lighting reference | Incorrect texture interpretation masquerades as bad lighting | Compare reference materials under neutral and production light |
| Minimal graphics | Essential feedback and state changes only | Assuming polish requires particles or post-processing | Show that success, damage, and interaction remain distinct |

## Camera and readability

Define the camera as part of game rules: playable framing, look-ahead, occlusion response, aim relationship, cut policy, and limits.
Make fast motion readable using anticipation, relative velocity, persistent landmarks, and clear foreground/background separation.
Use dead zones or bounded smoothing where helpful; test stopping, reversing, landing, teleports, and scripted camera changes.
Reset camera history after teleports; otherwise interpolation and temporal effects may smear the entire frame.
Resolve camera collision separately from character collision; test narrow passages, low ceilings, and targets close to the lens.
For orthographic or isometric scenes, derive sorting from the intended ground/contact point; use explicit layers for exceptions.
For split-screen and extreme aspect ratios, verify threat visibility and interface placement per viewport rather than cropping a single reference frame.
Treat camera shake, blur, chromatic aberration, and flash as adjustable feedback layers; retain an unambiguous base cue when they are reduced.
Test value separation in grayscale, silhouettes at gameplay size, and crowded encounters; a beautiful close-up is insufficient evidence.
For text-heavy scenes, preserve glyph sharpness and semantic emphasis; do not run text through a low-resolution world buffer without a deliberate readability decision.

## Technique selection

| Technique | Mechanism | Use when | Avoid or constrain when | Proof |
|---|---|---|---|---|
| Unlit, flat, toon, ramp shading | Map material/light input to controlled color bands | Shape language and stable palettes dominate | Fine light variation communicates essential geometry | Read forms in several poses and light directions |
| Metallic-roughness PBR | Encode base color, metalness, roughness and optional maps [R1] | Materials must respond coherently across lighting | The style depends on painted-in highlights or fixed ramps | Neutral-light material chart; correct color/data import |
| Sprite normal lighting | Perturb a surface normal while retaining sprite geometry | Dynamic lights should reveal painted or baked surface detail | Silhouette/parallax changes are required | Rotate a test light; mirror and rotate sprites |
| Palette lookup or LUT | Remap colors through a table; optionally index explicit palette ramps | Palette cohesion, time-of-day variants, grading | A global transform destroys enemy/team distinction | Inspect every semantic color and the identity transform |
| Baked light and probes | Store static lighting or sampled indirect illumination | Geometry/light change rarely | Destruction or moving lights invalidate the assumption | Compare dynamic actors and altered geometry against the bake |
| Signed distance fields (SDFs) | Store/evaluate signed distance to a boundary | Crisp scalable shapes, masks, outlines, selected raymarch effects | Distance evaluation or overdraw exceeds benefit | Edge quality at zoom extremes; bound iteration cost |
| Metaballs | Sum smooth scalar fields and threshold the result | Blobs should merge into a continuous silhouette | Exact fluid dynamics or gameplay contact is required | Merge/separate stress case; bounded field evaluation |
| Particles and flipbooks | Spawn bounded short-lived instances or sampled frames | Sparks, smoke, weather, impact emphasis | Transparent coverage or spawn bursts dominate cost | Worst-case simultaneous events and pool exhaustion |
| Trails and decals | Accumulate ribbon segments or project marks | Recent motion and contact should remain visible | Marks obscure threats or consume unbounded memory | Long-session count cap; sharp turns and surface edges |
| Dither | Quantize with a structured or stochastic threshold pattern | Palette limits, transparency approximation, fade transitions | Pattern crawl or temporal reconstruction makes it unstable | Moving camera/object capture at actual output resolution |
| Radiance cascades | Combine radiance intervals with different spatial/angular sampling [R2] | Dynamic indirect light justifies a renderer prototype | A static bake or simple local lights meet the goal | Compare cost, leakage, noise, and latency on target hardware |
| Impostors and billboards | Replace distant geometry with view-conditioned images | Distant objects occupy little screen area | Close parallax, interactions, or shadows expose the substitution | Rotate camera through transitions and silhouettes |
| LOD and instancing | Reduce detail by projected size; share compatible draw state | Many repeated or distant objects strain submission/geometry | Transitions alter gameplay silhouette or material identity | Measure draw, geometry, memory, and popping separately |

## Implementation recipes

### Pixel, palette, and 2.5D rendering

1. Select a logical resolution and world-to-pixel ratio; keep UI resolution independent when readability requires it.
2. Decide whether the camera, sprite positions, or only final presentation are snapped; apply the choice consistently.
3. Select nearest filtering for deliberately discrete pixels; use appropriate filtering and mipmaps for distant 3D surfaces.
4. Pad/extrude atlas borders and validate UVs to prevent neighboring frames bleeding into each other.
5. Anchor sprites at meaningful contact points; define ordering for tall objects, bridges, floors, and overlapping characters.
6. If rendering 3D into a pixel buffer, test thin geometry, shadow instability, temporal jitter, and depth discontinuities.
7. For palette lighting, select authored ramps by material/value instead of blindly multiplying every RGB color.
8. Put palette quantization, grading, and UI composition in an explicit order; compare captures before and after each pass.
9. For dithering, choose screen, object, or UV space deliberately; stable object patterns can still alias at a distance.

### Materials and normal maps

1. Import a known neutral sphere, a rough surface, a metal, and a flat normal texture before tuning complex assets.
2. Interpret color textures and data textures according to the format; glTF uses linear normal data and defined metallic/roughness channels [R1].
3. Match bake/import tangent basis and normal-channel orientation; do not guess the green-channel convention from appearance alone.
4. Preserve normalized normals and correct transforms under nonuniform scale, mirrored UVs, and sprite flips.
5. For 2D normal maps, keep albedo and normal frames, pivots, cropping, and atlas padding aligned exactly.
6. Match light positions to the sprite's chosen coordinate system; decide what depth the flat artwork represents.
7. Check roughness and exposure before increasing light intensity; use a neutral inspection environment to isolate the defect.
8. Accept that normal maps affect shading rather than silhouette or collision; add geometry only where those differences matter.

### Procedural VFX with bounded behavior

1. Define the event, semantic purpose, lifetime, screen-space footprint, maximum concurrency, and reduced-effects variant.
2. Seed cosmetic variation from an effect identifier where reproducible captures or replay presentation matter.
3. Separate spawn rate from frame count; represent particles with age/lifetime and bounded instance storage.
4. For metaballs, regularize near-zero distances, restrict evaluation to a local region, and expose the threshold independently of color.
5. For SDF raymarching, bound steps and distance; handle inside-surface starts and invalid normals; keep a cheaper fallback.
6. For dissolves or sand crumble, generate fragments from a mask once; avoid rescanning every source pixel every frame.
7. For trails, cap segment count, discard old points, and handle teleports with a break rather than a screen-spanning ribbon.
8. Pool only when allocation or lifecycle measurements justify it; define reset and overflow behavior so reused state cannot leak.
9. Keep hits and damage in simulation; present a persistent contact cue if the optional effect is culled or skipped.
10. Measure a burst scene with overlapping transparent effects; fragment cost can dominate even when particle count is small.

### Radiance cascades as an explicit rendering experiment

1. Establish a baseline with unlit, local-light, baked, or probe lighting appropriate to the game.
2. Document whether the prototype represents a 2D field, screen space, or a 3D scene; do not transfer results between them blindly.
3. Define emission and occlusion inputs, cascade intervals, probe spacing, angular resolution, and merge order.
4. Inspect thin walls, tiny lights, moving occluders, camera edges, and far-field interpolation for leaks and lost detail.
5. Track total pass count, memory bandwidth, render-target allocation, and history latency, not just a single shader timer.
6. Retain the simpler lighting path until the prototype demonstrates a material improvement at the required frame budget.
7. Treat the original paper as a work in progress, not a guarantee of production readiness or universally cheap GI [R2].

## Foil and masked highlights

**Mechanism:** combine the base image with a bounded highlight or iridescent color band whose position varies with card tilt, view direction or pointer-driven orientation. Multiply the effect by an authored material mask so text, borders and non-foil regions retain their intended appearance. Treat this as a stylized rendering recipe, not a claim of optical thin-film accuracy.

**Use** for collectible cards, inventory materials and inspection feedback. Preserve a stable cue for rarity or selection when animation is disabled.

**Avoid or constrain** highlight clipping, unreadable labels, pointer-only control, and strong continual motion. Keep tilt and intensity bounded; permit keyboard/controller inspection and reduced motion.

**Proof:** inspect neutral and extreme angles on bright and dark backgrounds, at gameplay size, using each supported input. Confirm the mask preserves text and the item remains identifiable with the effect disabled. The atlas lists card foil as a technique; this implementation guidance is independently authored.

## Transparency and ordering

**Mechanism:** distinguish cutout, ordinary alpha compositing and additive effects. For conventional sorted 3D translucency, render opaque depth first, keep relevant depth testing, disable translucent depth writes, and draw translucent surfaces back to front. Object sorting can fail for intersections or cyclic overlap; Khronos explains these limitations [R3]. Use explicit layer order for appropriate 2D interfaces.

Match straight versus premultiplied alpha between source textures, shader outputs and blending. For premultiplied color, a conventional over operation uses `out_rgb = src_rgb + dst_rgb*(1-src_alpha)`; applying alpha a second time creates dark edges. Choose the engine's documented blend mode and color-space behavior.

**Use** the least complex representation that meets the art goal. Prefer cutouts for genuinely binary coverage. Evaluate sorting, content constraints, depth peeling or supported order-independent approximations for difficult overlap; none is free or universally exact.

**Proof:** orbit intersecting surfaces, layer particles in front of opaque geometry, and inspect edge fringes on contrasting backgrounds. Record cost and acceptable artifacts; never assume premultiplication solves ordering.

## Budgets and degradation

Derive the target frame interval: `frame_budget_ms = 1000 / target_fps`. Budget CPU and GPU work against measured dependencies and overlap; do not add their timers or treat the interval as an independent allowance for every subsystem.
Measure CPU submission, GPU work, frame pacing, loading, and memory separately; low average GPU time does not explain a CPU hitch.
Use representative low-end hardware, target output resolution, and dense gameplay; editor measurements are provisional.
Estimate uncompressed texture bytes from dimensions, channels, bytes per channel, layers, and mip levels; include render targets and history buffers.
A complete square 2D mip chain approaches four-thirds of base-level texels; compression, alignment, arrays, and residency change actual allocation.
Budget transparent coverage, lights per visible region, shadow-casting objects, skeletal meshes, and unique material variants explicitly.
Choose LOD using projected size and importance; use hysteresis to reduce oscillation near thresholds.
Share meshes/materials where compatible; measure batching or instancing instead of assuming every combined asset is faster.
Choose a degradation order from the measured bottleneck and importance of information; candidates include cosmetic coverage, shadow detail, indirect-light quality, distant detail and internal resolution. Do not assume a fixed order fits every scene.
Keep critical silhouettes, interaction highlights, navigation cues, and readable UI intact at the lowest setting.
Warm or precompile representative shader variants when the platform supports it; record first-use hitches separately from steady state.

For coupled fidelity/cost decisions, read [Visual quality and performance](visual-performance.md). Define each approximation's validity, failure and fallback; inspect temporal history and hybrid-method boundaries when relevant. Use its CSV helper only to analyze actual captures, never as a substitute for profiling.

## Failure diagnosis and proof

| Symptom | First falsification | Likely next action |
|---|---|---|
| Scene looks washed out | Bypass grading; inspect texture interpretation and exposure | Fix color-space mismatch before repainting art |
| Sprites shimmer | Freeze simulation; move only the camera | Align sampling/snapping and inspect atlas padding |
| Lighting seems inverted | Rotate one light around a flat normal reference | Correct channel/basis mismatch and mirrored transforms |
| VFX hide enemy actions | Disable all cosmetic effects in the same encounter | Reduce coverage, duration, contrast, or concurrency |
| Frame time spikes during attacks | Separate spawn/allocation, shader compile, and GPU overlap measurements | Bound work at its source; do not optimize unrelated meshes |
| LOD improves nothing | Compare CPU, GPU, fill, and memory counters | Target the actual bottleneck; remove ineffective complexity |
| Temporal ghosts or trails persist | Reset histories and disable temporal passes | Repair motion/history validity or choose a spatial alternative |

Record a baseline and one controlled variant using the same scene, camera route, quality settings, and event sequence.
Inspect moving footage as well as stills; check minimum, typical, and worst-case density rather than a single attractive frame.
Keep profiler captures or timings with device/build/resolution context; describe unmeasured targets as unverified.
Stop when the technique meets its declared readability and budget objective; avoid expanding a cosmetic experiment into a renderer rewrite.

## Sources and attribution

Primary URLs checked on 2026-11-27 (America/Vancouver); recheck version-specific API details and current source terms when implementing.
- **[R1] Khronos glTF materials/specification:** https://github.com/KhronosGroup/glTF-Tutorials/blob/main/gltfTutorial/gltfTutorial_010_Materials.md and https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html — material model and texture semantics; apply only to the stated format.
- **[R2] Alexander Sannikov, Radiance Cascades paper repository:** https://github.com/Raikiri/RadianceCascadesPaper — original WIP paper; the author states it was not published in JCGT. Project index: https://radiance-cascades.com/.
- **[R3] Khronos OpenGL Wiki, Transparency Sorting:** https://wikis.khronos.org/opengl/Transparency_Sorting — depth and ordering principles; avoid copying the page's explicitly legacy fixed-function API examples into a modern renderer.
- **Sprite Fusion, The Game Dev Atlas:** https://www.spritefusion.com/game-dev-atlas — inspiration for organizing practical game techniques, including pixel rendering, palette effects, procedural motion, and lighting. This reference is independently written; do not copy atlas prompts or assume the entire atlas, artwork, demos, or linked code shares an MIT license. Verify each item's actual license before reuse.
