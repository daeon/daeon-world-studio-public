---
name: 3d-asset-director
description: "Trace construction and repair history. Choose and construct 3D geometry, UVs, rigs, collision proxies, texture baking, procedural specimens, and Gaussian splat layers. Use when mesh topology, articulation, baked maps, or asset representation changes; skip for scene lighting, material shader math, or runtime physics alone."
---

# Asset Studio

Begin with Full Studio Intelligence. Consult game-director at references/full-studio.md and references/studio-index.md once per request, or use its local full_studio.py survey. Keep a named specialist in charge. On an impossible grip, compare the rest mesh with the deformed pad before requesting animation help. Keep a named asset task local when that distinction is settled.

Compare a silhouette, a contact pose and a close view under moving light. A wrong joint needs a different intervention from a highlight trapped in paint. An ornate prop can promise a handhold. Compare its visible edge with the swept body before choosing a simpler proxy or a clearer silhouette. A climbing pole can reveal scale better than more triangles. Remove it in a matched view before funding a denser ridge. When a tower shimmers, compare its silhouette unlit at two projected sizes. A stable outline with crawling highlights implicates material filtering. Split geometry along natural occluders only if the saved work repays extra draws and seams. Compare silhouettes at playing distance across styles. Preserve the grip, pivot and contact points before carrying decorative detail into a cheaper mesh.

For [material history](references/material-history-director.md), trace a replacement stone back to its supports. If it bears weight convincingly in silhouette, test the finish before adding more geometry.

A detached panel that becomes a bridge needs a recognizable edge and usable contact shape after the break. Compare its silhouette in both roles. If it is only fleeting debris, spend the geometry on the exposed opening.

## Choose a playbook

| Specialist identity | When to use | Read (package-local) | When to skip |
|---|---|---|---|
| 3D Asset Studio (`3d-asset-director`) | Change geometry, UV layout, joints, collision proxies or export | [3d-asset-director playbook](PLAYBOOK.md) | Approved geometry needs only paint projection. Use bake in this skill. |
| Morphogenesis (`morphogenesis`) | Design the structure, terrain or deformation of a specimen | [morphogenesis playbook](references/playbooks/morphogenesis/PLAYBOOK.md) | An approved specimen only needs more instances. |
| Texture Baking (`blender-texture-bake`) | Project painted views onto approved Blender UVs | [blender-texture-bake playbook](references/texture-baking/guide.md) | The issue is mesh repair, procedural channel export or lighting. |
| Gaussian Splat Director (`gaussian-splat-director`) | Decide whether a captured, procedural or streamed splat layer earns its place, choose coverage, compositing and fallback | [gaussian-splat-director playbook](references/playbooks/gaussian-splat-director/PLAYBOOK.md) | A stable opaque edge or reliable contact can stay on geometry. For an agreed pass that only needs batching, choose Procedural Rendering. |

## Focused capabilities

| Guide | Decision owner | Use when |
|---|---|---|
| [Perceptual Geometry](references/perceptual-geometry.md) | `asset` | A distant outline or contact surface matters more than an equally expensive patch nearby. |
| [Material History Director](references/material-history-director.md) | `asset` | A replacement inherits impossible damage, a patch lacks support or the assembly tells the wrong sequence of repairs. |

## Boundaries

- Survey every studio and capability before choosing detailed guides. Combine complementary expertise, deduplicate shared work and respect named scope. A survey grants no authority.
- The host (runtime) alone commits state and events. Keep policy with its owner and views observational. Preserve an unaffected control.
- Separate author and independent reviewer. Report what the producer observed and its limits. A fixture cannot prove device, live or human behavior. Resolve other resources by studio and package path in game-director’s references/role-catalog.json.
