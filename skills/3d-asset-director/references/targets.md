# Target recipes

## Code without an editor

Use the host language directly when appropriate. For dependency-free Python 3 generation, resolve this skill's absolute path as S and use a fresh output directory O. Run these examples in a shell with those variables set.

```sh
python3 "$S/scripts/beacon.py" "$O/marker" 24
python3 "$S/scripts/beacon.py" "$O/far" 8
python3 "$S/scripts/inspect_rigid.py" "$O/far.glb" --limit 300 --match "$O/marker.glb"
```

Use scripts/inspect_rigid.py only on meshkit GLBs. It checks serialized positions, face normals, reachable nodes and bounds. Use --match only for identical assemblies with fixed anchors, per-part extents and overall bounds. Adjust --tolerance in metres for deliberate LOD deviations. It cannot detect inside-out solids when normals also face inward.

Copy scripts/meshkit.py and an adapted generator beside each other into the project for standalone rebuilds. Replace the example with actual subject geometry. Pass a stem without an extension. The writer emits GLB and a matching rigid-1 JSON sidecar, overwriting that stem. Use simple portable unique node names. Supply parents before children.

```python
from meshkit import Asset, box, lathe, loft
a = Asset()
a.add("Base",box(.6,.08,.4),rgb=(.1,.2,.3))
a.add("Turn",at=(0,.08,0),parent="Base")
a.add("Dial",lathe([(0,.12),(.04,.12),(.05,.11)],32),parent="Turn")
print(a.write("control",limit=500))
```

- Use metres, right-handed Y up, +Z model front, local translations and linear RGB. Box is base centered. Lathe uses positive radii. Loft joins matched XZ rings from bottom to top, ordered from +X toward +Z, with convex caps by default. Pass `caps=False` for open ends. For arbitrary geometry pass `(points, triangle_index_triples)` to add, CCW viewed from outside. Rotate vertices about their local pivot before adding if needed.
- Expect expanded flat triangles, per-part materials, translations and empty sockets. Bounds are min/max in assembly space. Sidecar nodes carry name, parent, at and optionally p and n (expanded position and normal triples), rgb, metal and rough. Keep the sidecar offline unless the adapter needs it. Use a richer writer for skins, smooth indexed surfaces, texture UVs, tangents, animation or complex transforms. Do not expand dense geometry into source text.
- For browser use, load GLB through the existing loader or emit typed arrays directly. For Three.js use BufferGeometry position and normal attributes from flattened p and n, MeshStandardMaterial with linear factors, and groups for empty pivots. Parent by ID and apply local at. For raw WebGL/WebGPU use the host's buffer layout, coordinate convention and culling. Instance repeated parts. Test actual served paths, offline constraints and release resources on teardown.

## Godot 4

For a code build copy assets/rigid.gd into the project. Feed trusted data from the generator or construct the same dictionary in GDScript. Skip JSON parsing for frequently generated meshes. Build once and reuse resources.

```gdscript
var data = JSON.parse_string(FileAccess.get_file_as_string("res://marker.json"))
var model = preload("res://rigid.gd").build(data)
add_child(model)
```

The adapter creates ArrayMesh surfaces and named children with owners for PackedScene packing. It reverses triangle winding once for clockwise fronts. Keep +Z model front distinct from camera forward. Include JSON in export filters when loaded at runtime, or pack and save the result in a tool script. Use SurfaceTool for incremental streams, MultiMesh for repetitions and simple independent collision shapes. Alternatively import GLB, wrap in an inherited or parent scene and keep game logic outside regenerated content. Exercise the scene after import and in an exported build if available.

## Unreal Engine 5

Decide between an editor asset, runtime mesh and imported file. Check the target version and enabled modules. For editor authoring use Modeling Mode or Geometry Script on a transient Dynamic Mesh. Append or sweep profiles, compute normals and UVs, then bake to a new Static Mesh asset. Set pivot, collision, material slots, sockets and LODs. Keep a separate Blueprint for interaction. Check editor-only operations before packaging. Use the project's supported importer for GLB or FBX and inspect the resulting hierarchy before wiring logic.

For a small native code fixture, enable ProceduralMeshComponent and add its module to the target's Build.cs dependencies in an authorized project. Run `python3 "$S/scripts/unreal.py" "$O/marker.json" "$O/Recipe.h"`. Include the generated header in one actor implementation. For multiple recipes give each a distinct namespace. The generated functions use the UE5 four-UV CreateMeshSection signature. Inspect the local header for differences. Use an existing root and run once, e.g. in BeginPlay. Keep the indexed names mapped to the JSON node IDs for sockets. Example inside an AActor method:

```cpp
TArray<USceneComponent*> Nodes;
AssetRecipe::Assemble([&](int32 Id, int32 Parent, FVector Offset, bool Geometry,
                          FLinearColor Color, float Metal, float Rough) {
    UProceduralMeshComponent* Part = Geometry ? NewObject<UProceduralMeshComponent>(this) : nullptr;
    USceneComponent* Node = Part ? static_cast<USceneComponent*>(Part) : NewObject<USceneComponent>(this);
    AddInstanceComponent(Node);
    Node->SetupAttachment(Parent < 0 ? GetRootComponent() : Nodes[Parent]);
    Node->SetRelativeLocation(Offset);
    Node->RegisterComponent();
    Nodes.Add(Node);
    if (Part) {
        AssetRecipe::BuildPart(Id, *Part);
        // Bind slot 0 to a project material instance using Color, Metal and Rough.
    }
});
```

Supply the project's material with matching parameters and bind it via SetMaterial. The sample leaves collision disabled. Add simplified components for gameplay. Keep component references for later updates and remove old instances before rebuilding. For substantial meshes use native arrays, streamed buffers or cooked assets instead of a large header.

The code adapter converts metres to centimetres and maps (x,y,z) to (z,-x,y) for +X front and +Z up. Apply only the basis change to normals. The reflection flips winding, so the emitted index sequence is unchanged. Inspect one-sided culling, left/right, normals and root scale in engine. Never apply this conversion again to a file whose importer already converted it. Test a packaged target as well as Play In Editor.

## Blender and other authoring tools

Use a local scene copy for live edits. Inspect selected objects, dimensions and mode first. For repeatable work use bpy or bmesh, named collections and deterministic modifier order. Keep non-destructive sources. Apply modifiers on an export copy where compatible with shape keys and skinning. Bake unsupported procedural channels. Export only intended objects with the host's unit and animation settings. For the kit GLB path, run:

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/scripts/preview.py" -- "$O/marker.glb" "$O/views"
```

Use a fresh background process only. The script clears its scene, imports the GLB, prints mesh bounds and renders three auto-framed PNGs for inspection. For comparisons across size changes lock the same center and ortho scale. Use an independent host view for final shading.

For Houdini, Maya or other tools translate the same part graph into native nodes, scripts or asset definitions. Keep procedural controls and export the evaluated copy. For Unity use Mesh vertex, triangle, normal and UV streams, submeshes per material, separate pivots and colliders, then save a prefab via editor code. Check index range, bounds, winding and imported scale. For an unfamiliar target implement one asymmetric calibration object, a material and a child mount, load back, verify, then scale up. Preserve native rig data when an interchange format loses constraints.
