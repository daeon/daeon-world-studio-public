# Generated candidates and reimport tests

## What may change?

| Evidence | Action | Trap to test |
| --- | --- | --- |
| No approved mesh, speculative background prop | Try a coarse shape with an explicit face ceiling. Mark inferred features as speculative. | Compare scale to a known neighbour and inspect the unseen side. A new model in normalized units has no surveyed dimensions. |
| Approved dimensions, UVs, contact or historical geometry | Ask for surface detail on a copy. Align and project only supported regions onto the original UVs. | TRELLIS.2 rebuilds an intermediate mesh in normalized coordinates. A valid GLB can have plausible bounds and a different UV layout, origin or opacity. |
| Missing wrist, tail or shoulder | Repair the hierarchy and axes before predicting weights. Record a fresh hash after any edits. | A weight change cannot create an absent joint. A name alone says little about pivot or range. |
| Correct chain, local pull after merging | Rotate only the suspect side after import. Watch the nearest protected surface. | UniRig transfers up to four influences by proximity. A folded tip can pull a nearby flank even with normalized weights. Repair the binding, preserve flight controls. |

Keep the original, collision proxies and socket definitions separate. In a production job, use World Architect's asset job ledger to identify the source revision, arguments, checkout and model versions, input rights, fallback, job ID and acceptance check. Treat an interrupted submission as unresolved until reconciled. A candidate receipt alone grants no permission to replace an approved asset.

## Run only the required stage

Use Python 3.10+, Blender 4.x and a **new output directory** for each run. These examples use paths relative to Asset Studio. Use trusted local, self-contained assets. Set BLENDER_BIN if needed. The Blender inspection path runs without ML packages. Set the appropriate ROOT and PYTHON variables to trusted absolute paths for local inference. Provision dependencies, caches and weights beforehand. The adapter sets Hugging Face and Transformers offline, runs Python modules directly and never calls installation scripts. This does not sandbox third-party software. For strict isolation use a network-disabled runner.

```sh
python3 scripts/candidates.py probe
python3 scripts/candidates.py shape prop.png "$O/prop" --seed 42 --limit 20000 --size 512
python3 scripts/candidates.py texture relief.png "$O/detail" --reference relief.glb --size 1024
python3 scripts/candidates.py skeleton eagle.glb "$O/structure" --seed 42
```

- TRELLIS2_ROOT, TRELLIS2_PYTHON, TRELLIS2_WEIGHTS select the checkout, its interpreter and the local model directory. The upstream tested path uses Linux and a 24 GB class NVIDIA GPU. Pre-cache dependent encoders and background removal weights. Choose a face ceiling for the actual camera. The shape path uses a 512 grid and targets the requested count. The texture path reverses the normalization on its output copy, then compares positions with the source. A normalized box never establishes real scale. Review materials with moving light and explicitly check alpha on cutouts.
- UNIRIG_ROOT and UNIRIG_PYTHON select the checkout and interpreter. Use the repository's compatible Blender Python, Torch/CUDA and extension versions. Stage the Articulation-XL model files under the checkout's experiments directory or in the local Hugging Face cache. Each stage copies the inference code and input to disposable storage and records the selected checkpoint hash. Skeleton prediction can use reduced geometry. Check its hierarchy on the **original** mesh.
- A probe detects some missing prerequisites. Only completed inference can validate a checkout, all dependencies and weights. If a tool is absent retain the current asset, or use the local [measured rig method](character.md). Check model, dependency and input permissions separately.

Inspect the FBX from all sides. Correct any absent joints, check parentage, axes and near-joint clearances, and record the SHA-256 of the **reviewed** revision. Never blindly fill the approval argument from an unreviewed prediction. Use actual bone and mesh names. For an existing approved rig, inspect its export directly.

```sh
python3 scripts/candidates.py inspect edited.fbx "$O/hierarchy" --chain Arm/Forearm/Tip
python3 scripts/candidates.py skin eagle.glb "$O/weighted" --skeleton edited.fbx \
  --approved-sha256 "$REVIEWED_SHA256" --chain Arm/Forearm/Tip --pose Forearm X 55 --fixed Body
python3 scripts/candidates.py inspect "$O/weighted/candidate.glb" "$O/spread" \
  --reference eagle.glb --rig --chain Arm/Forearm/Tip --pose Forearm X -45 --fixed Body
```

Each chain lists direct parent/child links. Repeat --chain for the other wing, tail and legs. Repeat --fixed for whole mesh objects that must stay still under this rotation. For a continuous body mesh, inspect protected vertices separately by region. Keep Blender world metres for --tolerance (default 0.0001). Local-axis rotation angles use degrees.

Read run.json and inspection.json. Failures retain logs for diagnosis. Compare post-import bounds, triangle counts, two-way nearest vertex distances and UV layer counts. These checks can miss changed connectivity, UV coordinates, sockets, orientation of symmetric parts and local weight leaks. Compare a checker, asymmetric attachment and moving highlights separately. Test the imported asset through fold, extension, glide, loaded stroke and loop in the destination. Set a target-specific draw, memory and performance budget. Keep the approved build until both action and cost pass.

In the authoring repository, the Blender regression below checks a procedural wing and adjacent protected block. It accepts two opposite rotations and deliberately rejects a cross-bound block, a missing joint and a displaced reference. It exercises the inspection path independently of inference.

```sh
python3 -B scripts/test_candidates.py
```

[Shape exporter](https://github.com/microsoft/TRELLIS.2/blob/main/example.py) · [Texture normalization](https://github.com/microsoft/TRELLIS.2/blob/main/trellis2/pipelines/trellis2_texturing.py) · [UniRig stages](https://github.com/VAST-AI-Research/UniRig) · [Weight transfer](https://github.com/VAST-AI-Research/UniRig/blob/main/src/inference/merge.py)
