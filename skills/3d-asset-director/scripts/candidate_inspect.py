"""Blender worker. Audit world-space mesh, rig coverage and one asymmetric pose."""
import bpy
import numpy as np
import sys
import json
import math
from pathlib import Path
from mathutils.kdtree import KDTree
from mathutils import Quaternion


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if path.suffix.lower()=='.glb':
        bpy.ops.import_scene.gltf(filepath=str(path),disable_bone_shape=True)
    elif path.suffix.lower()=='.fbx':
        bpy.ops.import_scene.fbx(filepath=str(path),use_anim=False)
    else:
        raise ValueError('expected GLB or FBX')
    bpy.context.view_layer.update()
    objects = list(bpy.context.scene.objects)
    meshes = [o for o in objects if o.type=='MESH']
    rigs = [o for o in objects if o.type=='ARMATURE']
    if not meshes:
        raise ValueError('empty geometry')
    for rig in rigs:
        rig.animation_data_clear()
        for b in rig.pose.bones:
            b.matrix_basis.identity()
    bpy.context.view_layer.update()
    return meshes,rigs


def positions(meshes,deform=False):
    graph = bpy.context.evaluated_depsgraph_get()
    result = {}
    for obj in meshes:
        ob = obj.evaluated_get(graph) if deform else obj
        p = np.empty(3*len(ob.data.vertices),dtype=np.float32)
        ob.data.vertices.foreach_get('co',p)
        m = np.array(ob.matrix_world)
        result[ob.name] = p.reshape(-1,3) @ m[:3,:3].T + m[:3,3]
        if not p.size or not np.isfinite(result[ob.name]).all():
            raise ValueError('empty or nonfinite positions')
    return result


def nearest(a,b):
    tree = KDTree(len(a))
    for i,v in enumerate(a):
        tree.insert(v,i)
    tree.balance()
    return max(tree.find(v)[2] for v in b)


def describe(meshes):
    v = np.concatenate(list(positions(meshes).values()))
    count = 0
    for ob in meshes:
        ob.data.calc_loop_triangles()
        count += len(ob.data.loop_triangles)
    if not count or not np.ptp(v,axis=0).max():
        raise ValueError('empty mesh or collapsed scale')
    return v,dict(bounds_m=[v.min(axis=0).tolist(),v.max(axis=0).tolist()],
                  triangles=count,uv_sets={o.name:len(o.data.uv_layers) for o in meshes})


def audit(spec):
    fails = []
    ref = None
    if spec.get('reference'):
        ref,base = describe(load(Path(spec['reference']))[0])
    meshes,rigs = load(Path(spec['candidate']))
    points,r = describe(meshes)
    r['failures'] = fails
    if spec.get('limit') and r['triangles']>spec['limit']:
        fails.append('triangle budget')
    if ref is not None:
        r['reference'] = base
        r['max_vertex_distance_m'] = max(nearest(ref,points),nearest(points,ref))
        if r['max_vertex_distance_m']>spec['tolerance']:
            fails.append('position or scale changed')
        if r['triangles']!=base['triangles']:
            fails.append('triangle count changed')
        if sum(r['uv_sets'].values())<sum(base['uv_sets'].values()):
            fails.append('UV layer count fell')
    if spec.get('rig') or spec.get('chain') or spec.get('pose'):
        if len(rigs)!=1:
            raise ValueError('expected one armature')
        rig = rigs[0]
        r['parents'] = {b.name:b.parent.name if b.parent else None for b in rig.data.bones}
        for chain in spec.get('chain',[]):
            names = chain.split('/')
            if any(n not in r['parents'] for n in names) or any(
                    r['parents'][b]!=a for a,b in zip(names,names[1:])):
                fails.append('missing or broken chain '+chain)
        if spec.get('rig'):
            invalid = influence = 0
            for o in meshes:
                if o.find_armature()!=rig:
                    fails.append('unbound mesh '+o.name)
                names = {g.index:g.name for g in o.vertex_groups}
                for v in o.data.vertices:
                    groups = [g for g in v.groups if g.weight>0]
                    influence = max(influence,len(groups))
                    if (not 1<=len(groups)<=4 or abs(sum(g.weight for g in groups)-1)>.002
                            or any(names[g.group] not in r['parents'] for g in groups)):
                        invalid += 1
            r.update(invalid_weights=invalid,max_influences=influence)
            if invalid:
                fails.append('bad skin')
            before = positions(meshes,True)
            r['rest_drift_m'] = float(np.max(np.linalg.norm(
                np.concatenate(list(before.values()))-points,axis=1)))
            if r['rest_drift_m']>spec['tolerance']:
                fails.append('bind pose moved')
            if spec.get('pose'):
                name,axis,angle = spec['pose']
                bone = rig.pose.bones[name]
                bone.rotation_mode='QUATERNION'
                bone.rotation_quaternion = Quaternion(tuple(int(a==axis) for a in 'XYZ'),
                                                       math.radians(float(angle)))
                bpy.context.view_layer.update()
                after = positions(meshes,True)
                r['pose_motion_m'] = {n:float(np.max(np.linalg.norm(after[n]-v,axis=1)))
                                      for n,v in before.items()}
                if max(r['pose_motion_m'].values())<=spec['tolerance']:
                    fails.append('pose did not deform mesh')
                for n in spec.get('fixed',[]):
                    if n not in before or r['pose_motion_m'][n]>spec['tolerance']:
                        fails.append('missing or moving protected mesh '+n)
    return r


if __name__=='__main__':
    specfile = Path(sys.argv[sys.argv.index('--')+1])
    result = audit(json.loads(specfile.read_text()))
    specfile.with_name('inspection.json').write_text(json.dumps(result,indent=2,allow_nan=False))
