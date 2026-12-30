"""Local, opt-in asset stages. No server startup, downloads, paid calls or project writes."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from assembly import compile_asset
from unreal import emit

ROOT = Path(__file__).resolve().parent.parent


def program(key,*names):
    custom = os.environ.get(key)
    return shutil.which(custom) if custom else next((shutil.which(n) for n in names if shutil.which(n)),None)


def tools():
    return dict(blender=program('BLENDER_BIN','blender'),godot=program('GODOT_BIN','godot4','godot'),
                unreal=program('UNREAL_BIN','UnrealEditor','UnrealEditor-Cmd'),
                unity=program('UNITY_BIN','Unity','unity'),node=shutil.which('node'),
                uvx=shutil.which('uvx'),python=sys.executable,
                visual=all(importlib.util.find_spec(n) is not None for n in ('numpy','PIL')))


def run(args):
    out = args.out.resolve()
    source = args.source.resolve(strict=True)
    out.mkdir(parents=True,exist_ok=False)
    env = tools()
    summary = dict(source=source.name,sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                   stages=[],completed=False)
    def record(stage,**fields):
        summary['stages'].append(dict(stage=stage,**fields))
        (out/'run.json').write_text(json.dumps(summary,indent=2))
    def invoke(stage,argv,expected):
        if not argv[0]:
            raise RuntimeError(stage+' missing executable')
        log = out/(stage+'.log')
        with log.open('w') as f:
            result = subprocess.run(list(map(str,argv)),cwd=out,stdout=f,stderr=subprocess.STDOUT,
                                    timeout=args.timeout,check=False)
        if result.returncode or not all(p.is_file() and p.stat().st_size for p in expected):
            raise RuntimeError('inspect '+str(log)+' before retrying')
        record(stage,outputs=[str(p.relative_to(out)) for p in expected])
    def blender(name,*params):
        dest = out/name
        expected = [dest/f for f in (['front.png','side.png','hero.png'] if name=='preview'
                                    else ['asset.glb','master.blend','report.json'])]
        argv = [env['blender'],'-b','--factory-startup','--disable-autoexec','--python-exit-code','1',
                '-P',ROOT/'scripts'/(name+'.py'),'--',*params]
        invoke(name,argv,expected)
        return dest/'asset.glb'
    current = source
    try:
        record('input')
        rigid = source.suffix.lower()=='.json'
        if rigid:
            compile_asset(source,out/'assembly')
            current = out/'assembly/model.glb'
            record('assembly',measurements='assembly/measurements.json')
        if args.unreal:
            if not rigid or args.rig or args.bake:
                raise ValueError('header output is for an unmodified rigid assembly only')
            data = json.loads(current.with_suffix('.json').read_text())
            (out/'Recipe.h').write_text('\n'.join(emit(data))+'\n')
            record('unreal_source',compiled=False)
        if args.rig:
            current = blender('rig',current,args.rig.resolve(strict=True),out/'rig',*(['--fbx'] if args.fbx else []))
            rigid = False
        if args.bake:
            current = blender('surface',current,out/'surface','--size',args.bake)
            rigid = False
        if current.suffix.lower()!='.glb':
            raise ValueError('OBJ, BLEND or FBX requires a rig or surface stage')
        if args.preview:
            blender('preview',current,out/'preview')
        if args.godot:
            project = out/'godot'
            project.mkdir()
            (project/'project.godot').write_text('config_version=5\n')
            for script in ('rigid.gd','verify.gd'):
                shutil.copyfile(ROOT/'assets'/script,project/script)
            shutil.copyfile(current,project/'model.glb')
            if rigid:
                shutil.copyfile(current.with_suffix('.json'),project/'source.json')
            invoke('godot',[env['godot'],'--headless','--path',project,'--script','res://verify.gd'],
                   [project/'results.json',project/'imported.scn']+([project/'native.scn'] if rigid else []))
            result = json.loads((project/'results.json').read_text())['glb']
            if not result['ok'] or (args.rig and not all(result[k] for k in ('tracks','skinned','bones'))):
                raise ValueError('Godot import lost geometry or rig')
            if args.bake and not result['textured']:
                raise ValueError('Godot import lost base map')
        summary['completed'] = True
        record('finish',asset=str(current.relative_to(out)) if current!=source else 'original input')
    except Exception as exc:
        record('failure',error=str(exc))
        raise


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='mode',required=True)
    sub.add_parser('probe')
    p = sub.add_parser('build')
    p.add_argument('source',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--rig',type=Path)
    p.add_argument('--fbx',action='store_true')
    p.add_argument('--bake',type=int,metavar='PIXELS')
    p.add_argument('--godot',action='store_true')
    p.add_argument('--unreal',action='store_true')
    p.add_argument('--preview',action='store_true')
    p.add_argument('--timeout',type=int,default=240)
    args = parser.parse_args()
    if args.mode=='probe':
        print(json.dumps(tools(),indent=2))
    else:
        if args.fbx and not args.rig:
            parser.error('--fbx requires --rig')
        if args.bake is not None and not 64<=args.bake<=4096:
            parser.error('--bake range 64..4096')
        run(args)
