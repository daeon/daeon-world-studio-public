"""Local GPU worker in a pre-provisioned TRELLIS.2 environment."""
from pathlib import Path
import sys
import json
import os
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
cfg = json.loads(Path(sys.argv[1]).read_text())
sys.path.insert(0,cfg['repo'])
from PIL import Image
from trellis2.pipelines import Trellis2ImageTo3DPipeline, Trellis2TexturingPipeline

image = Image.open(cfg['image'])
if cfg['mode']=='shape':
    import o_voxel
    pipeline = Trellis2ImageTo3DPipeline.from_pretrained(cfg['weights'])
    pipeline.cuda()
    mesh = pipeline.run(image,seed=cfg['seed'],pipeline_type='512')[0]
    mesh.simplify(16777216)
    result = o_voxel.postprocess.to_glb(
        vertices=mesh.vertices,faces=mesh.faces,attr_volume=mesh.attrs,
        coords=mesh.coords,attr_layout=mesh.layout,voxel_size=mesh.voxel_size,
        aabb=[[-.5,-.5,-.5],[.5,.5,.5]],decimation_target=cfg['limit'],
        texture_size=cfg['size'],remesh=True,remesh_band=1,remesh_project=0)
else:
    import trimesh
    mesh = trimesh.load(cfg['reference'],force='mesh',process=False)
    # Upstream fits the bounding box inside a unit cube. Undo this on the proposal.
    center = mesh.bounds.mean(axis=0)
    extent = mesh.extents.max()
    if extent<=0:
        raise ValueError('collapsed source')
    pipeline = Trellis2TexturingPipeline.from_pretrained(
        cfg['weights'],config_file='texturing_pipeline.json')
    pipeline.cuda()
    result = pipeline.run(mesh,image,seed=cfg['seed'],resolution=512,texture_size=cfg['size'])
    result.vertices = result.vertices*(extent/.99999)+center
result.export(cfg['candidate'])
