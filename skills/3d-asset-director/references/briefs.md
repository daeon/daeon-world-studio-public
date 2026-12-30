# Reusable production briefs

Adapt the following instructions to the task, model and client. Keep the same project rules and acceptance criteria across sessions. Use a capable planner or director for long dependency chains, a builder suited to the implementation language, and a fresh critic where authorized. For simple work one agent can run separate passes. Choose models by current tool access, quality, cost and context. The article's Opus and Fable examples describe builder and director roles. No particular version is required.

## Project rules template

Record the following in the existing project brief or in an asset-local rules file when appropriate. Keep project-wide changes in scope. Preserve a short correction log with the failing example, the rule and a test. Do not silently turn a preference for one asset into a global rule.

- Asset, usage distance, art direction, target host, hardware and export format.
- Units, coordinate basis, origin, pivot hierarchy, nominal dimensions and tolerances.
- Reference sources, permitted uses and uncertain measurements.
- Budgets by role, visible instance count, material inputs, texture limits and fallback.
- Part ownership, sockets, motion ranges, collision requirements and save compatibility.
- Rebuild commands, output directory convention, matching cameras, reviewer and iteration cap.
- Approval points when requested, including optional sign-off on the numeric plan and final high-cost output. Continue with authorized drafts and routine builds.
- Latest correction, measured cause, affected scope and test that should fail before the fix.

## Stage prompts

| Stage | Adaptable instruction |
| --- | --- |
| Live inventory | Inspect this open copy. Return units, active collection, object names, types, transforms and dimensions. Capture the current viewport. Make no scene changes. |
| Headless | Recreate the scene from a clean start using one script per reusable step. Save a portable model and matched previews. Reopen the exported file and report the measured differences. |
| Reference sheet | Create separate front, side and top orthographic views of the same original design. Use an identical scale, aligned datum, plain background and complete uncropped shape. Preserve the specified dimensions and asymmetric landmarks. |
| Measurement | Resolve known lengths before geometry. Write the parts, parent IDs, endpoints, width, height, depth, material and constraints in parts.json. List uncertain values separately and identify conflicts. |
| One component | Build the named component from its profile. Connect it to the parent datum. Check fit in millimetres, match the side image and inspect the reverse view. Preserve unrelated parts. |
| Reviewer | Inspect the raw references and candidate independently. Identify up to five visible mismatches. For each, name a location, measurement, proposed correction and verification view. Mark what cannot be measured. |
| Character source | Prepare front, side and rear views in the same relaxed rest pose. Empty hands, clear limbs, matching profile and consistent left-right markers. Inspect the returned mesh before adding a bone. |
| Rig | Separate attachments, identify deformation loops, derive joints from a calibrated grid and record parent, rest axis, allowed influences and limits. Test contact drift and the loop seam. |
| Materials | Inspect the actual destination under neutral and grazing light. Check the smallest useful texture size and match the scale of real surface detail. |
| Handoff | Rebuild from the source, import into the requested host, exercise the most demanding interaction and report what passed, what failed and what remains untested. |

## Apply to an interactive world

For a vehicle upgrade, define attachment and clearance before modelling the aesthetic change. Produce two compatible parts, exercise a swap while stationary and moving, verify progress survives reload and check every LOD. For a building, keep bay dimensions, corners and passage clearance shared across variants. For an animated specimen, preserve skeletal landmarks and test extreme poses against the same light and camera. For a museum object, validate initial placement, exploded offset and exact return under user control.
