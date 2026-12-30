"""Build a skeleton from measured joints, skin clean meshes and verify one action in Blender."""
import sys,math,json,argparse
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy,bmesh
from mathutils import Vector,Euler
from studio import begin,select,write


def prepare(meshes,spec):
    for o in meshes:
        if o.find_armature() or o.data.shape_keys or o.vertex_groups:
            raise ValueError('Use an unskinned working copy without shape keys or vertex groups')
        o.data = o.data.copy()
        world = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = world
        select([o])
        bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        distance = spec.get('weld_m',0)
        if distance>0:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=distance)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            bm.to_mesh(o.data)
            bm.free()
        if spec.get('voxel_m',0)>0:
            o.data.remesh_voxel_size = spec['voxel_m']
            bpy.ops.object.voxel_remesh()
        if spec.get('reduce',1)!=1:
            ratio = spec['reduce']
            if not 0<ratio<1:
                raise ValueError("reduction must lie between 0 and 1")
            mod = o.modifiers.new("Reduce",'DECIMATE')
            mod.ratio = ratio
            bpy.ops.object.modifier_apply(modifier=mod.name)
        if not o.data.polygons:
            raise ValueError("empty cleaned mesh")
        o.data.calc_loop_triangles()
    total = sum(len(o.data.loop_triangles) for o in meshes)
    if spec.get("triangle_limit") is not None and total>spec['triangle_limit']:
        raise ValueError(f"{total} triangles after cleanup exceed the rig budget")
    bpy.context.view_layer.update()


def skeleton(bones):
    data = bpy.data.armatures.new('Skeleton')
    rig = bpy.data.objects.new('Skeleton',data)
    bpy.context.collection.objects.link(rig)
    select([rig])
    bpy.ops.object.mode_set(mode='EDIT')
    for joint in bones:
        name = joint['id']
        b = data.edit_bones.new(name)
        b.head,b.tail = joint['head'],joint['tail']
        if b.length<1e-6 or b.name!=name:
            raise ValueError('invalid or duplicate joint '+name)
        if joint.get('parent'):
            b.parent = data.edit_bones[joint['parent']]
            b.use_connect = (b.parent.tail-b.head).length<1e-6
        b.roll = math.radians(joint.get('roll',0))
    bpy.ops.object.mode_set(mode='OBJECT')
    if not data.bones:
        raise ValueError("empty rig")
    return rig


def distance(p,a,b):
    d = b-a
    return (p-(a+d*min(1,max(0,(p-a).dot(d)/d.length_squared)))).length


def skin(meshes,rig,spec):
    limit = spec.get('influences',4)
    groups = spec.get('weights',{})
    if set(groups)-{o.name for o in meshes} or not 1<=limit<=4:
        raise ValueError("unmatched mesh rule or invalid influence cap")
    counts = {}
    for o in meshes:
        rule = groups.get(o.name,{})
        names = [rule['rigid']] if 'rigid' in rule else rule.get('allow',list(rig.data.bones.keys()))
        if not names or len(names)!=len(set(names)):
            raise ValueError('bad weight list')
        bones = [rig.data.bones[n] for n in names]
        for b in bones:
            o.vertex_groups.new(name=b.name)
        for v in o.data.vertices:
            distances = sorted((distance(v.co,b.head_local,b.tail_local),b.name) for b in bones)[:limit]
            raw = [(1/max(d,1e-5)**4,name) for d,name in distances]
            total = sum(w for w,_ in raw)
            for w,name in raw:
                o.vertex_groups[name].add([v.index],w/total,'REPLACE')
            if len(v.groups)>limit or abs(sum(g.weight for g in v.groups)-1)>1e-5:
                raise ValueError("incorrect normalized skin")
        o.parent = rig
        o.modifiers.new('Deform','ARMATURE').object = rig
        counts[o.name] = dict(vertices=len(o.data.vertices),max_weights=max(len(v.groups) for v in o.data.vertices))
    return counts


