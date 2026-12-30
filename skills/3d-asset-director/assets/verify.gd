# Godot 4 CPU import and re-pack check. Run from a disposable project via pipeline.py.
extends SceneTree

func verify_rigid() -> Dictionary:
    var d = JSON.parse_string(FileAccess.get_file_as_string("res://source.json"))
    var root = preload("rigid.gd").build(d)
    var total := 0
    var bad := 0
    for child in root.find_children("*","MeshInstance3D",true,false):
        var a = child.mesh.surface_get_arrays(0)
        var p = a[Mesh.ARRAY_VERTEX]
        var n = a[Mesh.ARRAY_NORMAL]
        for i in range(0,p.size(),3):
            if (p[i+1]-p[i]).cross(p[i+2]-p[i]).normalized().dot(n[i]) > -0.999:
                bad += 1
            total += 1
    var packed := PackedScene.new()
    var result := packed.pack(root)
    root.free()
    if result == OK:
        result = ResourceSaver.save(packed, "res://native.scn")
    return {"triangles":total,"bad_faces":bad,"ok":total == d.triangles and bad==0 and result==OK}

func verify_glb() -> Dictionary:
    var doc := GLTFDocument.new()
    var state := GLTFState.new()
    var result := doc.append_from_file("res://model.glb",state)
    if result != OK:
        return {"ok":false,"import_error":result}
    var root := doc.generate_scene(state)
    if root == null:
        return {"ok":false,"scene_error":true}
    var meshes = root.find_children("*","MeshInstance3D",true,false)
    if root is MeshInstance3D:
        meshes.append(root)
    var triangles := 0
    var materials := 0
    var skinned := 0
    var textured := 0
    var bones := 0
    var tracks := 0
    var clips := []
    for o in meshes:
        if o.skin:
            skinned += 1
        for i in o.mesh.get_surface_count():
            var a = o.mesh.surface_get_arrays(i)
            var ind = a[Mesh.ARRAY_INDEX]
            var count = ind.size() if ind != null else a[Mesh.ARRAY_VERTEX].size()
            triangles += int(count/3)
            var mat = o.mesh.surface_get_material(i)
            if mat:
                materials += 1
                if mat is BaseMaterial3D and mat.albedo_texture:
                    textured += 1
    for s in root.find_children("*","Skeleton3D",true,false):
        bones += s.get_bone_count()
    for player in root.find_children("*","AnimationPlayer",true,false):
        for clip in player.get_animation_list():
            clips.append(clip)
            tracks += player.get_animation(clip).get_track_count()
    var packed := PackedScene.new()
    result = packed.pack(root)
    if result == OK:
        result = ResourceSaver.save(packed, "res://imported.scn")
    root.free()
    return {"triangles":triangles,"materials":materials,"textured":textured,"skinned":skinned,
        "bones":bones,"clips":clips,"tracks":tracks,"ok":triangles>0 and result==OK}

func _initialize():
    var results = {"glb":verify_glb()}
    var ok = results.glb.ok
    if FileAccess.file_exists("res://source.json"):
        results.native = verify_rigid()
        ok = ok and results.native.ok and results.native.triangles == results.glb.triangles
    var output = FileAccess.open("res://results.json",FileAccess.WRITE)
    output.store_string(JSON.stringify(results,"  "))
    output.close()
    quit(0 if ok else 1)
