"""Helpers for disposable background Blender 4.x+ processes."""
import bpy
import json
from pathlib import Path


def begin(source,out):
    if not bpy.app.background:
        raise RuntimeError("fresh background process required")
    source = Path(source).resolve(strict=True)
    folder = Path(out).resolve()
    folder.mkdir(parents=True,exist_ok=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ext = source.suffix.lower()
    if ext=='.glb':
        bpy.ops.import_scene.gltf(filepath=str(source),disable_bone_shape=True)
    elif ext=='.blend':
        bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    elif ext=='.obj':
        bpy.ops.wm.obj_import(filepath=str(source))
    elif ext=='.fbx':
        bpy.ops.import_scene.fbx(filepath=str(source))
    else:
        raise ValueError("supply trusted GLB, OBJ, FBX or BLEND")
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.context.scene.objects if o.type=='MESH']
    if not meshes:
        raise ValueError("no mesh imported")
    return folder,meshes


def select(items):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in items:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = items[0]


def write(folder,report,fbx=False):
    (folder/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False))
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/'master.blend'))
    bpy.ops.export_scene.gltf(filepath=str(folder/'asset.glb'),export_format='GLB',
                              export_animations=True,export_cameras=False,export_lights=False)
    if fbx:
        bpy.ops.export_scene.fbx(filepath=str(folder/'asset.fbx'),add_leaf_bones=False,
                                  bake_anim=True,bake_anim_simplify_factor=0.0)
    for name in ('master.blend','asset.glb')+(('asset.fbx',) if fbx else ()):
        if not (folder/name).stat().st_size:
            raise ValueError(name+' export failed')
