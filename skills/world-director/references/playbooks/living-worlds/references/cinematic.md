# Cinematic lighting and architectural realism

Use one visual hypothesis for each pass. Example: the stair should be readable in shadow because the court reflects warm light. Lock the pose, clock, seed and exposure before testing. Toggle the donor off and on, inspect the underside of the stair and check for leaks into the corridor behind it. Keep one key light with consistent direction across shadows, glass, fog and water.

## Pick a path

- Use the host's lighting, collision and color systems first. For a site with existing WebGL, Three.js or WebGPU, translate these values to its native materials and uniforms. Never add a second render loop. Use CPU helpers on samples, baked masks, probes and frame parameters. For full-screen shading port the calculations to shaders.
- For a working example, serve assets/ over local HTTP and open demo.html. Drag the sun or use arrows. Home restores the sun. Compare controls with motion off. The hall uses analytical flat wall intersections, projected openings, filtered shaft samples and a reflected ray through the same room. It uses a single diffuse donor estimate. Its mobile fallback is a separately labelled Canvas relief. Keep the demo independent from production art.
- Copy assets/lib into an unused project-owned directory preserving relative imports. Import selectively. The modules below are native ES modules, with metres, seconds, linear RGB triples and Y up unless specified. Align axes before use. Bring in only the features that change the requested view.

## Transfer light

For directional light, share a unit vector pointing from the surface toward the source. For global illumination estimates, evaluate donor illumination once including its own direct visibility. Then estimate the visible area from donor to receiver. The receiver can face away from the sun. A blocked path contributes zero. If several patches illuminate a sample, normalize their total form factor to at most one. Skip this approximation where baked illumination already includes that contribution.

```js
import {kelvin, fromSRGB, toSRGB} from './lib/photometry.mjs'
import {bounce, patchFactor} from './lib/indirect-light.mjs'
import {shafts, composite} from './lib/volumetrics.mjs'
import {mixReflection} from './lib/reflections.mjs'
const sun = kelvin(4200).map(c => c * 4)
const donor = fromSRGB([.18,.72,.68])
const stone = fromSRGB([.69,.58,.46])
const fill = bounce(sun, donor, stone, {
  visibility: .7, formFactor: patchFactor(2.5, 1.8, .82, .74)
})
const surface = stone.map((c,i) => .17*c + fill[i])
const wet = mixReflection(surface,[.38,.58,.76],{cosTheta:.3,roughness:.27})
const air = shafts({distance:9, density:.027, sun, cosTheta:.8, steps:12,
  visibility: t => t>.36 && t<.6 ? 1 : 0})
const displayRGB = toSRGB(composite(wet,air),-.15)
```

The example uses fixed inputs for one shaded patch. Supply actual visibility and reflected environment samples in a scene. Use reflect(incoming,normal) to obtain the lookup direction. For shallow water, distort the normal at multiple scales. Supply a prefiltered blurred sample for rough surfaces. Fade missing screen-space hits toward an environment probe. Keep the horizon stable at grazing angles.

kelvin gives relative color, not luminous power. Adapt exposure with adaptEV(previous,target,dt,tau) in stops and keep UI outside that adjustment. Use toSRGB only at final display if the renderer has no output transform. The CPU helper uses a Reinhard shoulder by default. The hall shader uses a fitted filmic curve. Match the operator for quantitative comparisons. Verify actual HDR support before claiming HDR output.

Use fog(distance,density) for cheap transmittance. For shafts, supply visibility at normalized ray position t, clamp to scene depth and check blockers from each point to the light. For a common light source, use the same geometry as its surface shadows. On constrained hardware reduce sample count and buffer resolution. Preserve visible contact edges. When temporal accumulation is used, discard old frames after a cut or a depth discontinuity.

## Inspect materials

Pass object-space metres to ageSurface from material-age.mjs. Choose stone, marble, ceramic, metal, bronze, glass, textile or wood. Feed normalized contact, edge, drainage, shelter and age masks. Supply current wetness separately. Multiply base linear albedo by tint and use roughness as a perceptual material value. Keep the seed stable. Check high-contact polish on the path, runoff beneath a sill and dust under a ledge. Use restrained wear for conserved objects.

For a relief or textile use bindLightInspector(target,onChange,{azimuth:245,elevation:15}) from light-inspector.mjs on a focusable labelled drag area. Reserve this gesture only during inspection and restore the previous camera controls on exit. Azimuth is in degrees from +Z toward +X. Elevation is above the horizon. Read direction in onChange. Support arrows, Shift for fine movement, Home to reset, and an alternative visible control. Save and call the returned dispose() on teardown. For a historical study preserve original geometry and label conjectural reconstruction. A projected highlight cannot establish missing details.

## Camera and capture

- optics.mjs exports verticalFov(focalMM,sensorHeightMM) in radians, distort([x,y],k1,k2) for inverse sampling in normalized optical coordinates, rackFocus(currentM,targetM,dt) and blurPixels(distanceM,focusM,screenHeight). Blur returns the diameter. Clamp blur, handle edge overscan and reject depth discontinuities. Avoid wobble over text or carvings.
- embodiment.mjs exports createWalk(). Use step({speed,dt,steady,crouch}) with horizontal metres per second. Apply local x,y,roll to an unmodified reference pose each frame, resolve collision and call reset() on teleport. Opt out of decorative motion by default for reduced motion.
- cinematography.mjs exports interpolateShot(from,to,t). Supply eye and target triples, vertical fov in radians, optional focus in metres and normalized time. Verify passage clearance at intermediate poses. Skip animation for a steady transition.
- photography.mjs exports capturePNG({width,height,render,snapshot,restore}). Redraw to the supplied offscreen canvas with frozen exposure, seed and time, avoiding UI. Return or await all rendering. Use paired snapshot and restore when changing shared state. Serialize exports and release temporary targets. Cap at 12 megapixels and 8192 pixels on either axis. Test a failed render, a second capture and restored interaction.

## Budgets and regression checks

Use adaptiveQuality({fps:60,initial:2,maxTier:4}) from quality.mjs. Pass frame intervals in milliseconds to frame(ms) and apply changes only on tier transitions. Choose a capability ceiling before allocating anything. choose(index) locks a profile and choose(null) resumes adaptation. reset() clears history. Keep motion, navigation and narrative independent. Ignore hidden and loading intervals. Prefer GPU timestamps for rendering costs. The controller uses frame intervals, so a display cap can mask headroom. Use frameStats(times) for median, p95 and p99 on a repeatable route. A static scene can render on demand.

Run node scripts/check.mjs. It exercises numerical and lifecycle contracts. For a browser pass, compare the same fixed scene with each feature disabled separately. Test WebGL loss or forced 2D fallback, small portrait and desktop viewports, manual quality, touch, motion off, still dimensions, and post-capture state. Verify that low quality retains spatial cues. Record what was observed, what was simulated and what needs a real device.
