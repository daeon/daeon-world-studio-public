// Pinhole field of view and thin-lens depth of field. Apply optics before UI.
function positive(...values) {
  if (values.some(n => !Number.isFinite(n) || n <= 0))
    throw RangeError('Expected positive finite lens and distance values')
}

export function verticalFov(focalMM = 35, sensorHeightMM = 24) {
  positive(focalMM, sensorHeightMM)
  return 2 * Math.atan(sensorHeightMM / (2 * focalMM))
}

// Coordinates relative to the optical centre, in units of half the shorter side.
// Returns source coordinates for inverse sampling. Handle the edge crop in the host.
export function distort([x, y], k1 = 0, k2 = 0) {
  const r2 = x * x + y * y
  const gain = 1 + r2 * (k1 + k2 * r2)
  if (!Number.isFinite(gain) || gain <= 0 || 1 + 3*k1*r2 + 5*k2*r2*r2 <= 0)
    throw RangeError('Radial lens distortion folds or leaves its valid domain')
  return [x * gain, y * gain]
}

// Circle of confusion diameter, in pixels. Distances are positive linear camera Z in metres.
// The fragment shader should reject samples across occlusion boundaries.
export function blurPixels(distanceM, focusM, screenHeight, {
  focalMM = 35, sensorHeightMM = 24, fStop = 2.8, maxPixels = 32
} = {}) {
  positive(distanceM, focusM, screenHeight, focalMM, sensorHeightMM, fStop)
  if (focusM <= focalMM / 1000 || !Number.isFinite(maxPixels) || maxPixels < 0)
    throw RangeError('Invalid focus or blur limit')
  const diameterMM = focalMM ** 2 / (fStop * (focusM * 1000 - focalMM))
                     * Math.abs(1 - focusM / distanceM)
  return Math.min(maxPixels, diameterMM * screenHeight / sensorHeightMM)
}

// Smooth in dioptres to avoid snapping through near focus. dt and response in seconds.
export function rackFocus(currentM, targetM, dt, response = 0.22) {
  positive(currentM, targetM, response)
  if (!Number.isFinite(dt) || dt < 0) throw RangeError('Invalid time step')
  const decay = Math.exp(-dt / response)
  return 1 / (decay / currentM + (1 - decay) / targetM)
}
