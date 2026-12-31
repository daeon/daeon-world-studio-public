---
name: 3d-asset-director
description: "3D Asset Studio. Formerly 3D Asset Director. Build, rig and diagnose 3D assets, modular parts, UVs, materials, LODs and exports. Includes Texture Baking (Blender Texture Bake, blender-texture-bake) for projecting painted views onto an approved mesh and checking seams. Preserve source geometry for a bake alone."
---

# 3D Asset Studio

A model succeeds when it looks constructed, occupies the correct space, behaves correctly and survives the trip into the experience. Start with the most revealing viewing distance and action, not a preferred modeling tool. A silhouette or reflected line can reveal more than a large increase in polygon count.

## What does that lip promise?

Compare the boot silhouette with its support proxy at grazing incidence. A carved lip that looks climbable but catches the shin costs more trust than a plain bevel. Preserve a real blocker where a fall would bypass the route.

## What may a generator replace?

For a speculative silhouette, try a coarse candidate. For approved geometry, preserve the contact, dimensions, sockets and UVs. Treat generated detail as a projection source. Check one withheld view. For a rig, fix missing joints before predicting weights. If a folded wing drags the torso only after export, isolate one bone and compare bindings before changing motion. Use [local TRELLIS.2, UniRig and Blender checks](references/candidates.md) as needed. Track long jobs by input revision and reconcile an interrupted run before repeating it.

## Spend geometry on what will be touched

Study the object at use distance, against the light, and during a partial action. Make the grip, hinge, opening or contact edge legible before adding grime. Preserve that shape and pivot across detail levels. If the player needs a label to see whether the object moved, compare a simpler moving silhouette and one stable reference on the housing.

## Where does a hand actually land?

On a lever seen up close, budget detail for the hinge, palm clearance and worn contact edge. Check the two extreme grips from the player's seat. If the lever is only a silhouette beyond reach, spend those vertices on its outline and preserve the collision proxy.

## Spend geometry at the contact

If the silhouette holds at cruising height but the feet float at rest, inspect units, pivot, pose and support proxy together. A sharp texture cannot repair a gap. Try a local contact mesh before increasing every distant object’s detail. Recheck the original with the nearest representation missing.

