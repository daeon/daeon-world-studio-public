import {clamp,linearRGB} from './photometry.mjs'

// Extinction per world unit. Fog returns the fraction of a surface still visible.
const depth = (d,k) => clamp(d,0,1e12)*clamp(k,0,1e12)
export const fog = (distance, density) => Math.exp(-depth(distance,density))

// Henyey-Greenstein phase in inverse steradians. cosTheta = 1 toward light.
export function phase(cosTheta,g) {
  const a = clamp(g,-.95,.95), mu = clamp(cosTheta,-1,1)
  return (1-a*a) / (4*Math.PI*(1+a*a-2*a*mu)**1.5)
}

// Single scattered sunlight and sky in a homogeneous medium. Sample the host's
// sun visibility (0..1) from eye t=0 to surface t=1. Sky is ambient radiance.
// For CPU use, evaluate sparse rays or light probes rather than full-res pixels.
export function shafts({
  distance, density=.02, sky=[.12,.16,.22], sun=[1,.93,.78],
  cosTheta=0, g=.35, steps=8, visibility=()=>1
}={}) {
  const d = depth(distance,density)
  const n = Math.round(clamp(steps,1,128))
  const ambient = linearRGB(sky), incident = linearRGB(sun)
  const loss = -Math.expm1(-d), segment = -Math.expm1(-d/n)
  let direct = 0
  for (let i=0; i<n && d>0; i++) {
    const fraction = clamp(visibility((i+.5)/n))
    direct += Math.exp(-d*i/n) * segment * fraction
  }
  const weight = Math.min(loss,direct)*phase(cosTheta,g)
  return {
    transmittance: Math.exp(-d),
    scatter: linearRGB(ambient.map((v,i)=>v*loss+incident[i]*weight))
  }
}
export function composite(surface, {transmittance,scatter}) {
  const amount = clamp(transmittance), light = linearRGB(scatter)
  return linearRGB(linearRGB(surface).map((x,i)=>x*amount+light[i]))
}
