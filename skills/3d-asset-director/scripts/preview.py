"""Launch only in a fresh background Blender process. Render imported GLB from three fixed directions."""
from pathlib import Path
import bpy,sys
from mathutils import Vector

source,output = map(Path,sys.argv[sys.argv.index('--')+1:])
if not bpy.app.background:
    raise RuntimeError("Use a disposable background process")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source.resolve()),disable_bone_shape=True)
scene = bpy.context.scene
bpy.context.view_layer.update()
meshes = [o for o in scene.objects if o.type=='MESH']
corners = [obj.matrix_world @ Vector(p) for obj in meshes for p in obj.bound_box]
low,high = [Vector(fn(a) for a in zip(*corners)) for fn in (min,max)]
center = (low+high)*.5
size = (high-low).length
print('IMPORTED',len(meshes),'meshes',sum(len(o.data.polygons) for o in meshes),'faces',low,high)
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.use_denoising = False
scene.render.resolution_x = scene.render.resolution_y = 448
scene.render.resolution_percentage = 100
scene.world = bpy.data.worlds.new('Studio')
scene.world.color = (.26,.28,.32)
for position,energy in [((-3,-4,5),3),((2,3,2),2)]:
    bpy.ops.object.light_add(type='SUN')
    sun = bpy.context.object
    sun.rotation_euler = (-Vector(position)).to_track_quat('-Z','Y').to_euler()
    sun.data.energy = energy
    sun.data.angle = .2
bpy.ops.object.camera_add()
camera = scene.camera = bpy.context.object
camera.data.type = 'ORTHO'
camera.data.ortho_scale = size*1.04
camera.data.clip_start,camera.data.clip_end = size*.005,size*10
output.mkdir(parents=True,exist_ok=True)
for view,axis in [('front',(0,-1,0)),('side',(1,0,0)),('hero',(1,-1.7,.8))]:
    camera.location = center+Vector(axis).normalized()*size*2
    camera.rotation_euler = (center-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath = str((output/(view+'.png')).resolve())
    bpy.ops.render.render(write_still=True)
