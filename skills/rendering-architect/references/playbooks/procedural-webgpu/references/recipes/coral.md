# Recipe: coral, fungus, and branching colonies

## Representation

Model a colony as a deterministic branching graph with a compact segment record: parent, depth, start, direction/frame, length, radius, rank, phase, and seed. Realize segments as instanced tapered tubes, cards, or a merged surface depending on silhouette and count.

## Pipeline

1. Pick a seed anchor or distribute colony roots on a surface.
2. Generate the graph once using stable branching decisions and bounded depth.
3. Compute frames and radii from parent state; repair degenerate directions.
4. Batch segments by topology/material.
5. Animate growth using per-segment distance/depth and a shared pulse or flow field.
6. Shade the host contact, body, and tips as related but distinct responses.

## Controls

Growth front, pulse, color, and tip emission should be uniforms or thresholds. Branch depth and maximum capacity require regeneration; preserve the seed when rebuilding.

## Watch for

Avoid recursively creating object hierarchies for every branch. A graph plus instance buffers is easier to update, serialize, and dispose. If the silhouette requires watertight unions, accept that a generated mesh or compute path may be justified and measure it separately.
