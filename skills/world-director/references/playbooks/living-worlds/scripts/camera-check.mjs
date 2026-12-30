import assert from 'node:assert/strict'
import { verticalFov, distort, blurPixels, rackFocus } from '../assets/lib/optics.mjs'
import { createWalk } from '../assets/lib/embodiment.mjs'
import { interpolateShot } from '../assets/lib/cinematography.mjs'
import { capturePNG } from '../assets/lib/photography.mjs'

const close = (v, w, tolerance = 1e-8) => assert.ok(Math.abs(v - w) <= tolerance)
close(verticalFov(12), Math.PI / 2)
assert.deepEqual(distort([0.2, 0.3]), [0.2, 0.3])
assert.throws(() => distort([1, 0], -1), RangeError)
assert.equal(blurPixels(1, 1, 1080), 0)
assert.ok(blurPixels(0.5, 1, 1080) > blurPixels(0.5, 1, 1080, { fStop: 8 }))
assert.equal(blurPixels(0.001, 1, 1080), 32)
assert.throws(() => blurPixels(3, 0.01, 1080))
close(rackFocus(rackFocus(5, 2, 0.1), 2, 0.1), rackFocus(5, 2, 0.2))
function walk(hz) {
  const w = createWalk()
  let p
  for (let i = 0; i < hz; i++) p = w.step({ dt: 1/hz, speed: 1.15 })
  assert.deepEqual(w.step({ speed: 1, dt: 1/hz, steady: true }), { x: 0, y: 0, roll: 0 })
  assert.ok(w.step({ crouch: true, dt: 1/hz, steady: true }).y < 0)
  w.reset()
  assert.equal(w.step({ dt: 0 }).y, 0)
  return p
}
const p = walk(30), q = walk(120)
for (const k of ['x', 'y', 'roll']) close(p[k], q[k])
const a = { eye: [0, 0, 0], target: [0, 0, 1] }
const b = { eye: [0, 0, 1], target: [0, 0, -1] }
const shot = interpolateShot(a, b, 0.5)
close(Math.abs(shot.target[0]), 1.5)
close(shot.eye[2], 0.5)
close(shot.focus, 4/3)
assert.throws(() => interpolateShot(a, { eye: b.eye, target: b.eye }, 1))

// Exercise host rollback and buffer disposal without requiring a GPU. Never install a global shim outside this test.
const original = globalThis.OffscreenCanvas
try {
  let state = 'view', last
  globalThis.OffscreenCanvas = class {
    constructor(width, height) { this.width = width; this.height = height; last = this }
    convertToBlob() { return new Blob(['mock'], { type: 'image/png' }) }
  }
  const args = { width: 3840, height: 2160, snapshot: () => state,
    restore: s => { state = s }, render: canvas => { state = 'capture'; assert.equal(canvas.width, 3840) } }
  assert.equal((await capturePNG(args)).type, 'image/png')
  assert.equal(last.width, 1)
  assert.equal(state, 'view')
  await assert.rejects(capturePNG({ ...args, render: async () => { state = 'failed'; throw Error('test fault') } }), /test fault/)
  assert.equal(state, 'view')
  await assert.rejects(capturePNG({ ...args, render: c => { c.convertToBlob = () => null } }), /encoding/)
  await assert.rejects(capturePNG({ ...args, height: 5000 }), RangeError)
  await assert.rejects(capturePNG({ ...args, restore: undefined }), TypeError)
} finally {
  if (original === undefined) delete globalThis.OffscreenCanvas
  else globalThis.OffscreenCanvas = original
}
console.log('Lens, motion, shot interpolation and capture rollback tests passed')
