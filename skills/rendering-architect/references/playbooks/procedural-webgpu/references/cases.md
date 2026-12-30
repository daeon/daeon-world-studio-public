# Procedural Rendering · cases

Does changing the work order change which specimen appears? Start with the unchanged scene. Pick one comparison that could change your decision. Return to the [playbook](../PLAYBOOK.md) when you know which cause to test.

## Listen for what the world makes someone feel

Expose bounded, stable observations from GPU fields only when meaningful sound requires them. Prefer existing CPU signals; avoid frame-rate readbacks, per-particle sound emitters, and making simulation depend on the audio consumer. Compare identical field values across quality levels.

## Traversal check

Compare reduced compute density against a reference line. Keep navigable boundaries consistent.

## Measure the pass boundary

Remove the depth read while keeping particle coverage constant. If the gain exceeds that of halving particle count, investigate attachment resolves or a pass split on the target GPU. Recheck the node path separately on a WebGL fallback. Choose simpler edges when hardware cost dominates the benefit.

## Where does pose work belong?

Hold actor IDs, sample times and shadows fixed. Compare a CPU pose cache with one uploaded palette shared by all cameras. Include allocation peaks and first-use compilation. A GPU win that removes room for a nearby street can cost more on the next turn. Retain a small CPU control.

## A close pass

Measure shaded pixels as well as particle count. A bounded analytical plume may still cost more than a sparse instance buffer.

## Field judgement · ecological encounters

Compare a sparse alarm front on CPU with the GPU result after changing workgroup size. If propagation jumps an extra neighbour, separate prior and next buffers. Keep tiny groups on CPU when transfer dominates.

## Which seed survives a change of work order?

Compare two overlapping patches generated with the same site coordinates and opposite dispatch order. Reeds should retain identity where habitat stays unchanged. A shifting border suggests unstable keys or conflicting writes. If generation is stable and rarely repeated, time a cached version before adding another compute pass.
