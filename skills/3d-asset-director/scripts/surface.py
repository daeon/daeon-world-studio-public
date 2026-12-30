"""Bake opaque Principled materials to one new UV set and one packed PBR set per mesh."""
import argparse,json,sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy,bmesh
import numpy as np
from studio import begin,select,write


def image(name,n,color=False):
    img = bpy.data.images.new(name,width=n,height=n,alpha=False,float_buffer=True)
    img.colorspace_settings.name = 'sRGB' if color else 'Non-Color'
    return img


def pixels(img):
    data = np.empty(len(img.pixels),dtype=np.float32)
    img.pixels.foreach_get(data)
    if not np.isfinite(data).all():
        raise ValueError('invalid pixels')
    return data.reshape(-1,4)


def export_map(img,path,color):
    # Use an 8-bit deliverable, keep linear scalar maps out of the color transform.
    n = img.size[0]
    final = bpy.data.images.new(path.stem+'-png',width=n,height=n,alpha=False)
    final.colorspace_settings.name = 'sRGB' if color else 'Non-Color'
    data = pixels(img)
    if color:
        rgb = np.clip(data[:,:3],0,1)
        data[:,:3] = np.where(rgb<=.0031308,12.92*rgb,1.055*rgb**(1/2.4)-.055)
    final.pixels.foreach_set(data.ravel())
    final.update()
    final.filepath_raw = str(path)
    final.file_format = 'PNG'
    final.save()
    final.pack()
    return final


