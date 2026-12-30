"""Offline, opt-in adapters. Run from Asset Studio. No activation or project overwrite."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime
import tempfile

HERE = Path(__file__).resolve().parent
ENV = dict(os.environ, HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', WANDB_MODE='disabled',
           PIP_NO_INDEX='1', PYTHONDONTWRITEBYTECODE='1')
BLENDER = shutil.which(os.getenv('BLENDER_BIN','blender'))
WEIGHTS = os.getenv('TRELLIS2_WEIGHTS')
TASKS = dict(skeleton='quick_inference_skeleton_articulationxl_ar_256',
             skin='quick_inference_unirig_skin')
UNIRIG_WEIGHTS = dict(skeleton='skeleton/articulation-xl_quantization_256/model.ckpt',
                       skin='skin/articulation-xl/model.ckpt')


def digest(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest() if hasattr(hashlib,'file_digest') else hashlib.sha256(f.read()).hexdigest()


def probe(engine):
    repo = os.getenv(engine+'_ROOT')
    python = shutil.which(os.getenv(engine+'_PYTHON',sys.executable))
    problems = []
    result = dict(repository=str(Path(repo).resolve()) if repo else None,
                  interpreter=python,problems=problems)
    required = ['run.py','src/data/extract.py','src/inference/merge.py','configs'] if engine=='UNIRIG' else ['trellis2/pipelines']
    if not repo or not all((Path(repo)/name).exists() for name in required):
        problems.append('configure '+engine+'_ROOT with local checkout')
    if not python:
        problems.append('configure '+engine+'_PYTHON')
    if engine=='TRELLIS2':
        result['local_configs'] = {mode:bool(WEIGHTS and (Path(WEIGHTS)/f).is_file())
                                  for mode,f in [('shape','pipeline.json'),('texture','texturing_pipeline.json')]}
        if not any(result['local_configs'].values()):
            problems.append('set TRELLIS2_WEIGHTS to the provisioned model directory')
    if python:
        code = """import importlib.util as u,json,sys
mods=sys.argv[1].split()
missing=[n for n in mods if not u.find_spec(n)]
mem=0
if 'torch' not in missing:
    import torch
    if torch.cuda.is_available(): mem=torch.cuda.get_device_properties(0).total_memory
