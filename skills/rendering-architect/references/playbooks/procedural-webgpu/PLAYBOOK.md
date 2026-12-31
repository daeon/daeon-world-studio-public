---
name: procedural-webgpu
description: "Procedural Rendering. Formerly Procedural WebGPU. Profile and scale instances, fields, buffers and compute with CPU or GPU backends, including WebGL, WebGPU and TSL. Lead when a new procedural form must also scale to many instances. Consult Morphogenesis for the form. Leave material math to Shader Atlas and game population to the host."
---

# Procedural Rendering

Choose where a procedural effect lives by the observable cost and stability of its representation. Keep the current backend unless measured limits justify a change. A single static object may need only a cached mesh.

For a new fern at meadow scale, read Morphogenesis for one convincing fern. Check one marked frond at rest and in a gust before multiplying it. When scaling an approved mesh, leave its form alone.

## Which result is allowed to arrive late?

A delayed particle burst can be discarded after a cut. A delayed eligibility result can authorize an obsolete offer. Keep eligibility on the host and invalidate cosmetic work by revision when a district unloads.

## Keep identity while scaling a population

Use a stable per-instance identity for persistent placement and separate variation for transient detail. Swap density tiers during a turn. If silhouettes shuffle, inspect sampling order and seed inheritance before increasing instance counts.

## Protect the event at low quality

Freeze the inputs to a sweeping beam and compare its leading edge across resolutions, refresh rates and a recovered device. Sample the host clock once per frame. If undersampling breaks the edge into false pulses, start with an analytic silhouette and spend extra samples on soft scattering. Preserve an accessible low-flash presentation and reset stale history after a cut.

## How much precision does a tiny stamp need?

Accumulate by travel or fixed ticks and retain fractional contributions when quantization matters. Compare many small writes with a few large ones at a tile seam. Use a cheap visual texture if no future decision consumes the values. Keep readback off the critical path.

## Keep expensive field updates local

For a slow moving occluder, try a coarse outer field with a smaller responsive inner window. Invalidate on displacement and light change. Compare the overlap against a single reference field at grazing light. If dispatch and transfers dominate, keep the analytic or CPU version. Test a camera jump before trusting temporal reuse.