def source_materials(o):
    if not o.data.materials:
        o.data.materials.append(bpy.data.materials.new('Fallback'))
    sources = []
    old = o.data.uv_layers.active
    for slot in o.material_slots:
        material = slot.material.copy() if slot.material else bpy.data.materials.new('Fallback')
        slot.material = material
        material.use_nodes=True
        nodes,links = material.node_tree.nodes, material.node_tree.links
        output = next(n for n in nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
        bsdf = output.inputs['Surface'].links[0].from_node
        if bsdf.type!='BSDF_PRINCIPLED' or bsdf.inputs['Alpha'].is_linked or bsdf.inputs['Alpha'].default_value<1:
            raise ValueError("expected a single opaque Principled surface")
        if old:
            uv = nodes.new('ShaderNodeUVMap')
            uv.uv_map = old.name
            for node in list(nodes):
                if node.type=='TEX_IMAGE' and not node.inputs['Vector'].is_linked:
                    links.new(uv.outputs[0],node.inputs['Vector'])
                if node.type=='NORMAL_MAP' and not node.uv_map:
                    node.uv_map = old.name
                if node.type=='TEX_COORD':
                    for link in list(node.outputs['UV'].links):
                        links.new(uv.outputs[0],link.to_socket)
        texture = nodes.new('ShaderNodeTexImage')
        emit = nodes.new('ShaderNodeEmission')
        sources.append((nodes,links,output,bsdf,texture,emit))
    return sources


def bake(o,folder,index,size,padding):
    select([o])
    o.data = o.data.copy()
    sources = source_materials(o)
    # Project on a welded proxy, keeping split normals, skin and UV seams on the export mesh.
    proxy = bpy.data.objects.new('UV proxy',o.data.copy())
    bpy.context.collection.objects.link(proxy)
    select([proxy])
    bm = bmesh.new()
    bm.from_mesh(proxy.data)
    ids = bm.loops.layers.int.new('corner_index')
    for f in bm.faces:
        for loop,i in zip(f.loops,o.data.polygons[f.index].loop_indices):
            loop[ids] = i
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7)
    bm.to_mesh(proxy.data)
    bm.free()
    proxy.data.uv_layers.new(name='Projection')
    proxy.data.uv_layers.active_index = len(proxy.data.uv_layers)-1
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.151917, island_margin=padding*2/size,
                             margin_method='FRACTION',scale_to_bounds=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    bm = bmesh.new()
    bm.from_mesh(proxy.data)
    ids = bm.loops.layers.int['corner_index']
    layer = bm.loops.layers.uv.active
    mapping = {loop[ids]:tuple(loop[layer].uv) for f in bm.faces for loop in f.loops}
    bm.free()
    tmp = proxy.data
    bpy.data.objects.remove(proxy,do_unlink=True)
    bpy.data.meshes.remove(tmp)
    select([o])
    if len(mapping)!=len(o.data.loops):
        raise ValueError('UV proxy lost corners, inspect duplicate faces and scale')
    uv = o.data.uv_layers.new(name='BakeUV',do_init=False)
    o.data.uv_layers.active = uv
    uv.active_render = True
    for i,coord in mapping.items():
        uv.data[i].uv = coord
    o.data.calc_loop_triangles()
    areas = []
    for tri in o.data.loop_triangles:
        a,b,c = [uv.data[i].uv for i in tri.loops]
        areas.append(abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))*.5)
    if not areas or min(areas)<1e-13 or not .01<=sum(areas)<=1.001:
        raise ValueError('UV area invalid for '+o.name)
    images = {}
    for channel in ('Base Color','Roughness','Metallic','Normal'):
        target = image(f'{index}-{channel}',size)
        images[channel] = target
        for nodes,links,output,bsdf,texture,emit in sources:
            texture.image = target
            nodes.active = texture
            texture.select = True
            if channel=='Normal':
                links.new(bsdf.outputs[0],output.inputs['Surface'])
                continue
            inp = bsdf.inputs[channel]
            color = emit.inputs['Color']
            for link in list(color.links):
                links.remove(link)
            if inp.is_linked:
                links.new(inp.links[0].from_socket,color)
            else:
                v = inp.default_value
                color.default_value = tuple(v) if channel=='Base Color' else (v,v,v,1)
            links.new(emit.outputs[0],output.inputs['Surface'])
        result = bpy.ops.object.bake(type='NORMAL' if channel=='Normal' else 'EMIT',
                    normal_space='TANGENT',margin=padding,uv_layer=uv.name,use_clear=True)
        if 'FINISHED' not in result:
            raise RuntimeError('bake failed '+channel)
    data = np.ones((size*size,4),np.float32)
    data[:,1] = pixels(images['Roughness'])[:,0]
    data[:,2] = pixels(images['Metallic'])[:,0]
    packed = image('Packed',size)
    packed.pixels.foreach_set(data.ravel())
    packed.update()
    o.data.materials.clear()
    mat = bpy.data.materials.new('Baked_'+str(index))
    mat.use_nodes=True
    o.data.materials.append(mat)
    for f in o.data.polygons:
        f.material_index = 0
    old_names = [layer.name for layer in o.data.uv_layers if layer.name!=uv.name]
    for key in old_names:
        o.data.uv_layers.remove(o.data.uv_layers[key])
    nodes,links = mat.node_tree.nodes,mat.node_tree.links
    pbr = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    for row,(role,src) in enumerate([('color',images['Base Color']),('orm',packed),('normal',images['Normal'])]):
        tex = nodes.new('ShaderNodeTexImage')
        tex.location=(-900,400-420*row)
        tex.image = export_map(src,folder/f'{index:03}_{role}.png',role=='color')
        if role=='color':
            links.new(tex.outputs['Color'],pbr.inputs['Base Color'])
        elif role=='orm':
            split = nodes.new('ShaderNodeSeparateColor')
            split.location=(-460,-40)
            links.new(tex.outputs[0],split.inputs[0])
            links.new(split.outputs[1],pbr.inputs['Roughness'])
            links.new(split.outputs[2],pbr.inputs['Metallic'])
        else:
            normal = nodes.new('ShaderNodeNormalMap')
            normal.location=(-460,-390)
            links.new(tex.outputs[0],normal.inputs['Color'])
            links.new(normal.outputs[0],pbr.inputs['Normal'])
    return dict(name=o.name,uv_area=sum(areas),min_triangle_uv_area=min(areas),triangles=len(areas),
                map_prefix=f'{index:03}',resolution=size,uncompressed_bytes_no_mips=size*size*12)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('out')
    parser.add_argument('--size',type=int,default=512)
    parser.add_argument('--padding',type=int,default=4)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not 64<=args.size<=4096 or not 1<=args.padding<=args.size//12:
        raise ValueError('size 64..4096 and reasonable padding required')
    folder,meshes = begin(args.source,args.out)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 1
    results = [bake(o,folder,i,args.size,args.padding) for i,o in enumerate(meshes)]
    write(folder,dict(meshes=results,orm='R=1, G=roughness, B=metallic',normal='tangent +Y'))
