# Parametric assembly and advanced geometry

Use an approved existing design or invent an original one in scope. Create one source recipe, a stable seed, and a separate output directory for each revision. Work in project-owned copies. Commands assume the skill root and a pre-existing scratch parent O. The code route needs Python 3.10+ with no third-party packages.

## Numbers before geometry

1. Annotate side, front and top references in the coordinates of assets/views.json. Read references/review.md for calibration. Identify every major part, endpoints along its dominant axis, width, height, material, datum, parent, constraints, role in motion and measurement uncertainty. Record missing measurements as estimates, with provenance in source. Avoid false precision.
2. Copy assets/assembly.json. Set the critical variables once. Run `python3 scripts/assembly.py design.json "$O/plan" --plan` to resolve the dependency order and parameter values before making vertices. Inspect parts.json. This checks parameter ranges and parent references only. Validate actual shape, extents and contact during the build. Respect explicit approval checkpoints before costly runs. Otherwise resolve ordinary choices and continue.
3. Start with one part or its dependency branch. Test the smallest destructive or ambiguous operation on a copy. Use names and a compact measurement table to resume long work. Rebuild shared interfaces and test the complete assembly before delivery.
4. Run `python3 scripts/assembly.py design.json "$O/built"`. Preserve design.json as source. Output includes parts.json, model.glb, model.json, measurements.json and a completion marker. Reads of the exported positions catch float precision collapse. Do not consume a failed folder. Sidecar model.json is evaluated geometry, distinct from the input recipe.
5. Rebuild the previous stable assembly or a reduced version. Run `python3 scripts/inspect_rigid.py "$O/low/model.glb" --match "$O/built/model.glb" --limit 500 --tolerance .001`. This example allows 1 mm changes to each bounding corner and mount. Run silhouette checks as well. Unchanged bounding boxes can hide a wrong profile. Use the same names through LOD changes. If merging parts intentionally, compare the retained sockets and assembled silhouette separately.

## Recipe contract

| Field | Meaning |
| --- | --- |
| format and units | assembly-2, m. Y up, +Z model front, X across, parent translations only. Convert once at the boundary. |
| parameters | Each named item has a numeric value, optional min, max and source. Reference with "$height" or {"param":"height","scale":0.5,"offset":0.02}. No executable expressions. |
| parts | Array of unique id, optional parent, local at in metres, shape, optional linear rgb, metal and rough in [0,1]. Skip shape for a named socket. Set dimensions to expected XYZ extents with tolerance in metres. |
| constraints | For gap use axis x, y or z. Gap is low face of b minus high face of a on that axis. Negative means overlapping projections. Distance measures separation of world origins. Set min and max in metres, including planned clearance. |
| budget and bounds | Triangle ceiling and optional world minimum and maximum corners. Bounds exclude empty socket nodes. Avoid hardcoding an arbitrary budget for every asset. |

Model simple relations with parameters. For linked rotations, a full constraint solver, continuous collision or skinning use the host's scene graph. For a rotated rigid mesh rotate points around its pivot before export. Axis-aligned gaps cannot prove surface contact. Test collision at both limits, an intermediate point and peak load. Sweep through motion for fast, thin parts.

## Shape recipes

| Shape kind | Inputs and limits |
| --- | --- |
| box | size [width,height,depth], base centered |
| lathe | profile of [height,radius] pairs, sides. Positive radii, increasing height. Use sectors divisible by four when exact cardinal extents matter. |
| loft | rings with matching point counts in order +X toward +Z. Open ends with caps false. Avoid concave fan caps. |
| sweep | path of [x,y,z,radius] controls, sides, steps per span, caps. Catmull–Rom interpolation and transported frames. Check overshoot, twist and bending radius. |
| triangles | points and integer faces, CCW viewed externally. Include only nondegenerate triangles. |
| field | tree, low, high, cells. Extract the zero surface of a negative-inside signed field on a bounded grid using marching tetrahedra. |

Use optional subdivisions for shared midpoint splitting. Every level multiplies the triangle count by four. For a curved result pass a projection function to forms.subdivide in code. Plain splitting preserves planes. Use limit-surface subdivision with crease rules in a DCC when smooth continuity is required.

```json
{
  "kind":"field","low":[-0.6,-0.6,-0.6],"high":[0.6,0.6,0.6],"cells":20,
  "tree":{"op":"subtract","a":{"op":"box","half":[0.4,0.35,0.4]},
          "b":{"op":"sphere","center":[0,0.31,0],"radius":0.27}}
}
```

Combine box and sphere with union, intersection, subtract or blend. Blend takes a positive radius. For other primitives call forms.implicit with a finite scalar function over XYZ tuples. Enclose the entire field with positive margin. Keep the smallest feature several cells wide. Check a doubled sampling rate and compare volume and edge counts. The result is tessellated geometry, unsuitable as an exact engineering solid. Preserve the analytic source.

## Browser-only construction

Copy assets/runtime.mjs into the project. Use turn(profile, segments) for an open smooth surface of revolution with UV seam and indexed typed arrays. Add caps or separate end parts where visible. Use geometry(THREE, buffers) to construct a BufferGeometry with the host's Three.js. Use assemble(THREE, data) with trusted rigid-1 JSON for complete rigid hierarchies. Add root to the scene, access parts by stable ID and call dispose when releasing it. Share the host's existing renderer and materials. The raw buffers are also suitable for WebGL, WebGPU and native buffer adapters. Pass the correct 16-bit or 32-bit index type.

```js
import {turn} from './runtime.mjs'
const {position, normal, uv, index} = turn([[0, .24], [.6, .13], [.8, .15]], 32)
```

For mobile, move unchanged generation to build time or cache by seed and parameter tuple. Share immutable geometry. Preserve local mounts through detail switches. Measure peak cost during swaps. Keep the old asset until a tested replacement is ready.
