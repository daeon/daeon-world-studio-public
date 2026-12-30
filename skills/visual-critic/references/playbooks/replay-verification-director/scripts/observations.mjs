// This module inspects observations. It never edits host state or selects graphics work.
export function pipeline({features=[], passes=[], samples=1, history=false, cut=false, reset=false, backend}) {
  const errors=[], names=new Set(), resources=new Set()
  const has=x=>features.includes(x)
  for (const pass of passes) {
    if (!pass.name || names.has(pass.name)) errors.push('pass-name')
    names.add(pass.name)
    for(const feature of pass.needs??[]) if(!has(feature)) errors.push('unsupported:'+pass.name+':'+feature)
    for(const other of pass.excludes??[]) if(passes.some(p=>p.name===other)) errors.push('conflict:'+pass.name+':'+other)
    if(pass.singleSample && samples>1 && !resources.has('resolved')) errors.push('resolve:'+pass.name)
    for(const read of pass.reads??[]) {
      if (!resources.has(read)) errors.push('missing:'+pass.name+':'+read)
      if (pass.writes?.includes(read)) errors.push('feedback:'+read)
    }
    for(const write of pass.writes??[]) resources.add(write)
    if(pass.compute && backend!=='webgpu') errors.push('compute:'+pass.name)
    if(pass.temporal && (!history || (cut&&!reset))) errors.push('history:'+pass.name)
  }
  if(passes.filter(p=>p.output).length!==1||!passes.at(-1)?.output) errors.push('output')
  return errors
}

// Deterministic illustrative schedule. Rain is liquid equivalent in mm/h.
// Integrating a piecewise linear wind avoids a discontinuity on seek or reversal.
export function atmosphere(keys, seconds, {sheltered=false,initialWater=0}={}) {
  if(!Number.isFinite(seconds)||seconds<0||!keys.length||keys[0].time!==0||
     !Number.isFinite(initialWater)||initialWater<0) throw RangeError('weather clock')
  let drift=0, water=initialWater, wind=0, cover=0, rain=0
  for(let i=0;i<keys.length;i++) {
    const a=keys[i], b=keys[i+1]??a
    if(![a.wind,a.time,a.cover,a.rain].every(Number.isFinite)||a.cover<0||a.cover>1||
      a.rain<0||(i && a.time<=keys[i-1].time)) throw RangeError('weather key')
    if(seconds<a.time) continue
    const dt=(b===a?seconds:Math.min(seconds,b.time))-a.time
    const t=b===a?0:dt/(b.time-a.time)
    const mix=k=>a[k]+(b[k]-a[k])*t
    wind=mix('wind'); rain=mix('rain'); cover=mix('cover')
    drift+=dt*(a.wind+wind)/2
    if(!sheltered) water+=dt*(a.rain+rain)/7200
  }
  return {wind,drift,rain,cover,water,direct:1-cover*.9}
}

export function consistency(w) {
  const bad=[]
  if (![w.rain,w.cover,w.direct,w.wind,w.drift,w.water].every(Number.isFinite)) return ['weather-data']
  if (w.rain>0 && w.cover<.35 && !w.shower) bad.push('rain-source')
  if (w.cover>.9 && w.direct>.7 && !w.localLight) bad.push('hard-sun')
  if (w.sheltered && w.localRain>0) bad.push('shelter')
  if (w.flagWind!=null && w.wind*w.flagWind<0 && !w.localGust) bad.push('wind-sign')
  if(w.priorWater>0 && w.water===0 && !w.dried) bad.push('instant-dry')
  if(w.thunder && !w.thunder.stylized) {
    const {strike,heard,metres,speed=343,tolerance=.08}=w.thunder
    if (![heard,strike,metres,speed,tolerance].every(Number.isFinite)||speed<=0||metres<0||tolerance<0||
        Math.abs(heard-strike-metres/speed)>tolerance) bad.push('arrival')
  }
  return bad
}

export function imageStats(data) {
  if (!data?.length || data.length%4) throw RangeError('expected RGBA8')
  let black=0, white=0, sum=0, sum2=0
  for(let i=0;i<data.length;i+=4) {
    const y=(54*data[i]+183*data[i+1]+19*data[i+2])/256
    sum+=y;sum2+=y*y;black+=Number(y<4);white+=Number(y>251)
  }
  const n=data.length/4
  return {black:black/n,white:white/n,mean:sum/n,contrast:Math.sqrt(Math.max(0,sum2/n-(sum/n)**2))}
}

export function inspect(s) {
  const errors=[], flags=[]
  if(!s || !s.build || !Number.isSafeInteger(s.tick)||s.tick<0||!s.backend||
    !s.quality || (!s.host || typeof s.host!=='object' || !Object.keys(s.host).length) || !Array.isArray(s.objects) || !s.graph) return {errors:['schema'],flags}
  errors.push(...pipeline({...s.graph,backend:s.backend}))
  if(s.weather) errors.push(...consistency(s.weather))
  const ids=new Set()
  for(const item of s.objects) {
    const {id,foot,surface,tolerance=.025,supported,critical,visible}=item
    if(!id || ids.has(id)) errors.push('identity')
    ids.add(id)
    if(critical && visible!==true) errors.push('lost-cue:'+id)
    if(supported){
      if(![foot,surface,tolerance].every(Number.isFinite)||tolerance<0) errors.push('support:'+id)
      else if(Math.abs(foot-surface)>tolerance) errors.push((foot>surface?'float:':'sink:')+id)
    }
  }
  if(s.image) {
    if(s.image.contrast<3) flags.push('low-contrast')
    if(s.image.black>.98 || s.image.white>.98) flags.push('clipping')
  }
  if(s.cameraBlocked) errors.push('obstruction')
  return {errors,flags}
}


