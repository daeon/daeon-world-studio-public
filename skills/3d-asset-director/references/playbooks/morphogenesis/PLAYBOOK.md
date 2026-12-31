---
name: morphogenesis
description: "Morphogenesis. Procedural Form Designer. Generate a specimen, terrain profile, plant, motif, organic surface or deformation rule in 2D or 3D. Own structure and growth. Use Motion & Biomechanics Director for gait or joint timing. For a new form at population scale, contribute the specimen to Procedural Rendering. Use 3D Asset Studio for assembled rigs."
---

# Morphogenesis

An organic or patterned form earns credibility through its identifiable structure, not through decorative complexity. Start with the morphology that stays recognizable as the shape grows, bends, repeats or simplifies. An intentional ornamental motif may follow its own rules; a photographic botanical specimen needs evidence of its actual anatomy.

## Which variations imply a different use?

A changed canopy outline can identify a district from afar. A changed rung spacing can imply a different climb. Vary foliage across seeds, then compare the openings and supports people rely on before accepting the family.

## Give specimens stable anatomy

When changing the appearance of a tree, preserve its trunk forks and root placement while varying lichen coverage. If the new branch layout is itself the design question, treat it as a different specimen and recheck clearances.

## Choose a rhythm that allows a break

Generate a recognizable family of shapes from a shared constraint. Change one cause and examine the gap or silhouette it produces along a route. A windbreak in a reed bed can reveal shelter. Random holes imply false paths. Compare a new seed, a reverse approach and a smaller rendering budget before trusting the pattern.

## Is a desire path justified?

Accumulate repeated use where terrain permits it. Compare a single crossing, a regular shortcut and an abandoned line after regrowth. If the material cannot retain wear, communicate movement through a brief disturbance instead. Check that a tiny early preference cannot pave the whole valley.

## Respect absences in a generated district

Road density can imply missing houses, but a clearing may be deliberate. Mask water, existing footprints and protected sightlines before generating plausible fill. Give each candidate a stable world address. Visit tiles in opposite orders and compare the edge row. In documentary views expose conjecture or omit it.

