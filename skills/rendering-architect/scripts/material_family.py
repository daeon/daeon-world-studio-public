"""Rebuild a tileable repair patch family or run one trusted Material Maker graph."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def maker():
    return shutil.which(os.getenv('MATERIAL_MAKER_BIN','material_maker'))


def external(graph, out, profile, size, expected):
    """Reject fuzzy export substitutions, zero-file successes and wrong-size maps."""
    from PIL import Image
    tool = maker()
    if not tool:
        raise RuntimeError('Set MATERIAL_MAKER_BIN or use the built-in patch generator')
    graph = graph.resolve(strict=True)
    if graph.suffix.lower() != '.ptex' or '*' in str(graph) or not profile.strip():
        raise ValueError('specify one local .ptex and exact profile name')
    if not expected or any(Path(n).name != n or not n.lower().endswith('.png') for n in expected):
        raise ValueError('supply expected PNG basenames')
    before = digest(graph)
    out = out.resolve()
    out.mkdir(parents=True)
    command = [tool,'--export-material','--target',profile,'--size',str(size),
               '--output-dir',str(out),str(graph)]
    proc = subprocess.run(command, capture_output=True, timeout=300)
    log = (proc.stdout+b'\n'+proc.stderr).decode('utf-8','replace')
    (out/'export.log').write_text(log)
    if before != digest(graph):
        raise ValueError('graph changed during export')
    if proc.returncode or re.search(r'Using target |(?:^|\s)ERROR:',log,re.I):
        raise ValueError('export failed or substituted the requested profile, inspect export.log')
    if 'Exporting Material ' not in log:
        raise ValueError('unverified exporter, expected Material Maker CLI export diagnostic')
    hashes = {}
    for name in expected:
        path = out/name
        if path.is_symlink() or not path.is_file():
            raise ValueError('missing regular texture: '+name)
        with Image.open(path) as im:
            if im.format != 'PNG' or im.size != (size,size):
                raise ValueError('wrong format or resolution: '+name)
            im.verify()
        hashes[name] = digest(path)
    return dict(tool_sha256=digest(Path(tool)),graph_sha256=before,profile=profile,size=size,
                maps=hashes,status='candidate',review='Check channel packing and normal direction in target')


def bake(out, seed, weather, sizes):
    import numpy as np
    from PIL import Image
    from scipy.ndimage import gaussian_filter

    n = max(sizes)
    def field(rng,radius):
        noise = rng.standard_normal((n,n),dtype=np.float32)
        v = gaussian_filter(noise, radius*n, mode='wrap')
        return (v-v.mean()) / max(v.std(),1e-8)

    def encode(a):
        return np.rint(np.clip(a,0,1)*255).astype(np.uint8)

    def image(name,a):
        path = out/name
        Image.fromarray(encode(a)).save(path)
        return digest(path)

    def reduce(a,size):
        k = n//size
        return a.reshape(size,k,size,k,*a.shape[2:]).mean(axis=(1,3))

    def srgb(a):
        return np.where(a<=.0031308,a*12.92,1.055*np.maximum(0,a)**(1/2.4)-.055)

    out.mkdir(parents=True)
    structural = np.random.default_rng(seed)
    water,dust = [np.random.default_rng(s) for s in np.random.SeedSequence(weather).spawn(2)]
    # One periodic rounded repair boundary in world metres, sampled at texel centres.
    x = (np.arange(n,dtype=np.float32)+.5)/n-.5
    dx,dy = np.meshgrid(x,x)
    q = ((abs(dx)/.32)**6+(abs(dy)/.22)**6)**(1/6)
    q += .025*field(structural,.020)+.014*field(structural,.003)
    patch = np.clip((1-q)*45+.5,0,1)
    seam = np.exp(-((q-1)/.028)**2)
    grain = field(structural,.0016)
    cloud = field(structural,.035)
    height = .003*patch-.004*seam+.00055*grain+.0003*cloud
    # Positive Y tangent points up the image. Pixel rows grow downwards.
    slope_u = (np.roll(height,-1,1)-np.roll(height,1,1))*n/8
    slope_v = (np.roll(height,-1,0)-np.roll(height,1,0))*n/8
    normal = np.stack((-slope_u,slope_v,np.ones_like(height)),axis=-1)
    normal /= np.linalg.norm(normal,axis=-1,keepdims=True)
    film = np.clip(.54+.14*field(water,.055)-.09*patch+.20*seam,.08,1)
    powder = np.clip(.5+.23*field(dust,.053),0,1)
    luminance = np.clip(.066-.023*patch+.012*grain+.007*cloud-.022*seam,.011,.15)
    pigment = luminance[...,None]*[1.02,1,.96]+powder[...,None]*[.019,.015,.011]
    rough = np.clip(.85-.095*patch+.028*grain+.025*powder,.60,.99)
    result = dict(version=1,recipe='repair',tile_metres=4,structural_seed=seed,
                  weather_seed=weather,master_px=n,levels={},status='candidate',
                  channels=dict(base='sRGB',normal='linear tangent +Y',orm='linear R=1 G=roughness B=0',
                                repair='linear coverage, shared by wet and dry'))
    for size in sorted(set(sizes),reverse=True):
        root = Path(str(size))
        (out/root).mkdir()
        filtered = reduce(normal,size)
        filtered /= np.linalg.norm(filtered,axis=-1,keepdims=True)
        hashes = {}
        def save(name,values):
            hashes[name] = image(root/name,values)
        save('repair.png',reduce(patch,size))
        save('normal.png',filtered*.5+.5)
        for state,wetness in [('dry',0),('wet',film)]:
            a = pigment*(1-.46*np.asarray(wetness)[...,None])
            r = np.maximum(.08,rough-.51*wetness)
            g = np.sqrt(reduce(r*r,size))
            save(state+'-base.png',srgb(reduce(a,size)))
            save(state+'-orm.png',np.stack((np.ones_like(g),g,np.zeros_like(g)),axis=-1))
        result['levels'][str(size)] = hashes
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='mode',required=True)
    sub.add_parser('probe')
    b = sub.add_parser('bake')
    b.add_argument('out',type=Path)
    b.add_argument('--seed',type=int,default=91)
    b.add_argument('--weather',type=int,default=35)
    b.add_argument('--sizes',type=int,nargs='+',default=[512,256,128])
    m = sub.add_parser('maker')
    m.add_argument('graph',type=Path)
    m.add_argument('out',type=Path)
    m.add_argument('--profile',required=True)
    m.add_argument('--size',type=int,default=512)
    m.add_argument('--expect',nargs='+',required=True)
    a = p.parse_args()
    if a.mode=='probe':
        from importlib.util import find_spec
        print(json.dumps(dict(material_maker=maker(),missing_bake_packages=[
            k for k in ('numpy','PIL','scipy') if not find_spec(k)])))
        return
    sizes = a.sizes if a.mode=='bake' else [a.size]
    if any(size not in (64,128,256,512,1024,2048) for size in sizes):
        p.error('use powers of two from 64 to 2048')
    data = (bake(a.out,a.seed,a.weather,sizes) if a.mode=='bake'
            else external(a.graph,a.out,a.profile,a.size,a.expect))
    data['script_sha256'] = digest(Path(__file__))
    (a.out/'manifest.json').write_text(json.dumps(data,indent=2)+'\n')
    print(a.out/'manifest.json')


if __name__=='__main__':
    main()