Study · [Ikar source archive](https://ikar.xtrslab.com/ikar-izvorna-koda.zip) · src/relief.js · 1–15. This is a design exercise derived from the code.

## Move work only when its dependencies change

For a small changing layer, compare compact CPU projection and one instanced draw with a compute pass. The CPU may already know the centers for advection. At scale, keeping visibility, compaction, sorting and draw counts on the device can avoid a synchronization stall. Demonstrate where the crossover lies on the target backend. A worker helps long generation tasks if packing and transfer do not erase the win.

Write down the dependencies of each cached result. A post-process jitter that only translates an already conservative draw can leave the order valid. A changed eye, streaming page, deformation, visibility boundary or extent often cannot. Invalidate before partial writes, publish only completed results, and check the last good frame during a failed upload. On a delayed sort, compare a rapid reversal against a synchronous reference before widening culling or changing backend.

[Gaussian-Splat-Lite study · ProjectedSplats.js](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/blob/3197d6b054b6245acf386552718b5fd41519179c/src/rendering/webgpu/ProjectedSplats.js)

## Separate appearance from game state

Own CPU/GPU execution boundaries, procedural instance layout, dispatch, buffer lifetime, fallback and profiling. Morphogenesis owns specimen structure. Gaussian Splat Director decides whether a splat representation fits. Motion & Biomechanics Director owns articulation timing. Shader Atlas owns field mathematics; Interaction & Simulation owns logical population, contact and hits. Visible tier, density and asynchronous render availability may not change persistent logical population, rewards or object identity. Apply each deformation once. On a shared brief, return the observation that matters to the lead within the same review.

## Describe the smallest valid representation

Read the current host backend and actual installed renderer APIs. State intent, deterministic anchor, topology, coordinate spaces, seed, expected scale, control update rate, resource lifetime and likely bottleneck. Choose simple cached geometry, instancing, local procedural fields or compute according to the phenomenon and measurement. Keep picking and one-time path/topology work on CPU unless measured evidence warrants change. Surface actions should be based on accumulated path distance, not browser event frequency. Store persistent anchors in receiver-local coordinates, not the camera projection, and preserve latent variation when detail changes.

For a moving surface, define which world tick and coordinate each consumer observes. A GPU probe arriving late must not restore obsolete simulation or mark state. Keep sampling, display and simulation clocks distinct. Use a compact readback only when necessary, with generation and originating tick/pose and an explicit stale-result policy. Critical discrete inputs require a correctly timed or conservative physical representation from the Interaction & Simulation. See [runtime and evidence](references/physical-craft.md).

## Make performance a delivered property

Check actual initialized backend and features, not declared configuration. Establish a minimal slice before population scale grows. Record cold first usable frame separately from warmed input and frame pacing. Distinguish CPU dispatch, GPU render/compute and readback synchronization. Track draw calls, uploads, active instances, memory and late jobs. Verify resource cleanup on remount and on asynchronous completion after disposal. Compare equal-cost quality or comparable-quality cost; include a constrained device or actual lower-tier profile. Do not present offline stepping or emulation as a device benchmark.

Use existing [v1.1 toolkit and its reference routing](references/v1.1-playbook.md), with paths interpreted from skill root, for the coordinate, seed, paths, fields and instancing recipes. Static API lint is a tool-specific adapter, not a universal engine rule. Keep the runtime selected by the project, and gracefully fall back where unavailable. Test first frame after cut, reset, pause, quality change and reconnect with a known fixed scene. Log actual checks, unaffected state and unverified limitations.

## Scale mutable fields and volumes

Use dirty tiles and a stable source plus scratch destination for neighbourhood edits. Bind displaced terrain and normals to the same field revision. Match coarse and fine patch edges with shared samples or morph bands. Batch repeated debris by part ID. Keep CPU fallback data authoritative if physical queries must remain available without GPU readback.

For expensive volumes, benchmark interleaved samples with reprojection against a lower-resolution pass. Reject history on disocclusion, camera cuts, resize or edits. Test seams, mobile precision, context loss and a fast pan. Give measured upload, allocation and GPU costs to Performance Director for tier decisions.

Technical reference · [MOTE, terrain](https://github.com/EddizEge/mote/blob/main/src/render/terrain.ts)

## Keep CPU and GPU layouts in agreement

Define field type, alignment, byte offset, stride, count and units once. Generate the host writer and shader declaration from that description when practical. Exercise vec3 padding, the first and last records, and a partial final dispatch using unique sentinel values. Test a resize and buffer reuse for stale bounds.

For crowds or vegetation, select detail by projected radius with hysteresis. Preserve the instance ID and animation phase while changing representation. Compare sparse and dense scenes across the real backend and a fallback. Keep gameplay population separate from the visible draw count.

Study · [hollowmere](https://github.com/RezAIT00/agent-demos/tree/main/prompts/hollowmere)

## Find the smallest moving part of a lighting pass

When a lamp crosses a mostly static scene, inspect which records and which pixels actually change. Reuse static geometry and update moving light data separately. For a few lamps a simple draw may beat rebuilding a spatial index. For broad overlap, compare tile lists against that draw, including construction and empty tiles. A crowded tile needs a defined overflow policy that preserves important light sources.

Move one light across a tile boundary, remove it and resize the view. Watch for stale entries, one-frame gaps and duplicate contributions. Compare a dense intersection with a quiet street. Ask Rendering Architect which passes depend on the list before sharing or caching it.

[Optional cases](references/cases.md) · Does changing the work order change which specimen appears?

## [Descent comparison](../../../../game-director/references/descent.md)

Test the same signed coordinates on both sides of zero. Different rounding near a tile boundary can move a crest by a cell.

## What can be prepared before the shot?

A fixed relief can use a precomputed field while light moves each frame. Compare upload and sampling cost with live evaluation on first appearance and replay. A changing boundary can invalidate a cached field more often than it saves work.
