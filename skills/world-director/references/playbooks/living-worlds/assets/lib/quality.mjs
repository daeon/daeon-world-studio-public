// Quality indices are monotone. Treat these as starting budgets, not GPU guarantees.
export const tiers = Object.freeze([
  ['Performance', .62, 0, 0, 512],
  ['Smooth', .75, 4, 0, 768],
  ['Balanced', .85, 8, .5, 1024],
  ['Native', 1, 12, .75, 1536],
  ['Ultra', 1, 24, 1, 2048]
].map(([name, scale, samples, reflectionScale, shadowSize]) =>
  Object.freeze({name, scale, samples, reflectionScale, shadowSize})))

function tierIndex(index) {
  if (!Number.isInteger(index) || !tiers[index]) throw RangeError('quality index')
  return index
}
export function frameStats(times) {
  if (!times.length || !times.every(t => Number.isFinite(t) && t > 0)) throw RangeError('frame times in ms')
  const a = [...times].sort((a,b)=>a-b)
  const p = k => a[Math.ceil(k*a.length)-1]
  return {count:a.length, medianMs:p(.5), p95Ms:p(.95), p99Ms:p(.99)}
}

// Feed frame intervals, excluding loading and hidden time. No frame-by-frame allocations.
export function adaptiveQuality({initial=2, maxTier=4, fps=60, windowSize=90, cooldownMs=4000}={}) {
  tierIndex(maxTier)
  let index = Math.min(tierIndex(initial),maxTier), manual=false
  if (!Number.isFinite(fps) || fps < 1 || !Number.isInteger(windowSize) || windowSize<4 ||
    windowSize>3600 || !Number.isFinite(cooldownMs) || cooldownMs<0) throw RangeError('quality parameters')
  const budget = 1000/fps, times = []
  let slow=0, fast=0, remaining=0, last=null
  function clear() { times.length=0; slow=fast=remaining=0; last=null }
  function choose(level) {
    if (level !== null) index=Math.min(tierIndex(level),maxTier)
    manual=level!==null
    clear()
    return tiers[index]
  }
  function frame(ms) {
    if (manual) return tiers[index]
    if (!Number.isFinite(ms) || ms<=0) throw RangeError('frame interval')
    if (remaining>0) {remaining-=ms; return tiers[index]}
    times.push(ms)
    if (times.length===windowSize) {
      last=frameStats(times)
      times.length=0
      slow=last.p95Ms>budget*1.22 ? slow+1 : 0
      // A 60 Hz display caps RAF at roughly 16.7 ms. Permit a cautious trial upgrade.
      fast=last.p95Ms<=budget*1.05 && last.medianMs<=budget*1.02 ? fast+1 : 0
      const next=Math.max(0,Math.min(maxTier,index+(fast>=5 ? 1 : slow>=2 ? -1 : 0)))
      if (next!==index) {
        index=next
        remaining=cooldownMs*(slow>=2?3:1)
        slow=fast=0
      }
    }
    return tiers[index]
  }
  return {frame, choose, reset:clear, get current(){return tiers[index]}, get stats(){return last}}
}
