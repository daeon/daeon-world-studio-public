// Request an explicit offscreen redraw at print resolution. Do not resize the active canvas.
// When mutating shared renderer settings, provide snapshot() and restore(savedState).
// The host must serialize captures and include exposure, render targets and viewport in its snapshot.
export async function capturePNG({ width, height, render, snapshot, restore }) {
  if (![width, height].every(n => Number.isSafeInteger(n) && n > 0 && n <= 8192) ||
      width * height > 12_000_000)
    throw RangeError('PNG limited to 12 megapixels and 8192 pixels per side')
  if (typeof render !== 'function' || ((snapshot !== undefined || restore !== undefined) &&
      (typeof snapshot !== 'function' || typeof restore !== 'function')))
    throw TypeError('Provide render and optionally both snapshot and restore')
  const canvas = typeof OffscreenCanvas === 'function' ? new OffscreenCanvas(width, height)
    : globalThis.document?.createElement('canvas')
  if (!canvas) throw Error('PNG capture requires a canvas implementation')
  try {
    if (canvas.width !== width) canvas.width = width
    if (canvas.height !== height) canvas.height = height
    const saved = await snapshot?.()
    try {
      await render(canvas)
      if (canvas.width !== width || canvas.height !== height)
        throw Error('Capture dimensions changed during rendering')
      const png = canvas.convertToBlob
        ? await canvas.convertToBlob({ type: 'image/png' })
        : await new Promise(resolve => canvas.toBlob(resolve, 'image/png'))
      if (!png?.size || png.type !== 'image/png') throw Error('PNG encoding failed')
      return png
    } finally {
      await restore?.(saved)
    }
  } finally {
    canvas.width = canvas.height = 1
  }
}
