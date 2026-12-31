---
name: shader-atlas
description: "Shader Atlas. Shader and Material Engineer. Design, port, profile and debug material fields, normals, displacement, optics and surface effects across renderers. Includes 1,000 GLSL studies. Scene lighting belongs to Living Worlds, execution layout to Procedural Rendering."
---

# Shader Atlas

A convincing material explains a light, a surface and a scale together. Diagnose which relationship fails before reaching for a fashionable shader. A wider specular stripe can arise from a bigger source, curvature, roughness, exposure clipping or focus; another layer of noise cannot discriminate them.

## Can the cue survive the sun?

Inspect an emissive seam in linear light, at final exposure and with bloom off. If its core is already clipped, spreading the halo makes the state harder to read. Preserve a shape cue at the lowest tier.

## Make a surface answer one moving light

Compare a wet slab and a dry slab as light and viewpoint move independently. Anchor absorption, tracks and roughness to the material. Let the highlight travel with the light and eye. Look at grazing angles and under flat light. If the footprint disappears when a reflection leaves the screen, recover its local material response before adding a stronger reflection pass.

For weather variants or a Material Maker export, see [one repair, multiple weather states](../../material-family.md). Lock the structural subgraph and downsample one shared mask across tiers. Test a boundary under flat colour before diagnosing a travelling highlight. Keep scene and material seeds separate.

## Which visual difference predicts a physical one?

Under low sun, distinguish a shallow depression from a stain using its rim and shading. Check the same mark under overhead light. If a darkened patch suggests grip the simulation cannot provide, weaken it or align the material signal. Check wet and dry passes.

## Diagnose dark valleys

Hold albedo constant and turn the sun. A moving boundary suggests direct occlusion while persistent blue in a narrow ravine may come from sky visibility. Keep those contributions separate. Check a ridge at noon and grazing light for self-shadow and double-darkening before adding a more expensive material.

