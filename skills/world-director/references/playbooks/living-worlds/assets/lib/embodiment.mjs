// Local eye offsets only. Add to the unmodified camera pose, then resolve collisions.
// Speed is horizontal distance travelled per second. Pass steady for reduced motion.
// A deliberate crouch remains available when decorative sway is disabled.
export function createWalk({ strideM = 1.48, crouchM = 0.43, intensity = 1 } = {}) {
  if (![strideM, crouchM, intensity].every(Number.isFinite) ||
      strideM <= 0 || crouchM < 0 || intensity < 0 || intensity > 2)
    throw RangeError('Invalid walk configuration')
  const tau = Math.PI * 2
  let phase, gain, lowering
  function reset() { phase = gain = lowering = 0 }
  reset()
  function step({ speed = 0, dt, steady = false, crouch = false }) {
    if (!Number.isFinite(dt) || dt < 0 || !Number.isFinite(speed))
      throw RangeError('Invalid walk sample')
    const seconds = Math.min(dt, 0.1) // Avoid large jumps after a suspended frame
    const metresPerSec = Math.min(Math.abs(speed), strideM * 1.7)
    const target = Math.min(1, metresPerSec / 1.45) * intensity
    const down = crouch ? crouchM : 0
    lowering += (down - lowering) * -Math.expm1(-seconds / 0.105)
    if (steady || intensity === 0) {
      phase = gain = 0
      return { x: 0, y: lowering ? -lowering : 0, roll: 0 }
    }
    phase = (phase + tau * metresPerSec * seconds / strideM) % tau
    gain += (target - gain) * -Math.expm1(-seconds / 0.13)
    const sway = gain * Math.sin(phase)
    return { x: 0.012 * sway, y: 0.014 * gain * Math.sin(2 * phase) - lowering,
             roll: 0.004 * sway }
  }
  return { step, reset }
}
