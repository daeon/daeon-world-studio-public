# Organic assets, rigging and motion

For generated geometry or rigging, read [candidate generation and reimport](candidates.md). It separates the editable skeleton from the skin stage and tests nearby surfaces after transfer.

## Select an input

Work from authored anatomy, a procedural surface, a licensed source mesh, or an approved local or hosted generator. Do not require a generator. For image-to-mesh use one consistent front, side and back turnaround. Keep a neutral A-pose where appropriate, relaxed hands empty, unobstructed joints, flat light, neutral background and identical scale. Put one view in each named slot and check the rear for a mirrored face before continuing. Record provider, rights, seed, units and settings. Preserve a raw copy.

For an animal establish the gait or flight cycle first. Mark support contacts, major masses, rest angles and range of motion. For stylized subjects preserve deliberate exaggeration against the chosen reference. Use Procedural Form Designer when the shape grows or branches.

## Prepare the deformation mesh

1. Orient and scale at import. Inspect hands, toes, eyes, thin clothing, undercuts and boundaries. Split loose islands or separate a selected material or seam-bounded region on a copy. Cut and close the hidden side of fused shells. Retain matched pivots and rest transforms. An elbow cannot articulate a fused forearm and coat.
2. Keep a detailed source for projection. Clean duplicates within a measured distance, check normals and remove isolated fragments. Preserve UV seams and expression targets. Treat voxel remeshing as an optional volume rebuild for solid, untextured meshes. It can seal gaps and destroy fine detail. Decimation is a triangle reduction method. For important joints redirect edge loops around bends, eyelids and mouths. Retopologize by hand or with an available approved tool where needed. Check silhouette and deformation after simplification.
3. For a textured high-to-low transfer, unwrap the target, align both in the same rest space, and use a selected-to-active bake from the high object to the active low object with a checked cage. Start with a small tile. Inspect missed rays and projection onto adjacent limbs. Preserve source texture coordinates until transfer succeeds.
4. Render orthographic views with a physical grid. Convert calibrated joint centers to a common basis. A landmark observed in two suitable views gives three coordinates. Resolve occluded landmarks explicitly. For the kit, convert glTF (x,y,z) to Blender (x,-z,y). Specify joints after import in world metres. Verify opposite limbs and axes with a single asymmetric pose.

## Run the included skeleton example

From the skill root with O a scratch directory:

```sh
python3 scripts/wing.py "$O/wing"
python3 scripts/pipeline.py build "$O/wing.glb" "$O/flight" --rig assets/joints.json --fbx --bake 256 --godot
```

This is an original deformation fixture. Replace it with the project asset and measured skeleton. Run the same process on a clean GLB, OBJ or FBX. Use an isolated, trusted Blender scene only for a clean input with no unrelated objects. Supply a fresh output directory. Omit optional bake, FBX or engine tests when unnecessary. The FBX is exported from the rig stage before any surface pass. The final textured output is GLB. Save the native master for edits.

- Copy assets/joints.json. Declare bones parent first, with unique IDs, head, tail and optional roll in degrees. Shared endpoints connect. Use the target's naming and rest pose. For Mixamo-style compatibility map hips, spine, left and right arm, forearm, hand, thigh, shin and foot explicitly. Confirm the target humanoid mapping, scale and retargeted pose instead of relying on names alone.
- Optional weld_m, voxel_m and reduce run in that order. Set triangle_limit to bound the total after cleanup. Voxel reconstruction can increase the triangle count significantly even after a reduction pass. They operate in Blender world metres after applying transforms. Leave destructive options absent for authored topology. The sample is an unskinned copy. The tool rejects existing rigs, shape keys and vertex groups. Use a native retargeting workflow on those.
- Set weights by mesh name. Use {"rigid":"Hand"} for a held rigid object or {"allow":["Spine","Chest"]} for a torso garment that must ignore arm bones. Include shoulder or sleeve influences where motion demands them. Otherwise proximity to bone segments seeds up to four normalized influences. Proximity can leak across thin gaps. Inspect and paint problem joints. Use cloth constraints or correctives for layered clothing.
- Clip keys are frame-indexed local XYZ Euler degrees converted to quaternions, with optional per-bone locations in local metres. Use a single rest pose, a consistent FPS and explicit endpoints. Repeat per action and merge verified actions into the native master when several clips are required. Test root motion separately.
- Contacts sample the named bone tail, or head with "at":"head", on every frame of the inclusive interval. Set max_m from tolerated world drift. The example tests a stationary anchor. Use an actual foot marker during stance for walkers. Sample a second point for heel-to-toe pivoting. Check floor height and mesh penetrations separately.
- For loops, tolerance_m bounds maximum vertex position error. Set max_velocity_error_mps to enforce a velocity limit and min_motion_m to reject imperceptible motion. Compare final and first positions, adjacent finite differences and sampled motion. Treat low speed as legitimate for a static pose only when static is explicit. On failure inspect report.json before export. Render extremes, contact, seam and reverse angles in the destination.

For a native-only implementation, translate the joint table into skeletal nodes and parent-local rest frames, store inverse bind matrices and four normalized indices and weights per vertex. Blend transformed bind-space positions in the correct coordinate frame. Transform normals consistently. Reuse the contact and seam criteria. In Godot inspect Skeleton3D, Skin and AnimationPlayer. In Unreal validate the reference skeleton, sockets, retarget pose and animation sequence in an actual project. Preserve the user's existing rig if compatible.