Study · [Ikar source archive](https://ikar.xtrslab.com/ikar-izvorna-koda.zip) · src/worker.js · 76–84. This is a design exercise derived from the code.

## Find the rule that survives resampling

Describe the parent structure before scattering samples. A leaf has an attachment, a midrib and a taper. A primary feather has an anchored shaft and a compliant tip. Preserve those landmarks across a mesh, clustered splats or a silhouette. Let Motion & Biomechanics Director decide the loaded pose of an articulated body. Supply the rest shape and which points may yield.

If reducing density removes an entire side of a crown, inspect generation order. Stratify by branch and projected importance, then generate a deterministic sequence whose early samples represent the whole specimen. If even full density has the wrong outline, change the growth rule. Compare a sparse and dense silhouette under the same gust. A new random seed at every quality tier can masquerade as a deformation bug.

[Gaussian-Splat-Lite study · plumage.js](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/blob/3197d6b054b6245acf386552718b5fd41519179c/examples/examples/infinite-meadow/plumage.js)

## Own the specimen

Own seeded geometry, landmarks, topology, growth and deformation of individuals. 3D Asset Studio owns assembled/rigged asset integration and collision proxies. Living Worlds supplies wind or other environmental signals, Shader Atlas owns specialized materials and Procedural WebGPU owns large-scale GPU execution. Interaction & Simulation owns physical contacts and logical state. Keep one deformation function applied once, seed identity and anchors stable across visual quality. On a shared brief, return the observation that matters to the lead within the same review.

## Identify the structure that gives the form its identity

Choose a fixed anchor, repeated unit or branch and one meaningful variable. State how negative space, ratios, taper, growth order and directional constraints distinguish the organism or cultural motif. Inspect rest and demanding pose or close detail. For photographic human/animal anatomy do not mistake an elegant parameterization for proof; use an authorized reference, sculpt or rig where needed. For expressive works match a chosen visual logic and note the interpretation.

Use a local parameterization with explicit dimensions, seed and persistent IDs. Keep topology stable under ordinary settings and use deterministic relationships for branch or specimen variation. Separate a broad form field from fine detail and temporal changes. Subdivide where the visible silhouette, contact or light response merits it. Filter noise instead of changing the seed every frame. Wind may travel with lag from root to tips; maintain anchored parts and avoid accidental detachment.

## Select a recipe and preserve the receiver

Read relevant **[v1.1 library and implementation recipes](references/v1.1-playbook.md)** for curves, symmetry, branching, genome, rhythmic deformation, SDF, material fields and inspector adapters; all paths there are relative to skill root. Keep trusted graph names and functions bounded, re-use cached buffers and preserve the host's time/seed. Dispose obsolete geometry and keep source editable. For a static pattern, choose simple geometry over interactive simulation unless the request benefits from it.

Identify the deformation and normal basis at rest and after bend. If a cut or replay changes camera, actual persistent marks and anatomy should not alter unless simulation state changes. Check a second seed and a withheld viewpoint. For geometry where overlap or fold changes contact, forward actual displaced representation and limitations to Interaction & Simulation; do not invent a physics solver as a rendering convenience. See [form and terrain diagnostics](references/physical-craft.md).

## Verify a living or evolving form

Compare rest, peak, recovery and low-detail silhouette. Test extreme inputs, independent seeds, reset and two replays of identical histories. Inspect mirrored winding, seams, thickness, normals and crossings. Verify anatomy under moving side or grazing light, not only a hero shot. A mathematical test supports only that property's result; browser captures or actual hardware measurements are separate. Report the identifying improvement, cost, surviving limitations and a proof artifact.

## Grow from an environmental field

Sample bounded moisture, exposure or temperature at stable root positions. Use a seeded growth curve with separate saturation and recovery thresholds. Define the rest form and pivot before applying wind, bending or targeted restoration. Keep cosmetic flutter independent from authoritative growth. Reuse the same specimen seed as distance changes.

Compare neighbouring wet and dry specimens across a full cycle, terrain edit and restored session. Check root contact and continuity at the LOD boundary. A scene with decoration disabled should still yield the same harvest.

Technical reference · [MOTE, land](https://github.com/EddizEge/mote/blob/main/src/sim/land.ts)

## Keep the history of growth

For growth that should remember an environment, sample the environment at the growth front. Store deposited structure separately from the next active frontier. Compute all neighbour decisions against a frozen previous step and commit together. Test symmetry with uniform conditions and a seeded perturbation to break it intentionally.

For flexible plants, retain branch ancestry, rest anchors and local stiffness. A gust rotates each child about the carried parent frame. Check roots stay fixed and tips lag. Lower detail by pruning smaller descendants while retaining trunk identity and attachment points. Compare at two update rates and after reset.

Study · [life-of-a-snowflake](https://github.com/RezAIT00/agent-demos/tree/main/prompts/life-of-a-snowflake)

## Reconstruct how a surface came apart

A damaged edge can explain the shape of nearby rubble. Start with the intact construction and choose a failure that fits its joints. A tiled wall sheds thin plates over a coarse backing. A broken slab leaves thicker pieces with related fracture directions. Place the largest fragments where gravity and support could leave them, then add fines where they collect. Preserve intact stretches for contrast.

Inspect the missing volume and deposits from the side. If the debris implies a larger break than the opening, reduce it or explain a second source. When the damage fits entirely inside a surface highlight, Shader Atlas can represent it without another mesh.

[Optional cases](references/cases.md) · Does reduced detail preserve the history and identity of a specimen?

## [Descent comparison](../../../../game-director/references/descent.md)

Wind can scour a crest and deposit material behind it. Reverse the field and inspect where the displaced material goes.

## Will a generated branch still support the pose?

Preserve the branch attachment and its local surface frame across detail changes. Rotate the tree and inspect a held grip. If only twig shadows jitter, keep the topology and inspect shading. If the perch moves, check branch identity before increasing tessellation.
