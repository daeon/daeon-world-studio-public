# Recipe: crystals and repeated growths

## Representation

Treat a crystal stroke as a distance-resampled path with a tangent frame at each candidate site. Each site owns a stable rank and latent scale, azimuth, lean, facet variation, hue, and phase.

## Pipeline

1. Capture object-local surface samples.
2. Resample or simplify the centreline by distance.
3. Place candidate sites at stable path distances or with a seeded surface distribution.
4. Build one crystal base geometry and instance it.
5. Orient each instance from `N`, `T`, and `B`; apply deterministic lean around the tangent frame.
6. Reveal by path distance or rank instead of reallocating instances.
7. Use facet normals, roughness, and controlled emission before adding transmission.

## Controls

Keep growth front, density, height, lean, hue, and pulse allocation-free. Rebuild only for a changed base topology, maximum capacity, seed, or source path.

## Watch for

Independent frame construction can flip crystals. Transmission can make a dark crystal appear black if the environment is not valid. Thousands of transparent crystals can become fill-rate bound even with instancing.
