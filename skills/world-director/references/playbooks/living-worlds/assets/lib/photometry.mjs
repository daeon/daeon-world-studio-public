// CPU light math. Linear sRGB primaries. Scene values may exceed 1.
// Allow HDR up to half-float maximum. Encode only at the display boundary.
export function clamp(x, lo = 0, hi = 1) {
  if (!Number.isFinite(x)) throw new RangeError('Expected a finite scalar')
  return Math.max(lo, Math.min(hi, x))
}
export function vector(v) {
  if (v?.length !== 3 || ![v[0],v[1],v[2]].every(Number.isFinite))
    throw new TypeError('Expected a finite 3-vector')
  return [v[0],v[1],v[2]]
}
export const linearRGB = v => vector(v).map(x => clamp(x, 0, 65504))

export function fromSRGB(rgb) {
  return vector(rgb).map(value => {
    const x = clamp(value)
    return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4
  })
}

export function expose(rgb, ev = 0) {
  const gain = 2 ** clamp(ev, -24, 24)
  return linearRGB(rgb).map(x => Math.min(65504, gain * x))
}

// Soft Reinhard shoulder by default. Set toneMap=false for display-linear inputs.
export function toSRGB(rgb, ev = 0, toneMap = true) {
  return expose(rgb, ev).map(value => {
    const x = toneMap ? value / (1 + value) : clamp(value)
    return x <= .0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - .055
  })
}

export function adaptEV(previous, target, dt, tau = .5) {
  const a = clamp(previous, -24, 24), b = clamp(target, -24, 24)
  const elapsed = clamp(dt, 0, 1e6)
  const response = clamp(tau, .000001, 1e6)
  return a + (b - a) * -Math.expm1(-elapsed / response)
}

// Approximate blackbody color by integrating Planck radiance at 5 nm steps
// against Wyman, Sloan & Shirley's analytic CIE observer fits. Normalize by
// peak channel. Set intensity separately. Evaluate once per temperature change.
export function kelvin(K) {
  const temperature = clamp(K, 1000, 25000)
  let X = 0, Y = 0, Z = 0
  for (let nm = 380; nm <= 780; nm += 5) {
    const bell = (center, left, right) => {
      const t = (nm - center) * (nm < center ? left : right)
      return Math.exp(-.5 * t * t)
    }
    const energy = (550/nm) ** 5 / Math.expm1(1.438776877e7 / (nm * temperature))
    X += energy * (.362 * bell(442,.0624,.0374) + 1.056 * bell(599.8,.0264,.0323) - .065 * bell(501.1,.049,.0382))
    Y += energy * (.821 * bell(568.8,.0213,.0247) + .286 * bell(530.9,.0613,.0322))
    Z += energy * (1.217 * bell(437,.0845,.0278) + .681 * bell(459,.0385,.0725))
  }
  const rgb = [3.24045*X - 1.53714*Y - .49853*Z, -.96927*X + 1.87601*Y + .04156*Z, .05564*X - .20403*Y + 1.05723*Z]
  const peak = Math.max(...rgb)
  return rgb.map(x => clamp(x / peak))
}
