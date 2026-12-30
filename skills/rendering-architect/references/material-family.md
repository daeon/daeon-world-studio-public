# One repair, multiple weather states

## Decide what stays fixed

Choose two points on a curb where a repair meets its surroundings. Trace the edge in flat colour first. If the repair moves between rain states, inspect UVs, structural seeds, source resolution and export target before touching specular response. If the edge holds and the glint moves, vary the light and view separately. Inspect roughness packing, transfer function, tangent orientation, filtering and reflection history.

In Material Maker, lock the structural subgraph's random nodes. Feed one repair mask to base pigment, seam depth and roughness. Use independent parameters for dust and pooled water. A single weather input can darken pigment and narrow the highlight. Keep persistent tire tracks anchored to their host state. A shiny spot by itself never changes traction. Hand off physical response to Interaction & Simulation and asset UVs to Asset Studio.

## Build the Enghelab asphalt pilot

From Visual Studio with Python 3.10+, NumPy, SciPy and Pillow, point O at a scratch directory. Supply a fresh destination every time. This local generator is an editable Python recipe independent of the optional desktop application.

```sh
python3 scripts/material_family.py probe
python3 scripts/material_family.py bake "$O/road" --seed 91 --weather 35 --sizes 512 256 128
python3 scripts/material_family.py bake "$O/rain" --seed 91 --weather 41 --sizes 512 256 128
```

The largest requested size defines the master. Generate all tiers in one invocation, or retain the same master size across runs. The four-metre periodic patch uses one structural seed. A second seed creates separate water and dust fields. The outputs are candidate source maps. manifest.json lists recipe settings and per-file hashes. For a ledger job, declare the generator script as an input and supply the explicit command arguments `python3 {input:generator} bake {out} --seed 91 --weather 35 --sizes 512 256 128` to World Architect's job runner. Preserve all seeds and sizes in the job settings.

| Tier file | Sampling and test |
| --- | --- |
| repair.png | Linear coverage. Compare edges and downsampled coverage across tiers. Wet and dry refer to this one mask. |
| normal.png | Linear tangent normal, positive Y. Check a grazing light from both sides and mirrored seams. The normal is shared. |
| dry-base.png and wet-base.png | sRGB base colour. Decode to linear before blending with the host's wetness value. |
| dry-orm.png and wet-orm.png | Linear packed channels. R is neutral occlusion, G roughness, B nonmetal. Compare the moving highlight with constant albedo. |

Check a tiled section at rest and during motion at the closest camera distance, with a fixed light then a moving light. If a low tier loses a recognizable patch, increase mask resolution or retain the edge analytically before adding whole material samples. Inspect the actual compressed mip chain on device. When blending two maps would exceed the sampling budget, switch by scene, use an analytic adjustment or retain the established surface. Compare frame time on the same route.

## Export a trusted .ptex

Use MATERIAL_MAKER_BIN for the installed executable. Read the graph's exact export profile and generated PNG names. Substitute those values for the example variables. The runner invokes the local CLI once, checks the input hash, saves diagnostics, rejects reported target substitutions and checks every declared image and dimension. It expects the upstream CLI's export diagnostic. If a version emits different diagnostics, check the installed exporter before changing the parser.

```sh
python3 scripts/material_family.py maker "$GRAPH" "$O/maps" --profile "$PROFILE" \
  --size 512 --expect "$BASE_PNG" "$NORMAL_PNG" "$PACKED_PNG"
```

An export profile can include scripts. Use a reviewed local graph and trusted profile. The CLI can choose the nearest profile name when an exact one is missing. An absence of a substitution warning cannot prove channel meaning. Supply a known normal ramp and metallic patch, and inspect both in the target. Keep the prior export if they disagree. The local regression uses a simulated CLI for the log and file checks. A desktop export requires a separate real-tool run.

[Seed inheritance](https://rodzill4.github.io/material-maker/doc/nodes_common.html) · [Profile selection](https://github.com/RodZill4/material-maker/blob/master/parse_args.gd) · [Target formats](https://rodzill4.github.io/material-maker/doc/export.html)

## Edit an aggregate material in Material Maker

Open [asphalt.ptex](../assets/asphalt.ptex) on a working copy. One locked cellular field feeds binder colour, finish, relief and depth. Adjust Finish alone, then move the seed, and compare the output. This five-node graph is a separate authoring example. The three-tier wet and dry repair family above uses the Python recipe and has different output names.

```sh
python3 -B scripts/material_family.py maker assets/asphalt.ptex /tmp/asphalt-orm --profile 'Godot/Godot 4 ORM' --size 1024 --expect asphalt_albedo.png asphalt_orm.png asphalt_normal.png asphalt_heightmap.png
```

The example follows [Material Maker's node definitions](https://github.com/RodZill4/material-maker/blob/bc8ed144edba4229d50913ad485664b7bc40b6af/addons/material_maker/nodes/material.mmg). Confirm the installed profile, .tres references, height polarity and tangent normal in Godot. The graph structure and adapter diagnostics were checked separately. Native export remains unverified.
