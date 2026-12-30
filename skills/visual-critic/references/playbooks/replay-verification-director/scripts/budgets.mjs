// Portable presentation policies. Host physics, events and clock are read-only.
function positive(n) {
  if (!Number.isFinite(n) || n <= 0) throw RangeError('expected a positive finite number')
  return n
}

export function timings(intervals, hz=60) {
  const budget = 1000 / positive(hz)
  if (!intervals.length) throw RangeError('no visible frames')
  const sorted = intervals.map(positive).sort((a,b)=>a-b)
  const q = p => sorted[Math.ceil(sorted.length*p)-1]
  let streak=0, worstRun=0
  for (const dt of intervals) {
    streak = dt > budget*1.08 ? streak+1 : 0
    worstRun = Math.max(worstRun,streak)
  }
  return {frames:sorted.length, budget, p50:q(.5), p95:q(.95), p99:q(.99),
    worst:q(1), worstRun, late:sorted.filter(x=>x>budget*1.08).length,
    stalls:sorted.filter(x=>x>budget*3).length}
}

// One independently adjustable rung per *measured* cause. 0 means full fidelity.
// Use the requested rung to reconfigure a view only after checking its protected cues.
export function governor({hz=60, window=60, depth=2, fixed=false}={}) {
  const budget=1000/positive(hz)
  if (!Number.isInteger(window)||window<5||!Number.isInteger(depth)||depth<1) throw RangeError('window/depth')
  const levels = {pixels:0, shadows:0, poses:0, uploads:0, residency:0}
  let samples=[], missed=0, stable=0, wait=0, hold=4, prior=null, trial=null, excluded=0
  const cuts=[]
  return {
    get levels(){return {...levels}},
    get excluded(){return excluded},
    frame(dt,{hidden=false, cause=null, workMs=null}={}) {
      if (hidden) {
        samples=[]; missed=stable=0; prior=null; excluded++
        return null
      }
      if (cause!=null && !Object.hasOwn(levels,cause)) throw RangeError('unknown cost')
      if (workMs!=null) positive(workMs)
      samples.push({dt:positive(dt),cause,workMs})
      if (samples.length<window) return null
      const set=samples; samples=[]
      const stats=timings(set.map(s=>s.dt),hz)
      const severe=stats.p50>budget*1.45 || stats.stalls>=2
      const overload=severe || stats.stalls>0 || stats.late/window>.05
      // Votes only from late frames. Avoid treating the last frame as the culprit.
      const late=set.filter(s=>s.dt>budget*1.08)
      const cost=Object.keys(levels).find(c=>late.filter(s=>s.cause===c).length>late.length/2)
      const headroom=!overload && stats.late===0 &&
        set.every(s=>s.workMs!=null && s.workMs<budget*.8)
      missed=overload && cost ? (cost===prior ? missed+1 : 1) : 0
      prior=cost
      stable=headroom ? stable+1 : 0
      let action='hold', lane=cost??null
      if (fixed) action='fixed'
      else if (wait>0) wait--
      else if (overload && !cost) action='profile'
      else if (overload && (severe || missed>=2)) {
        if(levels[cost]===depth) action='floor'
        else {
          if (trial===cost) hold=Math.min(32,hold*2)
          levels[cost]++; cuts.push(cost); action='reduce'
          trial=null; missed=stable=0; wait=1
        }
      } else if (stable>=hold && cuts.length) {
        lane=cuts.pop(); levels[lane]--; action='restore'; trial=lane
        stable=missed=0
      }
      return {action,lane,levels:{...levels},stats,excluded}
    }
  }
}

// Perspective approximation for a local height deviation near the optical axis.
// Use a conservative near depth, or project both endpoints for oblique views.
export function detail({deviation, depth, height, fov, limit=2, fine=false, contact=false, silhouette=false}) {
  if (positive(fov)>=Math.PI || !Number.isFinite(deviation) || deviation<0) throw RangeError('projection')
  const error=deviation*positive(height)/(2*positive(depth)*Math.tan(fov/2))
  const threshold=positive(limit)*(silhouette ? .6 : 1)*(fine ? .7 : 1)
  return {error,threshold,fine:contact||error>threshold}
}

