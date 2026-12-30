# Image Pipeline Architecture

Start with one moving shot and a visible defect. A changed exposure everywhere is a pipeline question. A single dark wheel is often a texture, normal or light problem.

## Trace the pixel that failed

Record producer, consumer, coordinate space, depth convention, resolution, format, sample count and lifetime of each relevant attachment. Keep linear scene radiance through operations that need highlights. In an HDR path compare a bright patch at 1 and 4 before and after the display transform. They must remain distinguishable before mapping. Check pre-exposure, output conversion and UI separately. A supported half-float target can retain that range. An intentional low-cost LDR path needs a separate comparison.

1. Look at opaque depth on the current frame. A copy made after the scene pass cannot serve the particles drawn earlier in that pass. Draw later against a stable copy, prepass if necessary, or omit soft intersection. Do not sample the attachment being written.
2. Determine whether a later effect needs its predecessor’s completed image. Group compatible point operations. Split dependent neighbourhood reads. Inspect sorted attributes and shader requirements, including UV displacement. A single compound shader may still update expensive auxiliary targets.
3. When combining Takram clouds and aerial perspective, supply overlay, shadow and shadow length coherently. If the scene already contains lit surfaces, test whether added Lambertian relighting changes a glossy control. A transparent foreground can inherit the depth of distant terrain. Compare a near particle at two background depths before deciding where to composite it.
4. Test a thin foreground pole against bright haze, then a cut and a portrait rotation. Preserve a stable low-motion view when a target fails allocation. Dispose of displaced buffers and inspect retained resources over repeated scene changes.

**Study.** [EffectPass](https://github.com/pmndrs/postprocessing/blob/a1f103559d15cf56cbcbb15d4373711b09418f3f/src/passes/EffectPass.js), [composer depth copy](https://github.com/pmndrs/postprocessing/blob/a1f103559d15cf56cbcbb15d4373711b09418f3f/src/core/EffectComposer.js) and the [Takram integration](https://github.com/takram-design-engineering/three-geospatial/blob/b012ad06d858fc035d88aacfd73f092f93c994e4/storybook/src/clouds/Clouds-Vanilla.tsx). Inspect render targets again if the renderer backend changes.
