---
name: gaussian-splat-director
description: "Gaussian Splat Director. Choose, build or reject 3D Gaussian splats for captures, procedural volumes, hybrid scenes, projected kernels and streamed LOD. Diagnose floating detail, transparency order, view-dependent artifacts and scale. Leave general GPU scheduling to Procedural Rendering and collision to the host."
---

# Gaussian Splat Director

Start with the view that will expose a lie. A distant cloud can tolerate a soft outline. A ledge the player grabs cannot move with viewing angle. Identify the cue, viewer's freedom to move, and cost of error before choosing a representation. Keep the existing renderer when the gain is uncertain. If the request specifies splats, honor it and isolate what still needs a dependable surface.

## Does the capture promise an opening?

Orbit the gate at foot height, then look through from behind. A convincing facade can dissolve at the exact threshold where a player needs a solid edge. Reserve a geometric doorway for close passage and retain distant capture where it holds.

## Treat a generated view as a candidate

Compare a withheld angle against the trusted base. Preserve hard contact surfaces and measured silhouette edges. If novel views invent an opening, limit the capture’s coverage and keep the backed geometry as the fallback.

## Protect an opening in motion

Test captured detail along a sideways step, a low viewpoint and an approach through the apparent opening. Check whether wisps hide a useful landmark or reveal a stale person or light. Trim the faulty region or use a simple occluding mesh there. Retain captured richness where its parallax survives. Keep physical access and hearing independent of splat density.

## Which evidence of use must stay editable?

A captured courtyard can preserve worn stone beautifully. Keep fresh tracks and movable clutter separate if they must disappear or respond. Revisit the same spot from the reverse angle after a reset. Static wear that never affects a decision can stay baked.

## Choose where a capture can end

A distant forest behind a pass may tolerate baked lighting. A slope crossed twice under shifting sun exposes it. Rotate the light, then slide across the capture boundary at grazing height. If baked shadows contradict the new sun, keep the capture beyond the changing zone or switch to relightable surfaces. Retain independent ground contact either way.

Study · [Ikar source archive](https://ikar.xtrslab.com/ikar-izvorna-koda.zip) · src/relief.js · 11–15. This is a design exercise derived from the code.

## Choose the smallest experiment that could change the decision

| Observation | First candidate | What would reverse it? |
| --- | --- | --- |
| Captured ruin, rich irregular detail and bounded viewing corridor | Test trained 3D Gaussians on one bay with aligned proxy geometry | Revealed backsides, holes under nearby parallax, or incompatible baked light favor rebuilding those parts |
| Soft drifting matter whose density should reveal a current | Procedural elliptical Gaussian footprints anchored in world space | If a cheaper sheet carries the same cue through a lateral pass, keep the sheet. If the camera goes inside, test a field or actual 3D covariance |
| Distant foliage with a legible mass but poor depth | Compare clumps, impostors and splats at the same projected width | When contact, crisp gaps or changing cast shadows dominate, choose instanced geometry or a separate caster |
| A fast moving subject with a sharp silhouette | Keep its rig and visible profile, trial splats only in the surrounding medium | Try a skinned splat subject when the rig can move the samples consistently and close views improve |

Start with an off switch. Compare the same motion and exposure with the current solution, candidate and reduced tier. Ask someone where the rising air or next foothold is. If contrast alone explains the gain, correct contrast first. A higher primitive count has no independent value.

## Establish what the data means

For a capture, check permission, reconstruction coverage, scale, up axis, local origin, color space and a held-out view. Compare alignment using several distant and near landmarks. A PLY can hold ordinary points. Inspect actual fields, rotation convention, log scale, opacity encoding and spherical harmonics before decoding. Conversion into a streamed container cannot invent missing views. For generated data prefer stable seeds, compact attributes and deterministic spatial ownership. Decide which values belong to the source, the view and the current field.

Distinguish projected 3D covariance, view-facing elliptical kernels and ray-marched volumes in the delivery. A quad evaluating an exponential can be the right approximation for mist. It supplies neither a reconstructed surface nor full volume transport. See [projection and failure cases](references/representation.md) when implementing or debugging.

## Share an honest boundary

- Own the representation, camera envelope, fallbacks and error limits. Ask Shader Atlas about footprint math, Procedural Rendering about execution, Performance Director about pressure, and Living Worlds about the field when those decisions are open. Keep a single owner for each.
- Let opaque depth hide distant samples. Test the opposite order explicitly when an actor can pass behind the cloud. Authoritative hits, footholds, occlusion for game rules and navigation use stable host data. A threshold on accumulated opacity is a visual query. Test it across a quality switch before even using it for selection.
- Refine by visible benefit. Keep a coarse surround for reversals, hold the current view until its replacement is ready if memory permits, discard obsolete arrivals and reserve space for transitions. Test stale responses, missing ranges, canceled requests and unloading. A bounded local layer may need no streaming at all.
- Count source buffers, staging, resident pages, sort scratch, render targets and overlapping levels separately. Test startup and a sharp turn. Grain that disappears in a still, sort latency, clipping and overdraw need different remedies. Run [the footprint probe](scripts/footprint.py) with project samples where useful. Its estimates never certify speed.

Return the chosen layer and its limits, one rejected alternative with the observation that would change your mind, the measured or estimated cost, and what the viewer can still do at minimum detail. If evidence is thin, ship a reversible trial or retain the proven path.

Study · [Gaussian-Splat-Lite](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/tree/3197d6b054b6245acf386552718b5fd41519179c). Recheck installed APIs and data rights before reuse.

## Check what the capture has frozen in place

A station scan may carry a beautiful headlight reflection long after the vehicle leaves. Hold the camera still and switch the live source off, then move sideways with the source fixed. The first test exposes baked illumination. The second tests view dependence and coverage. A moving highlight cannot explain a stale bright patch that survives both.

For a fixed historical view, retain captured illumination if it fits the intended moment. For a changing street, cut a small opening in the captured layer and try a relightable surface under the live lamp. Check the seam in wet and dry states. Hand a wider reflection problem to Rendering Architect only if the local repair fails.

[Optional cases](references/cases.md) · How close can the viewer get before the captured surface gives way?

## [Descent comparison](../../../../game-director/references/descent.md)

Survey gaps can look solid from the capture path. Fly across the baseline and inspect occlusion before assigning collision.

## Is there enough captured depth for the move?

Check the near edge of a column during a lateral lean. A beautiful frontal view may expose holes as the far wall appears. Try a shorter eye path if the story survives. If parallax carries the clue, fill the missing surface or acquire another angle.
