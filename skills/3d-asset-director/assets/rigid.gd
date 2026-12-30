# Godot 4. Load trusted rigid-1 JSON from meshkit. Keep +Z as model front.
extends RefCounted

static func v(a: Array) -> Vector3:
    return Vector3(a[0], a[1], a[2])

static func build(data: Dictionary) -> Node3D:
    assert(data["format"] == "rigid-1")
    var root := Node3D.new()
    root.name = "Assembly"
    var by_id := {}
    for item in data.nodes:
        var child: Node3D
        if item.has("p"):
            var vertices := PackedVector3Array()
            var normals := PackedVector3Array()
            for i in range(0, item.p.size(), 3):
                for j in [i, i+2, i+1]:
                    vertices.append(v(item.p[j]))
                    normals.append(v(item.n[j]))
            var arrays := []
            arrays.resize(Mesh.ARRAY_MAX)
            arrays[Mesh.ARRAY_VERTEX] = vertices
            arrays[Mesh.ARRAY_NORMAL] = normals
            var mesh := ArrayMesh.new()
            mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
            var mat := StandardMaterial3D.new()
            mat.albedo_color = Color(item.rgb[0], item.rgb[1], item.rgb[2]).linear_to_srgb()
            mat.metallic = item.metal
            mat.roughness = item.rough
            mesh.surface_set_material(0, mat)
            var instance := MeshInstance3D.new()
            instance.mesh = mesh
            child = instance
        else:
            child = Node3D.new()
        child.name = item.name
        child.position = v(item.at)
        var anchor: Node3D = root if item.parent == null else by_id[item.parent]
        anchor.add_child(child)
        child.owner = root
        by_id[item.name] = child
    return root