print(json.dumps(dict(missing_modules=missing,cuda_GiB=round(mem/(1<<30),2))))"""
        mods = ('torch PIL trimesh o_voxel cumesh transformers nvdiffrast' if engine=='TRELLIS2'
                else 'torch bpy psutil trimesh huggingface_hub lightning spconv flash_attn')
        try:
            info = subprocess.check_output([python,'-c',code,mods],env=ENV,timeout=45,
                                           stderr=subprocess.STDOUT,text=True)
            result.update(json.loads(info.splitlines()[-1]))
            if result['missing_modules']:
                problems.append('incomplete Python dependencies')
            if not result['cuda_GiB']:
                problems.append('no CUDA device')
            elif engine=='TRELLIS2' and result['cuda_GiB']<23:
                problems.append('below documented 24 GB GPU class')
        except (ValueError,IndexError,subprocess.SubprocessError) as exc:
            problems.append('environment probe failed: '+str(exc))
    if not BLENDER:
        problems.append('configure BLENDER_BIN to inspect generated candidates')
    if repo and Path(repo).is_dir() and shutil.which('git'):
        rev = subprocess.run(['git','-C',repo,'rev-parse','HEAD'],text=True,capture_output=True)
        if not rev.returncode:
            result['checkout_revision'] = rev.stdout.strip()
    result['status'] = 'missing prerequisites' if problems else 'preflight only, weights and inference unverified'
    return result


def infer_rig(a,dest,engine,run,stage):
    # Invoke the Python entry points directly, avoiding the shell wrappers' pip install
    # and their shared tmp directory. Paths passed to inference are local staged copies.
    repo = Path(engine['repository'])
    py = engine['interpreter']
    for name in ('src','configs'):
        shutil.copytree(repo/name,stage/name,ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copyfile(repo/'run.py',stage/'run.py')
    model = UNIRIG_WEIGHTS[a.mode]
    local = repo/'experiments'/model
    if not local.exists():
        lookup = ("from huggingface_hub import hf_hub_download as get;"
                  "print(get('VAST-AI/UniRig',"+repr(model)+",local_files_only=True))")
        local = Path(subprocess.check_output([py,'-c',lookup],text=True,env=ENV).strip().splitlines()[-1])
    local = local.resolve(strict=True)
    # A private config points at this exact checkpoint, avoiding lookup of a different cached revision.
    cfg = stage/'configs/task'/(TASKS[a.mode]+'.yaml')
    old = 'resume_from_checkpoint: experiments/'+model
    data = cfg.read_text()
    if old not in data:
        raise ValueError('unexpected UniRig model config')
    cfg.write_text(data.replace(old,'resume_from_checkpoint: '+json.dumps(str(local))))
    (dest/'checkpoint.sha256').write_text(digest(local)+'\n')
    target = stage/'target.glb'
    shutil.copyfile(a.source,target)
    entry = target.name
    if a.mode=='skin':
        shutil.copyfile(a.skeleton,stage/'approved.fbx')
        if digest(stage/'approved.fbx')!=a.approved_sha256:
            raise ValueError('skeleton changed since review')
        entry = 'approved.fbx'
    run('extract',[py,'-m','src.data.extract','--config=configs/data/quick_inference.yaml',
         '--require_suffix=glb,fbx','--force_override=true','--num_runs=1','--id=0',
         datetime.now().strftime('--time=%Y_%m_%d_%H_%M_%S'),'--faces_target_count=50000','--input='+entry,'--output_dir=tmp'],stage)
    if not list((stage/'tmp').rglob('raw_data.npz')):
        raise ValueError('no extracted mesh')
    name = a.mode+'.fbx'
    run(a.mode,[py,'run.py','--task='+str(cfg.relative_to(stage)),'--seed='+str(a.seed),
         '--input='+entry,'--output='+name,'--npz_dir=tmp','--data_name=raw_data.npz'],stage)
    shutil.copyfile(stage/name,dest/name)
    if a.mode=='skin':
        run('merge',[py,'-m','src.inference.merge','--require_suffix=glb,fbx','--num_runs=1','--id=0',
                     '--source=skin.fbx','--target=target.glb','--output=candidate.glb'],stage)
        shutil.copyfile(stage/'candidate.glb',dest/'candidate.glb')


def execute(a):
    dest = a.out.resolve()
    inputs = {k:Path(v).resolve(strict=True) for k,v in vars(a).items()
              if k in ('source','reference','skeleton') and v}
    hashes = {k:digest(p) for k,p in inputs.items()}
    dest.mkdir(parents=True)
    report = dict(mode=a.mode,input_sha256=hashes,arguments=vars(a),script_sha256=digest(__file__),
                  workers={name:digest(HERE/name) for name in ('trellis_worker.py','candidate_inspect.py')},
                  stages=[],status='failed',production_approved=False)
    def run(name,cmd,cwd=dest):
        with (dest/(name+'.log')).open('wb') as log:
            cp = subprocess.run(cmd,cwd=cwd,env=ENV,timeout=a.timeout,stdout=log,stderr=subprocess.STDOUT)
        if cp.returncode:
            raise RuntimeError('see '+name+'.log')
        report['stages'].append(name)
    def inspect(label,candidate,ref=None,rig=False):
        folder = dest/label if label else dest
        folder.mkdir(exist_ok=True)
        spec = dict(candidate=str(candidate),reference=str(ref) if ref else None,
                    tolerance=a.tolerance,limit=None if label else a.limit,
                    chain=a.chain,pose=a.pose if rig else None,fixed=a.fixed,rig=rig)
        path = folder/'request.json'
        path.write_text(json.dumps(spec,indent=2))
        run(label or 'inspect',[BLENDER,'-b','--factory-startup','--disable-autoexec','--python-exit-code','1',
             '-P',HERE/'candidate_inspect.py','--',path])
        result = json.loads((folder/'inspection.json').read_text())
        if result['failures']:
            raise ValueError(', '.join(result['failures']))
    try:
        candidate = dest/'candidate.glb'
        if a.mode=='inspect':
            candidate = inputs['source']
        else:
            key = 'UNIRIG' if a.mode in TASKS else 'TRELLIS2'
            engine = report['preflight'] = probe(key)
            if engine['problems']:
                raise RuntimeError(', '.join(engine['problems']))
            if key=='TRELLIS2':
                if not engine['local_configs'][a.mode]:
                    raise ValueError('missing configuration for '+a.mode)
                config = dict(mode=a.mode,repo=engine['repository'],weights=str(Path(WEIGHTS).resolve()),
                              image=str(inputs['source']),reference=str(inputs.get('reference','')),
                              candidate=str(candidate),limit=a.limit,size=a.size,seed=a.seed)
                path = dest/'worker.json'
                path.write_text(json.dumps(config,indent=2))
                run('trellis',[engine['interpreter'],HERE/'trellis_worker.py',path])
            else:
                if a.mode=='skin':
                    if hashes['skeleton']!=a.approved_sha256:
                        raise ValueError('skeleton changed since review')
                    inspect('reviewed',inputs['skeleton'])
                with tempfile.TemporaryDirectory(prefix="daeon-unirig-") as workdir:
                    infer_rig(a,dest,engine,run,Path(workdir))
                if a.mode=='skeleton':
                    candidate = dest/'skeleton.fbx'
        if not BLENDER:
            raise RuntimeError('Blender required for reimport')
        report['candidate_sha256'] = digest(candidate)
        ref = inputs['source'] if a.mode=='skin' else inputs.get('reference')
        inspect('',candidate,ref,a.rig or a.mode=='skin')
        if any(digest(p)!=hashes[k] for k,p in inputs.items()):
            raise ValueError('source revision changed during job')
        report.update(status='candidate pending review',candidate=str(candidate))
    except Exception as exc:
        report['error'] = str(exc)
        raise
    finally:
        (dest/'run.json').write_text(json.dumps(report,default=str,indent=2)+'\n')
    print(dest/'run.json')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest='mode',required=True)
    s.add_parser('probe')
    for name in ('inspect','shape','texture','skeleton','skin'):
        d = s.add_parser(name)
        d.set_defaults(reference=None,rig=False,chain=[],pose=None,fixed=[],seed=42)
        d.add_argument('source',type=Path)
        d.add_argument('out',type=Path)
        d.add_argument('--timeout',type=int,default=1800)
        d.add_argument('--limit',type=int,required=name=='shape')
        d.add_argument('--tolerance',type=float,default=.0001)
        if name!='inspect':
            d.add_argument('--seed',type=int,default=42)
        if name in ('texture','shape'):
            d.add_argument('--size',type=int,default=512,choices=(256,512,1024,2048))
        if name in ('texture','inspect'):
            d.add_argument('--reference',type=Path,required=name=='texture')
        if name=='inspect':
            d.add_argument('--rig',action='store_true')
        if name=='skin':
            d.add_argument('--skeleton',type=Path,required=True)
            d.add_argument('--approved-sha256',required=True)
        if name in ('inspect','skin','skeleton'):
            d.add_argument('--chain',action='append',default=[],required=name=='skin')
        if name in ('inspect','skin'):
            d.add_argument('--pose',nargs=3,metavar=('BONE','AXIS','DEGREES'),required=name=='skin')
            d.add_argument('--fixed',action='append',default=[])
    a = p.parse_args()
    if a.mode=='probe':
        print(json.dumps(dict(blender=BLENDER,trellis2=probe('TRELLIS2'),unirig=probe('UNIRIG')),indent=2))
        return
    if a.mode in TASKS and a.source.suffix.lower()!='.glb':
        p.error('supply the original unrigged GLB')
    if a.mode=='skin' and any(len(c.split('/'))<2 or not all(c.split('/')) for c in a.chain):
        p.error('give a direct parent/child chain')
    if a.mode=='skin' and a.skeleton.suffix.lower()!='.fbx':
        p.error('supply the reviewed FBX')
    if a.mode=='texture' and a.reference.suffix.lower()!='.glb':
        p.error('supply a self-contained GLB reference')
    if a.pose and (a.pose[1] not in ('X','Y','Z') or not math.isfinite(float(a.pose[2]))):
        p.error('use a local X, Y or Z rotation in degrees')
    if a.fixed and not a.pose:
        p.error('--fixed needs --pose')
    if a.mode=='inspect' and a.pose:
        a.rig = True
    if (a.limit is not None and a.limit<=0) or a.timeout<=0 or not 0<a.tolerance<math.inf:
        p.error('positive budget, timeout and finite tolerance required')
    execute(a)


if __name__=='__main__':
    main()