// Each keyframe's held input describes all ticks since the preceding keyframe.
// One-shot actions, view changes and quality changes stay at the keyframe.
// A backward keyframe is an explicit seek. The host owns restoration semantics.
export function compileTape(recipe) {
  if(!Array.isArray(recipe?.steps) || !recipe.steps.length) throw Error('empty recipe')
  let prior=0
  const spans=recipe.steps.map(frame=>{
    if(!Number.isSafeInteger(frame?.tick)||frame.tick<0||
       (frame.held!==undefined&&!Array.isArray(frame.held))) throw Error('invalid recipe step')
    if(frame.tick-prior>100000) throw Error('split long routes into smaller spans')
    const span=[]
    for(let tick=prior+1;tick<frame.tick;tick++)
      span.push(frame.held===undefined?{tick}:{tick,held:frame.held})
    span.push(frame)
    prior=frame.tick
    return span
  })
  if(recipe.timingSteps!==undefined && JSON.stringify(recipe.timingSteps)!==JSON.stringify(spans.flat()))
    throw Error('timingSteps differs from captured inputs. Use a separate recipe.')
  return spans
}

const same=(x,y)=>JSON.stringify(x)===JSON.stringify(y)
const positive=n=>Number.isSafeInteger(n)&&n>0
const nonempty=x=>typeof x==='string'&&x.trim().length>0
function timingReasons(a,b,varyQuality) {
  if(!a.timing||!b.timing) return ['missing timing']
  const reasons=new Set()
  for(const r of [a,b]){
    const m=r.timingMeta, t=r.timing
    if(!nonempty(m?.machine)) reasons.add('machine')
    if(!m || !positive(m.width)||!positive(m.height)||!Number.isFinite(m.dpr)||m.dpr<=0)
      reasons.add('viewport')
    if(!nonempty(r.browser)||typeof r.softwareRequested!=='boolean') reasons.add('browser')
    if(!nonempty(r.evidence)||!nonempty(r.quality)) reasons.add('workload')
    if(!positive(t.frames)||t.frames!==r.intervals?.length||!r.intervals.every(v=>Number.isFinite(v)&&v>0)||
       !['p50','p95','p99','worst','stalls','budget'].every(k=>Number.isFinite(t[k])))
      reasons.add('timing samples')
    if(!m || m.policy!=='complete-tape-v1'||m.warmup!==15||!positive(m.cycles)||
       m.cycles*compileTape(r.recipe).flat().length!==t.frames||m.verifiedCycles!==m.cycles)
      reasons.add('timed route')
    if(r.errors?.length) reasons.add('run errors')
    for(const f of r.frames)
      if(!positive(f.image?.width)||!positive(f.image?.height)||
         !positive(f.drawable?.width)||!positive(f.drawable?.height)) reasons.add('dimensions')
  }
  for(const key of ['browser','softwareRequested','evidence','timingMeta'])
    if(!same(a[key],b[key])) reasons.add(key)
  if(a.timing.frames!==b.timing.frames||a.timing.budget!==b.timing.budget) reasons.add('cadence or sample count')
  if(!varyQuality&&a.quality!==b.quality) reasons.add('quality')
  a.frames.forEach((x,i)=>{
    const y=b.frames[i]
    if(x.backend!==y.backend||x.reason!==y.reason) reasons.add('backend or fallback')
    if(!varyQuality && x.quality!==y.quality) reasons.add('quality')
    if(x.image?.width!==y.image?.width||x.image?.height!==y.image?.height||!same(x.drawable,y.drawable))
      reasons.add('dimensions')
  })
  return [...reasons]
}

export function compare(a,b,{varyQuality=false}={}) {
  if(!a.frames?.length || !b.frames?.length || !a.recipe || !b.recipe ||
     JSON.stringify(a.recipe)!==JSON.stringify(b.recipe)) throw Error('unmatched route')
  const diff=[]
  for(let i=0;i<Math.max(a.frames.length,b.frames.length);i++) {
    const x=a.frames[i], y=b.frames[i]
    if(!x||!y||x.tick!==y.tick) throw Error('unmatched checkpoint')
    if(JSON.stringify(x.host)!==JSON.stringify(y.host)) diff.push({tick:x.tick,kind:'host'})
    if(x.image&&y.image) diff.push({tick:x.tick,kind:'image',meanDelta:y.image.mean-x.image.mean,
       contrastDelta:y.image.contrast-x.image.contrast})
  }
  const firstDivergence=diff.find(d=>d.kind==='host')?.tick??null
  const timingWithheld=timingReasons(a,b,varyQuality)
  if(firstDivergence!==null) timingWithheld.push('host divergence')
  return {firstDivergence,diff,timingWithheld,varyQuality,
    timingDelta:timingWithheld.length?null:Object.fromEntries(
      ['p50','p95','p99','worst','stalls'].map(k=>[k,b.timing[k]-a.timing[k]]))}
}
