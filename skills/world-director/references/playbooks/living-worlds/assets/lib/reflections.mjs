import {clamp,linearRGB,vector} from './photometry.mjs'

export function fresnel(cosTheta,f0=.04) {
  const f = clamp(f0)
  return f+(1-f)*(1-clamp(cosTheta))**5
}

// Incident ray points toward the surface. Return reflected direction at equal length.
export function reflect(direction,normal) {
  const d = vector(direction), n = vector(normal), length = Math.hypot(...n)
  if (length < 1e-10 || !Number.isFinite(length)) throw RangeError('Invalid surface normal')
  const unit = n.map(x=>x/length)
  const twiceDot = 2*d.reduce((sum,x,i)=>sum+x*unit[i],0)
  return vector(d.map((x,i)=>x-twiceDot*unit[i]))
}

// Blend sharp and broad environment samples using squared roughness. The host
// supplies reflected radiance. Without a blurred sample, fade toward base.
export function mixReflection(base,reflected,{
  cosTheta=1,f0=.04,roughness=0,visibility=1,blurred=base
}={}) {
  const sharp = linearRGB(reflected), broad = linearRGB(blurred)
  const r = clamp(roughness)**2, weight = fresnel(cosTheta,f0)*clamp(visibility)
  return linearRGB(base).map((v,i)=>v*(1-weight)+(sharp[i]*(1-r)+broad[i]*r)*weight)
}