def animate(rig,clip):
    scene = bpy.context.scene
    scene.render.fps = clip['fps']
    scene.frame_start = 1
    scene.frame_end = clip['last']
    if clip['last']<3:
        raise ValueError('clip too short')
    for key in clip['keys']:
        frame = key['frame']
        if not 1<=frame<=clip['last']:
            raise ValueError("key outside clip")
        for name,angles in key['rotations'].items():
            bone = rig.pose.bones[name]
            q = Euler(tuple(map(math.radians,angles)),'XYZ').to_quaternion()
            if bone.rotation_quaternion.dot(q)<0:
                q.negate()
            bone.rotation_mode='QUATERNION'
            bone.rotation_quaternion = q
            bone.keyframe_insert(data_path='rotation_quaternion',frame=frame)
        for name,p in key.get('locations',{}).items():
            bone = rig.pose.bones[name]
            bone.location = p
            bone.keyframe_insert(data_path='location',frame=frame)
    rig.animation_data.action.name = clip['name']


def sample(meshes,rig,clip):
    scene = bpy.context.scene
    last = clip['last']
    contacts = clip.get('contacts',[])
    histories = [[] for _ in contacts]
    samples = {}
    for f in range(1,last+1):
        scene.frame_set(f)
        for rule,h in zip(contacts,histories):
            if rule['from']<=f<=rule['to']:
                bone = rig.pose.bones[rule['bone']]
                h.append(rig.matrix_world @ (bone.head if rule.get('at')=='head' else bone.tail))
        if f in {1,2,last,last-1} or f in {k['frame'] for k in clip['keys']}:
            graph = bpy.context.evaluated_depsgraph_get()
            samples[f] = [obj.matrix_world @ v.co for o in meshes
                          for obj in [o.evaluated_get(graph)] for v in obj.data.vertices]
    drift = []
    for rule,h in zip(contacts,histories):
        if len(h)<2:
            raise ValueError("contact needs two or more frames")
        drift.append(max((v-h[0]).length for v in h))
    seam = max((a-b).length for a,b in zip(samples[1],samples[last]))
    velocity = max(((b-a)-(d-c)).length*clip['fps'] for a,b,c,d in
                   zip(samples[1],samples[2],samples[last-1],samples[last]))
    motion = max((a-b).length for s in samples.values() for a,b in zip(s,samples[1]))
    issues = []
    if clip.get('loop') and seam>clip['tolerance_m']:
        issues.append('loop pose')
    if clip.get('loop') and velocity>clip.get('max_velocity_error_mps',math.inf):
        issues.append('loop velocity')
    if any(d>rule['max_m'] for d,rule in zip(drift,contacts)):
        issues.append('contact drift')
    if motion<=clip.get('min_motion_m',0) and not clip.get('static',False):
        issues.append('no deformation')
    scene.frame_set(1)
    return dict(loop_error_m=seam,velocity_error_mps=velocity,contact_drift_m=drift,
                sampled_peak_motion_m=motion,failures=issues)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('source','spec','out'):
        p.add_argument(name,type=Path)
    p.add_argument('--fbx',action='store_true')
    args = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    spec = json.loads(args.spec.read_text())
    if spec['space']!='blender-world-metres':
        raise ValueError('expected Blender world joint coordinates')
    out,meshes = begin(args.source,args.out)
    prepare(meshes,spec)
    rig = skeleton(spec['bones'])
    weights = skin(meshes,rig,spec)
    animate(rig,spec['clip'])
    report = sample(meshes,rig,spec['clip'])
    report['weights'] = weights
    for mesh in meshes:
        mesh.data.calc_loop_triangles()
    report['triangles'] = sum(len(mesh.data.loop_triangles) for mesh in meshes)
    if report['failures']:
        (out/'report.json').write_text(json.dumps(report,indent=2))
        raise ValueError(report['failures'])
    select([rig]+meshes)
    write(out,report,args.fbx)
