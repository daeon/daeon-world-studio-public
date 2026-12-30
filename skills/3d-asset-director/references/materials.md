# Surface production

Work from the host's color pipeline. Identify one scale feature such as grain width, a board joint or a flake of oxidized metal. Predict where the surface is touched, exposed to runoff, polished by contact or protected by an overhang. Check against flat, grazing and final light. When using Shader Atlas, choose only useful fields and record their input spaces. Let Living Worlds supply changing environmental inputs once.

## Portable channels

| Input | Representation | Acceptance check |
| --- | --- | --- |
| Albedo | sRGB texture with no baked lighting by default | Compare a flat patch to known linear material values after decoding |
| Roughness and metalness | Linear scalar maps, G and B in the packed texture | Confirm the metal area under moving highlights |
| Tangent normal | Linear data, positive Y for the supplied path | Check mirrored seams, tangents and target convention |
| Occlusion | Separate measured bake or neutral red channel | Avoid double darkening where the engine already applies occlusion |
| Emission, transparency, transmission, coat and animated masks | Preserve in native source or implement a dedicated export route | Verify actual runtime response and alpha sorting |

## Automated UVs and baking

Run `python3 scripts/pipeline.py build input.glb "$O/baked" --bake 512 --godot` from the skill root. Omit --godot when unavailable. For the lower-level stage use `blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/surface.py -- input.glb "$O/surface" --size 1024 --padding 6`. A trusted, single-purpose Blender input can carry procedural nodes. Do not include extra hidden objects, linked libraries or unrelated assets. Inspect the node graph first.

The included path is for opaque surfaces connected directly to a Principled shader. Use it for base color, roughness, metalness and tangent normals only. It builds temporary joined geometry to unwrap split faces, transfers coordinates to original corners and bakes at the current rest frame. It saves one color, normal and packed map per mesh plus an editable working master and portable GLB. Preserve the original before converting. It does not bake lighting, true ambient occlusion, transparency, procedural displacement, a separate high-poly mesh or animation-driven material changes. Neutral packed R is 1. A flat source may legitimately produce a uniform normal texture.

Use the source UV for existing textures and keep object-space procedural coordinates stable. Inspect rerouted shader graphs and linked coordinates inside node groups before baking. Avoid unsupported branches. Test a 128 or 256 px draft first. Inspect report.json for UV area and tiny triangles. Area alone cannot prove non-overlap. Check seams with a checker texture, padding at final mip levels, and texture reads in the target. If a connected shell becomes hundreds of islands, check duplicate imported vertices or sharp-face splits. Author seams for difficult forms.

## Optimization

Choose the smallest resolution that retains the important detail at the closest camera. Compare a second bake at half the dimensions. Four times fewer texels can save more than a minor geometry reduction. Estimate base GPU memory at width × height × bytes per pixel per map. Add about a third for full mip chains when appropriate. Distinguish compressed transfer bytes from actual GPU allocation. Use the host's supported compression and inspect normal and roughness artifacts. Atlas repeated compatible surfaces or share materials across instances. Avoid making a full-size map for a constant material when a scalar suffices. Provide lower-cost fallbacks for mobile and validate against the same camera route.

For selected-to-active texture transfer, follow references/character.md. For runtime-only projects generate procedural attributes or texture arrays in code and sample them in the native material language. Preserve UV orientation, tiling, contrast and normal sign. Avoid a dependency on Blender when the project forbids external authoring tools.