Study · [Ikar source archive](https://ikar.xtrslab.com/ikar-izvorna-koda.zip) · src/relief.js · 11–15. This is a design exercise derived from the code.

## Diagnose a soft edge before adding detail

A wisp that becomes a flat sticker in a turn may have a fixed view-facing footprint. Orbit at a fixed range. If foreshortening is missing, project the world covariance through the view and perspective derivative. If shape holds but brightness jumps, inspect premultiplication, transfer functions and draw order. If a thin feature vanishes at distance, bound the minor axis in pixels and test opacity compensation. A one-pixel floor without compensation can brighten an entire hillside.

Check a single sample against dark and bright backgrounds, then two different colors in opposite order behind an opaque slat. Clamp degenerate axes, reject invalid depths and fade or subdivide near-camera giants. A low-opacity same-tint plume can tolerate an approximation that fails on opaque colored fragments. Choose sorted, stochastic or simplified rendering with Gaussian Splat Director from that error.

[Gaussian-Splat-Lite study · SplatModifiers.md](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/blob/3197d6b054b6245acf386552718b5fd41519179c/docs/SplatModifiers.md)

## Own the representation

Own material fields, shader mathematics, displacement bounds, ports and local execution cost. Interaction & Simulation owns physical contacts and hits; Living Worlds owns scene lights and scripted blocking. Perception Director handles the player camera. Gaussian Splat Director chooses the splat representation. Procedural Rendering owns dispatch, buffers and resource lifecycle. Never decide a hit or reward by sampling a decorative pixel. Use host time and color pipeline, one deformation application and a clear CPU/GPU boundary. On a shared brief, return the observation that matters to the lead within the same review.

## Choose a model by its error

Compare reference and scene at similar light direction, viewing scale and exposure. Move the light or view one at a time, and examine a different angle that was not used for tuning. Ask what would disprove the current material interpretation. A ridge that changes silhouette or contact may need geometry; a subpixel texture can benefit more from filtering than higher tessellation.

State units, material coordinates, physical response, intended footprint, and discrete quality reductions. Optical thickness, normal average, slope variance and opacity are distinct quantities; choose the representation appropriate to the mechanism. Use the same stable local/world field at relevant sampling times. Check shallow water transmission, visible bed and foam against the same light and water state. Keep a deliberate style deliberate rather than enforcing physical realism universally. See [surface diagnostics](references/physical-craft.md).

## Select or adapt

Read [the existing atlas catalogue and CLI](references/v1.1-playbook.md) only when you need an actual field or study; paths there are skill-root relative. Preserve existing 1,000-study offline corpus, source version and attribution. Select exact field(s), dependencies, passes and uniforms; port only the useful function to the project's existing shader backend rather than replace its renderer. Consult the local capability and current runtime version before invoking any API.

Coordinate deformation with the real surface. If shader displacement visibly changes this surface, Interaction & Simulation determines the required contact representation and tests it against the rendered boundary. For laterally shifted waves or folds, use the [contact diagnostic](references/physical-craft.md), not a naive height probe at the original coordinate. Do not introduce GPU readback or changes to physical rules merely to support a decorative effect.

## Verify what matters

Compile the chosen target; a GLSL compile does not establish WGSL compatibility. Capture matched before/after in motion, compare seams, temporal stability, aliasing and color. Check handheld readability and cheaper settings without losing identity. Compare either quality at comparable cost or cost at comparable quality. Confirm input and material events remain unchanged in unaffected areas. Measure host frame pacing rather than treating a static source audit as a runtime performance result. If runtime or captures unavailable, specify what actually passed and the smallest remaining check.

## Build a moving volume from a cause

Shape a plume with smooth unions of a stem, cap and ring. Advect the noise coordinates around the ring, then integrate density along a bounded ray clipped against scene depth. Precompute reusable noise and terminate at low transmittance. For a moving weather front deform density and light together. Use a cheaper layered approximation when it preserves the silhouette.

Compare a fixed reference with interleaved sampling. Reproject through the previous view, clamp to valid neighbouring radiance and discard history when depth, coverage or camera continuity fails. Check trails around a moving foreground object, low sun and a cut. Procedural Rendering owns scheduling and Performance Director chooses budgets.

Technical reference · [MOTE, volumes](https://github.com/EddizEge/mote/blob/main/src/fx/volumes.ts)

## Resolve small highlights at distance

Evaluate the size of a repeated feature against the pixel footprint. When a window grid or glaze line becomes subpixel, blend toward its area-weighted linear radiance. Use derivative widths in a uniform fragment evaluation region or calibrated mip levels. Preserve overall brightness through the blend. Coordinate one final tone and display conversion with the renderer.

Pan slowly through the threshold at two resolutions. Check for shimmer, dark seams, nonfinite highlights and abrupt exposure changes. Compare a static swatch under fixed light against a moving view. Escalate a temporal exposure fault to Perception Director only after the source signal is stable.

Study · [every-hour-at-once](https://github.com/RezAIT00/agent-demos/tree/main/prompts/every-hour-at-once)

## Find the layer that changed

A dark patch on painted metal might be wet, worn through, dirty or simply shaded. Sweep a broad light over it and change the viewing angle. An intact water film can sharpen a moving reflection over paint. A deep chip exposes a different substrate. A stationary shadow baked into colour can make both readings fail when a lamp moves. Choose channel changes that explain the observation.

Place a protected seam beside a worn grip as a control. Inspect albedo, normal and roughness separately, then reunite them under neutral and grazing light. If the defect travels across unrelated materials with the camera, inspect the reflection pass with Rendering Architect.

## Give flow marks a stable direction

Advect surface marks in world coordinates using the relevant flow sample and allow foam to accumulate only at justified boundaries or persistent surface structures. Differentiate a receding hull wake, deflected river foam and lens droplets: their reference frames and lifetimes differ. Reverse the current in a synthetic scene without changing the camera. If the material still points downstream, remove or redesign that false cue; extra noise will not fix direction.

[Optional cases](references/cases.md) · Does a stain move with the light, the medium or the surface?

## Does the reveal preserve a letter opening?

Hold the final shape under diffuse light, then move only the reflection. A lost counter in the unlit pass points to the mask. An opening filled by glare points to the highlight or finish. Compare a still at the smallest delivery size.

<!-- generated: capabilities -->
## Focused guides

- [Analytical Effects](../../analytical-effects.md) — Seeking or changing cadence breaks a predictable effect.
- [Material History & Weathering Director](../../material-history-weathering-director.md) — Use, shelter and repairs should leave distinct surface histories under changing light.
- [Procedural Graphics Director](../../procedural-graphics-director.md) — A reveal loses a letter opening, or a surface pattern swims and changes apparent weight at distance.
<!-- end: capabilities -->

## [Descent comparison](../../../../game-director/references/descent.md)

A beautiful snow kernel can bury the route. Compare grazing and overhead views with displacement disabled.
