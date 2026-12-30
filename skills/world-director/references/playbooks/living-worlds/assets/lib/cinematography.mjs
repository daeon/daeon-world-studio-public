import { verticalFov } from './optics.mjs'

const mix = (a, b, t) => a * (1 - t) + b * t
const dot = (a, b) => a.reduce((sum, x, i) => sum + x * b[i], 0)
const scaled = (v, s) => v.map(x => x * s)

function pose({ eye, target, fov = verticalFov(), focus }) {
  if (![eye, target].every(p => p?.length === 3 && Array.from(p).every(Number.isFinite)))
    throw RangeError('Expected eye and target as 3-vectors')
  const d = Array.from(target, (x, i) => x - eye[i])
  const length = Math.hypot(...d)
  focus ??= length
  if (!(length > 1e-8 && Number.isFinite(length) && fov > 0 && fov < Math.PI &&
        Number.isFinite(focus) && focus > 0)) throw RangeError('Invalid shot')
  return { eye: Array.from(eye), look: scaled(d, 1 / length), fov, focus, length }
}

// Spherical interpolation of look vectors keeps the camera aimed even for a half turn.
function turn(a, b, t) {
  const cos = Math.max(-1, Math.min(1, dot(a, b)))
  let axis = b.map((x, i) => x - cos * a[i])
  let norm = Math.hypot(...axis)
  if (norm < 1e-9) {
    if (cos > 0) return a
    const ref = Math.abs(a[1]) < 0.95 ? [0, 1, 0] : [1, 0, 0]
    axis = [a[1]*ref[2]-a[2]*ref[1], a[2]*ref[0]-a[0]*ref[2], a[0]*ref[1]-a[1]*ref[0]]
    norm = Math.hypot(...axis)
  }
  const angle = Math.acos(cos) * t
  return a.map((x, i) => x*Math.cos(angle) + axis[i]*Math.sin(angle)/norm)
}

// Fixed endpoint poses, normalized time, metres, vertical field of view in radians.
// Keep paths clear of geometry in the host. For reduced motion use a direct cut.
export function interpolateShot(from, to, t) {
  if (!Number.isFinite(t)) throw RangeError('Invalid shot time')
  const a = pose(from), b = pose(to)
  const u = Math.min(1, Math.max(0, t))
  const k = u*u*(3 - 2*u)
  const eye = a.eye.map((v, i) => mix(v, b.eye[i], k))
  const dir = turn(a.look, b.look, k)
  const length = mix(a.length, b.length, k)
  return {
    eye, target: eye.map((x, i) => x + dir[i] * length),
    fov: 2 * Math.atan(mix(Math.tan(a.fov / 2), Math.tan(b.fov / 2), k)),
    focus: 1 / mix(1 / a.focus, 1 / b.focus, k)
  }
}