// Demand is replaced every frame. Only the current generation may publish a page.
// Costs include partially uploaded pages. Keep the coarse scene outside this cache.
export function stream({capacity, upload, near, far, horizon=.4}) {
  if (![capacity,upload].every(n=>Number.isSafeInteger(n)&&n>0) ||
      positive(near)>=positive(far) || !Number.isFinite(horizon) || horizon<0) throw RangeError('stream bounds')
  const pages=new Map()
  let serial=0
  return {
    plan(items) {
      const demand=new Map()
      for (const {id,bytes,distance,closing=0,critical=false,revision=0} of items) {
        if (!id || demand.has(id)||!Number.isSafeInteger(bytes)||bytes<=0 ||
            !Number.isFinite(distance)||distance<0||!Number.isFinite(closing)) throw RangeError('invalid demand')
        const lead=Math.max(0, distance-Math.max(0,closing)*horizon)
        demand.set(id,{id,bytes,distance,lead,revision,critical})
      }
      const order=[...demand.values()].filter(p=>p.critical||p.lead<=near||(pages.has(p.id)&&p.distance<=far))
        .sort((a,b)=>Number(b.critical)-Number(a.critical)||a.lead-b.lead||String(a.id).localeCompare(String(b.id)))
      let reserved=0, left=upload
      const keep=new Set(), jobs=[], evicted=[], fallback=[]
      for (const item of order) {
        const {id,bytes,revision}=item
        if (reserved+bytes>capacity) {fallback.push(id);continue}
        reserved+=bytes; keep.add(id)
        let page=pages.get(id)
        if (!page || page.revision!==revision || page.bytes!==bytes) {
          if(page) evicted.push(page.token)
          page={id,bytes,revision,token:++serial,done:0,pending:0}
          pages.set(id,page)
        }
        if (page.done<bytes) {
          fallback.push(id)
          if(left && !page.pending) {
            const size=Math.min(left,bytes-page.done)
            jobs.push({id,token:page.token,offset:page.done,size})
            page.pending=size; left-=size
          }
        }
      }
      for(const [id,page] of pages) if(!keep.has(id)) {evicted.push(page.token);pages.delete(id)}
      return {jobs,evicted,fallback,reserved,issued:upload-left,ready:[...pages.values()].filter(p=>p.done===p.bytes).map(p=>p.id)}
    },
    complete({id,token,offset,size},success=true) {
      const p=pages.get(id)
      if(!p || p.token!==token || !p.pending || p.done!==offset || p.pending!==size) return false
      if(success) p.done+=size
      else p.token=++serial
      p.pending=0
      return true
    }
  }
}

// Share one sample across cameras. Apply samples by stable actor ID, never draw order.
export function crowd({maxUpdates=8, farStride=6, bytesPerPose=4096, paletteBytes=0}={}) {
  if (![maxUpdates,farStride,bytesPerPose].every(n=>Number.isSafeInteger(n)&&n>0) ||
      !Number.isSafeInteger(paletteBytes)||paletteBytes<0) throw RangeError('crowd limits')
  const cache=new Map()
  let previous=-1, spent=0
  return (actors,tick,sample)=>{
    if(!Number.isSafeInteger(tick)||tick<0) throw RangeError('tick')
    if (tick<previous) cache.clear()
    if(tick!==previous) spent=0
    previous=tick
    const live=new Set(actors.map(a=>a.id))
    if (live.size!==actors.length) throw Error('duplicate actor')
    for(const id of cache.keys()) if(!live.has(id)) cache.delete(id)
    const age=a=>tick-(cache.get(a.id)?.at??-farStride)
    const due=actors.filter(a=>a.critical ? age(a)>0 : age(a)>=farStride)
      .sort((a,b)=>Number(!!b.critical)-Number(!!a.critical)||age(b)-age(a)||String(a.id).localeCompare(String(b.id)))
    let updates=0
    for (const a of due) {
      if (spent>=maxUpdates && !a.critical) break
      cache.set(a.id,{at:tick, pose:sample(a,tick)}); updates++; spent++
    }
    const useGPU=actors.length*bytesPerPose<=paletteBytes
    return {updates,overrun:Math.max(0,spent-maxUpdates),palette:useGPU?'gpu-eligible':'cpu',
      pending:due.length-updates, poses:actors.map(a=>({id:a.id,...cache.get(a.id)}))}
  }
}
