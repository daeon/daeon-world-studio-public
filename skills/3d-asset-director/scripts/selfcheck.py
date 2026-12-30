"""Exercise positive and negative examples in a disposable directory."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
from assembly import resolve,build,compile_asset
from forms import sweep,subdivide,sub,field,implicit,cross,dot
from meshkit import Asset
from inspect_rigid import check
from wing import make

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT/'assets'


def command(expected,*args):
    p = subprocess.run([sys.executable,'-B',*map(str,args)],cwd=ROOT/'scripts',
                       capture_output=True,text=True,timeout=420)
    if p.returncode!=expected:
        raise RuntimeError((args,p.stdout[-500:],p.stderr[-1000:]))
    return p


def reject(fn,why):
    try:
        fn()
    except ValueError as e:
        check(why in str(e),str(e))
        return
    raise RuntimeError('did not reject '+why)


def closed(mesh):
    pts,faces = mesh
    edges = Counter((i,j) for f in faces for i,j in zip(f,f[1:]+f[:1]))
    check(all(edges[j,i]==n==1 for (i,j),n in edges.items()),'edge pairing')
    check(sum(dot(pts[a],cross(pts[b],pts[c])) for a,b,c in faces)>0,'winding')
    Asset().add('mesh',mesh)


def core(t):
    source = ASSETS/'assembly.json'
    compile_asset(source,t/'ref')
    compile_asset(source,t/'repeat')
    ref = t/'ref/model.glb'
    check(ref.read_bytes()==(t/'repeat/model.glb').read_bytes(),'unstable build')
    spec = json.loads(source.read_text())
    spec['parameters']['sides']['value']=8
    build(resolve(spec))[0].write(t/'lod')
    command(0,'inspect_rigid.py',t/'lod.glb','--match',ref)
    check('over triangle budget' in command(1,'inspect_rigid.py',ref,'--limit',100).stderr,'budget')
    spec = json.loads(source.read_text())
    tower = spec['parts'][1]
    tower['shape']['profile'][2][1]=.075
    build(resolve(spec))[0].write(t/'waist')
    command(0,'inspect_rigid.py',t/'waist.glb','--match',ref)
    for pair in tower['shape']['profile']:
        pair[1]*=.5
    reject(lambda:build(resolve(spec)),'dimensions')
    del tower['dimensions']
    build(resolve(spec))[0].write(t/'half')
    result = command(1,'inspect_rigid.py',t/'half.glb','--match',ref)
    check('Tower local bounds' in result.stderr,'missed 50% width change')
    tower['at'][1]=.082
    reject(lambda:build(resolve(spec)),'gap')
    spec['parts'][0]['parent']='Tower'
    reject(lambda:resolve(spec),'cycle')
    closed(subdivide(sweep([[0,0,0,.05],[0,.4,0,.05],[.2,.6,0,.03]],8,4)))
    for op in ('subtract','intersection','blend','union'):
        fn = field(dict(op=op,a=dict(op='box',half=[.6,.51,.5]),
                        b=dict(op='sphere',radius=.54),radius=.09))
        closed(implicit(fn,[-1]*3,[1]*3,14))
    print('PASS assembly, repeatability, LOD, budget, bounds, gap, cycle, sweep and four solids')


def visual(t):
    from vision import calibrate,register,mask,compare,project
    import numpy as np
    import review
    v = json.loads((ASSETS/'views.json').read_text())
    calibrate(ASSETS/'views.json',t/'cal.json',.003)
    v['views']['side']['points_px']['Mount'][1]+=10
    (t/'wrong.json').write_text(json.dumps(v))
    reject(lambda:calibrate(t/'wrong.json',t/'conflict.json',.003),'conflict')
    ref = t/'ref/model.glb'
    project(ref,t/'base',384)
    frame = t/'base/frame.json'
    meta = json.loads(frame.read_text())
    mpp = meta['span_m']/384
    origin = [192-meta['center_m'][0]/mpp,192+meta['center_m'][1]/mpp]
    cfg = dict(origin_px=origin,baseline_px=[[0,0],[100,0]],length_m=100*mpp)
    (t/'reg.json').write_text(json.dumps(dict(views=dict(front=cfg))))
    front = t/'base/front.png'
    register(front,'front',t/'reg.json',frame,t/'reg.png','light')
    check(np.array_equal(mask(front,'light'),mask(t/'reg.png','light')),'registration')
    for name in ('half','waist'):
        project(t/(name+'.glb'),t/name,384,frame)
        r = compare(front,t/name/'front.png',t/(name+'-diff'),.98,3,mpp)
        check(not r['passed'] and r['max_row_edge_px']>3,'missed contour')
    from PIL import Image
    y,x = np.ogrid[:256,:256]
    for offset in (0,1,5):
        circle = (x-128)**2+(y-128-offset)**2<=90**2
        Image.fromarray(circle).save(t/f'ring{offset}.png')
    for offset in (1,5):
        r = compare(t/'ring0.png',t/f'ring{offset}.png',t/f'edge{offset}',.90,3,None,metric='contour')
        check(r['hausdorff_px']==offset and r['passed']==(offset==1),'curved contour error')
    compare(front,t/'reg.png',t/'clean',.98,3,mpp)
    for idx,(case,passed) in enumerate([('waist-diff',False),('clean',True)]):
        folder = t/('packet'+str(idx))
        review.packet(folder,t/'reg.json',[('front',t/case)])
        critique = dict(mode='self-review',decision='accept',inspected=['front'],findings=[],
                        packet=review.fingerprint(folder/'manifest.json'))
        path = t/'response.json'
        path.write_text(json.dumps(critique))
        check(review.verify(folder,path)['passed']==passed,'override by critic')
        (folder/'brief.txt').write_text('stale')
        reject(lambda:review.verify(folder,path),'changed evidence')
    print('PASS reference calibration, conflict, registration, hidden shape errors, critique and stale evidence')


def studio(t,godot):
    make().write(t/'wing')
    command(0,'pipeline.py','build',t/'wing.glb',t/'flight','--rig',ASSETS/'joints.json',
            '--fbx','--bake',256,*(['--godot'] if godot else []))
    results = json.loads((t/'flight/rig/report.json').read_text())
    check(results['sampled_peak_motion_m']>.05 and not results['failures'],'bad wing')
    check((t/'flight/rig/asset.fbx').stat().st_size>0,'FBX missing')
    bake = json.loads((t/'flight/surface/report.json').read_text())
    check(bake['meshes'][0]['uv_area']>.15,'inefficient fixture unwrap')
    spec = json.loads((ASSETS/'joints.json').read_text())
    spec['clip']['keys'][-1]['rotations']['Arm']=[35,0,0]
    spec['clip']['contacts'][0]['bone']='Tip'
    (t/'bad-clip.json').write_text(json.dumps(spec))
    command(1,'pipeline.py','build',t/'wing.glb',t/'bad','--rig',t/'bad-clip.json')
    failure = json.loads((t/'bad/rig/report.json').read_text())
    check({'loop pose','contact drift'}<=set(failure['failures']),'motion error missed')
    print('PASS wing skin, clip, seam, drift, export and texture bake')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ('visual','blender','godot'):
        parser.add_argument('--'+flag,action='store_true')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        core(t)
        if args.visual:
            visual(t)
        if args.godot:
            command(0,'pipeline.py','build',ASSETS/'assembly.json',t/'engine','--godot','--unreal')
            print('PASS Godot native scene and GLB import, Unreal header generation only')
        if args.blender:
            studio(t,args.godot)
