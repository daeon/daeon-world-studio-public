import {clamp, linearRGB, vector} from './photometry.mjs'

// Approximate one diffuse transfer between two patches in linear RGB.
// Incident is already cosine-weighted. Form factor includes angular coverage.
// When gathering multiple donors, normalize their form factors to a sum <= 1.
export function bounce(incident, donor, receiver, {visibility=1, formFactor=.25, gain=1}={}) {
  const a = vector(donor), b = vector(receiver)
  const weight = clamp(visibility) * clamp(formFactor) * clamp(gain)
  return linearRGB(incident).map((light,i) => light * weight * clamp(a[i]) * clamp(b[i]))
}

// Differential patch approximation. Cosines point toward the opposite patch.
// Subdivide close or large emitters to avoid the near-field approximation.
export function patchFactor(area, distance, cosDonor, cosReceiver) {
  const d = clamp(distance, 1e-6, 1e12)
  return clamp(clamp(area, 0, 1e12) * clamp(cosDonor) * clamp(cosReceiver) / (Math.PI * d * d))
}
