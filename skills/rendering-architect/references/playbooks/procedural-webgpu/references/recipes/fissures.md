# Recipe: fissures, veins, and cracks

## Representation

Use a graph or set of branching centrelines. Store each node/segment in host-object local space with stable branch ID, distance, width, depth, rank, and seed. Use ribbons for visible cracks and a separate mask for darkening or emission.

## Pipeline

1. Start from a surface anchor or user stroke.
2. Generate branches from a deterministic graph walk or distance field.
3. Transport a frame along each path; preserve branch junctions.
4. Realize each segment as a ribbon/grid or batched line geometry.
5. Reveal with a front along path distance and damage coverage thresholds.
6. Add surface displacement or material darkening only after the crack silhouette reads.

## Controls

Damage, reveal, width, emission, and branch visibility should modify existing records. Branch depth, topology, or maximum segment count are layout controls and may require an explicit rebuild.

## Watch for

Do not confuse a screen-space line with a surface-attached crack. Avoid z-fighting by using a measured surface offset or host-material mask. Keep intersections deterministic so branch changes do not reroll unrelated branches.
