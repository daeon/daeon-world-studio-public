# TSL and node-material patterns

## Contents

- Role of TSL
- Stable data flow
- Field/deformation pattern
- Visibility and masks
- Version discipline

## Role of TSL

Use TSL to express reusable GPU math and compose node materials without dropping the procedural architecture into an opaque shader string. The representation still belongs to the application and its buffers; TSL realizes it at vertex, fragment, or compute stages.

The exact import paths and node names vary with the installed Three.js release. Inspect the project's package version and official examples before coding. Treat snippets here as structural patterns, not copy-paste API guarantees.

## Stable data flow

Keep a clear flow:

```text
CPU layout → attributes/instance data
settings   → uniforms/nodes
time       → one shared clock uniform
world pos  → spatial field
field      → position offset / mask / emission
```

Prefer one shared time source and one field definition reused by related materials. Avoid separate ad hoc clocks that cause objects intended to share an environment to drift apart.

## Field and deformation pattern

Conceptually:

```ts
const p = positionWorld;
const phase = dot(p, direction) * frequency - time * speed;
const displacement = normalWorld * sin(phase) * amplitude;
positionNode = positionLocal + displacementInLocalSpace;
```

Decide where the displacement is defined. A world-space field produces a shared environment; an object-local field travels with the object. Convert the displacement into the coordinate space expected by the position node.

## Visibility and masks

Prefer continuous masks or rank thresholds over deleting instances during interaction. A stable instance can be hidden with a zero scale, a vertex mask, an alpha/emission mask, or a branch in the node graph. Choose based on bounds, shadows, transparency, and overdraw:

- zero scale reduces visible geometry but may retain instance cost and affect bounds;
- vertex masking preserves topology but still runs the vertex stage;
- fragment discard can be expensive under overdraw and may affect shadows;
- material/emission masking is often the cleanest appearance-only control.

When a threshold is used, keep the rank as stable attribute data and pass the threshold as a uniform.

## Version discipline

- Check the renderer and material class actually used by the project.
- Confirm whether the project uses node materials, custom shader materials, or both.
- Keep fallback behavior for WebGL only when the user requires it.
- Avoid mixing TSL nodes and GLSL snippets without a deliberate interop boundary.
- Validate compilation early with the smallest scene before adding instancing and postprocessing.