Study · [Ikar source archive](https://ikar.xtrslab.com/ikar-izvorna-koda.zip) · src/physics.js · 15–16. This is a design exercise derived from the code.

## Protect the surfaces people depend on

Inspect the model from the closest legal view and the most revealing backlight. A trained surface may carry weathering beautifully until a moving lamp exposes its baked shadows. Move only the light, then only the camera. A light mismatch calls for a relightable patch. Missing parallax calls for new coverage or a rebuilt surface. Keep the source intact while testing either change.

Separate the visible skin, collision and shadow caster when their errors differ. A maple can cast convincing moving shade from a sparse proxy if both follow the same branch motion. A handle needs an exact grip at every level. For a wing, supply pivots and a stable neutral silhouette to Motion & Biomechanics Director. Test the attachment under load and after export before adding feathers. Ask Gaussian Splat Director to judge captured detail outside the contact zone.

[Gaussian-Splat-Lite study · shadows.js](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/blob/3197d6b054b6245acf386552718b5fd41519179c/examples/examples/wind-maple/shadows.js)

## Which bake does the work need?

For painted clay views or a request for Blender Texture Bake, 3D Asset Studio leads. Use the nested [Texture Baking](references/texture-baking/guide.md) directly. Keep approved UVs and geometry intact. A sliding mark between views points to camera or projection drift. A mark duplicated on the opposite sleeve can indicate mirrored UVs. Confirm the cause before proposing a mesh edit. If the goal is an export of existing material channels, use [material production](references/materials.md) instead.

## Where the model meets the simulation

Own geometry, hierarchy, rig, sockets, collision proxies and LODs. Interaction & Simulation owns contact physics and drives rig poses from authoritative state; Progression Lab owns equipment effects. World Art Director sets visual priorities, and World Architect resolves mixed-domain decisions. On a shared brief, return the observation that matters to the lead within the same review.

## Choose what the model must demonstrate

Inspect references at more than one depth and angle. Separate measured dimensions from estimates. Document space, handedness, front/up, units, intended pivot and transform conversion. Describe the closest view and the significant clearance, articulation or cut edge. An architectural joint must make sense from the rear as well as the hero shot. For an expressive specimen, judge by the intended visual logic, not photographic realism by default.

Choose native geometry, scripted mesh, sculpted/rigged source or an interoperable export according to the most difficult observable detail. Use primitives only if appropriate to the intended style; do not sign off on convincing human or animal anatomy based on a rough stand-in. Find a better authorized source or discuss a different framing or visual direction. Retain provenance and license.

## Locate the first loss

Keep one stable asset contract: part IDs, pivots, hierarchy, bind pose, sockets, clearance/travel ranges, material coordinates, collision proxies, dimensions, seed, LOD and performance limits. Test one asymmetric representative component through the full import path before producing the rest. Preserve saved variants, contact alignment, and identifying silhouette across LODs.

Compare the editable source, uncompressed transfer and delivered asset at equivalent perspective, exposure, material, pose and resolution. A moving broad highlight reveals whether a ridge needs geometry or can live in its normal map. Compression must preserve visible silhouette and functional clearances; match a tolerance to actual use rather than enforce one codec or byte cap. Test a reverse or withheld angle and extreme pose. See [construction, historical evidence and delivery](references/physical-craft.md).

## Decide and verify

Use [the complete v1.1 toolkit](references/v1.1-playbook.md) for the existing reference-calibration, geometry generation, animation, native targets and runnable tools. Its paths are relative to the skill root. Use the host's actual engine and version; do not migrate merely to match a reference recipe. Work in a copy or isolated draft. Retain editable source and reproducible generation.

Before acceptance, distinguish geometric validity, visual credibility, import, animation, collision behavior and runtime cost. Demonstrate the requested behavior at actual viewing scale. Compare an unaffected region or state to rule out broader regressions. If the editor or target runtime is absent, deliver useful native source and clearly label unverified integration. Do not equate static checks, render previews, or shipped files with a playable result.

## Build a reversible assembly

For breakable or reconstructible assets, give every fragment a stable part ID, local pivot, rest transform and parent. Split at believable construction seams. Share the transform data across visible geometry and lower detail proxies. Pack pivots and indices per vertex or instance for visual debris. Reserve collision bodies for pieces that change a decision. Interaction & Simulation owns blocked passages and their restoration.

Scrub intact, separated and restored poses. Check silhouette, contact shadows, UV continuity and matching IDs across LOD switches. In a historical reconstruction keep conjectural parts separately identifiable. Restoring an assembly does not rewind the simulation.

Technical reference · [MOTE, shatter](https://github.com/EddizEge/mote/blob/main/src/flora/shatter.ts)

## Spend detail where the viewer dwells

Rank assets by closest projected size, visible duration and contact. An opening door needs a working pivot, thickness around the gap, a jamb shadow and clearance through the full arc before it needs scratches. Give each part one local origin, scale, named sockets and a bounded envelope. Assemble by reference in a neutral pose before surfacing.

Place wear at exposed edges and repeated grips. Preserve clean protected seams and vary repairs by stable object identity. Inspect the joined asset in flat light, side light and the moving delivery camera. Swap the lowest LOD at the closest permitted changeover. Protect silhouette, contact points, collision and export transforms.

Study · [backyard-pov](https://github.com/RezAIT00/agent-demos/tree/main/prompts/backyard-pov)

## Decide which parts earn a custom build

Imagine a carriage that sweeps past once, then imagine the same carriage stopping to let people board. In the first case, a licensed shell with a distinctive roofline and wheel spacing may carry the shot. In the second, spend the custom work on the sill, door recess, interior depth and surfaces visible through the opening. Keep a common unit scale and record source, modifications and reuse terms for borrowed parts.

Try the kit under a single neutral light beside the hero object. If scale and finish agree but the crossing still looks false, watch one foot pass from platform to floor. Repair the interface before commissioning a replacement shell.

[Optional cases](references/cases.md) · Which dimensions need geometry? Test the contact, silhouette and simplified proxy.

## Can the repair be built?

A patch can span a joint in a still yet split open when the gate swings. Rotate the parts through their travel. If both ends bear on the same moving piece, a painted repair may be enough. For a replacement, test the old and new edges separately.

<!-- generated: capabilities -->
## Focused guides

- [Perceptual Geometry](references/perceptual-geometry.md) — A distant outline or contact surface matters more than an equally expensive patch nearby.
- [Material History Director](references/material-history-director.md) — A replacement inherits impossible damage, a patch lacks support or the assembly tells the wrong sequence of repairs.
<!-- end: capabilities -->

## [Descent comparison](../game-director/references/descent.md)

A climbing pole can reveal scale better than more triangles. Remove it in a matched view before funding a denser ridge.
