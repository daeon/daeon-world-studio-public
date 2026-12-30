// Engine-neutral reference adapters. SI units, integer host ticks, immutable events.
// Choose one instance per contact source, timeline and consumer. No game dependencies.
const validInt = x => Number.isSafeInteger(x) && x >= 0
const finite = x => { if (!Number.isFinite(x)) throw Error('Non-finite measurement'); return x }
const vector = p => {
  if (!Array.isArray(p) || p.length !== 3) throw Error('Expected xyz metres')
  return Object.freeze(Array.from(p,finite))
}
export function incident({epoch, id, tick, expires, source, position, revision, kind, surface, magnitude, unit}) {
  if (![epoch,tick,expires,revision].every(validInt) || expires < tick ||
    ![id,source,kind,surface,unit].every(v=>typeof v==='string' && v.trim())) throw Error('Malformed incident')
  return Object.freeze({epoch,id,tick,expires,source,position:vector(position),revision,kind,surface,magnitude:finite(magnitude),unit})
}

// A contact interval is eligible only where support and material allow it.
// Pass the eligible fraction if the host knows the exact time of impact.
export function trail({cap=32}={}) {
  if(!validInt(cap)) throw Error('Invalid cap')
  let last, credit=0
  return {
    reset(){ last=undefined; credit=0 },
    sample({position, revision, supported, perMetre, fraction}) {
      const prior=last
      last=undefined
      const remainder=credit
      credit=0
      const now={p:vector(position), revision, supported}
      if(!validInt(revision)||typeof supported!=='boolean'||finite(perMetre)<0) throw Error('Invalid sample')
      const f = fraction ?? (prior?.supported && supported ? 1 : 0)
      if(finite(f)<0||f>1) throw Error('Invalid supported fraction')

      if(!prior || prior.revision!==revision || !perMetre || !f) {last=now;return 0}
      const length=Math.hypot(...now.p.map((x,i)=>x-prior.p[i]))
      credit=finite(remainder+length*f*perMetre)
      last=now
      const n=Math.floor(credit)
      credit-=n
      return Math.min(cap,n)
    }
  }
}

export function relative(position,listener) {
  const b=vector(listener)
  return vector(vector(position).map((x,i)=>x-b[i]))
}

// Admission includes pending starts. stop() must release the underlying handle.
// A play adapter returns {stop()} and invokes done on failure, stop or end.
export function voices({limit, play}) {
  if(!validInt(limit)||!limit||typeof play!=='function')throw Error('Invalid mixer')
  const active=new Map(), seen=new Map()
  let epoch=0, tick=0
  function advance(t) {
    if(!validInt(t)||t<tick)throw Error('Use seek before rewinding')
    tick=t
    for(const [id,expiry] of seen)if(expiry<tick)seen.delete(id)
  }
  function release(key) {
    const row=active.get(key)
    if(!row)return
    active.delete(key)
    row.handle?.stop()
  }
  function cancel(){
    const errors=[]
    for(const key of [...active.keys()])try{release(key)}catch(err){errors.push(err)}
    if(errors.length)throw new AggregateError(errors,'Playback cleanup failed')
  }
  return {
    get size(){return active.size},
    keys(){return [...active.keys()]},
    advance, cancel, release,
    seek(nextEpoch,at){
      if(!validInt(nextEpoch)||nextEpoch<=epoch||!validInt(at))throw Error('Expected fresh epoch')
      try{cancel()}finally{seen.clear();epoch=nextEpoch;tick=at}
    },
    offer(event,priority) {
      event=incident(event)
      finite(priority)
      if(event.epoch!==epoch||event.tick>tick||event.expires<tick||seen.has(event.id)||active.has(event.id))return false
      seen.set(event.id,event.expires)
      if(active.size>=limit){
        // Stable tie break by insertion order for ordered input.
        let loser
        for(const r of active.values()) if(!loser||r.priority<loser.priority)loser=r
        if(loser.priority>=priority)return false
        release(loser.id)
      }
      const slot={id:event.id,priority}
      active.set(event.id,slot)
      const done=()=>{if(active.get(event.id)===slot)active.delete(event.id)}
      try {
        slot.handle=play(event,done)
        if(typeof slot.handle?.stop!=='function')throw Error('Missing cancellation handle')
        return active.get(event.id)===slot
      } catch(err){done();throw err}
    }
  }
}

// Queue only loaded, unlocked Howls. Keep blocked events outside Howler until revalidated.
export function howlerPlayback(select) {
  return (event,done)=>{
    const {howl,sprite,position,loop=false}=select(event)
    if(howl.state()!=='loaded')throw Error('Check sample readiness before admission')
    const xyz=position && vector(position)
    const id=howl.play(sprite)
    if(!Number.isInteger(id))throw Error('Playback unavailable')
    const names=loop?['stop','playerror']:['end','stop','playerror']
    let closed=false
    function finish(){
      if(closed)return
      closed=true
      for(const name of names)howl.off(name,finish,id)
      done()
    }
    try{
      for(const name of names)howl.once(name,finish,id)
      howl.loop(loop,id)
      if(xyz)howl.pos(...xyz,id)
    }catch(err){finish();howl.stop(id);throw err}
    return {stop(){if(!closed){finish();howl.stop(id)}}}
  }
}

// Merge only independent operations. This conservative planner emits groups,
// not a full renderer. Validate actual attributes and depth conventions at runtime.
export function planPasses(effects) {
  const out=[], known=new Set()
  for(const e of effects){
    if(!e.name||known.has(e.name))throw Error('Duplicate or missing effect name')
    if(e.input && !known.has(e.input))throw Error('Missing prior input')
    let group=out.at(-1)
    if(!group || group.some(x=>x.name===e.input ||
      (x.convolution && (e.convolution||e.uv)) || (x.uv && e.convolution))){
      group=[];out.push(group)
    }
    group.push(e);known.add(e.name)
  }
  return out.map(g=>g.map(e=>e.name))
}

export function cloudGaps(layers) {
  let top=-Infinity
  const result=[]
  for(const [a,b] of layers.map(([a,b])=>[finite(a),finite(b)]).sort((a,b)=>a[0]-b[0])){
    if(b<a)throw Error('Layer top below base')
    if(a===b)continue
    if(top!==-Infinity&&a>top)result.push([top,a])
    top=Math.max(top,b)
  }
  return result
}

// Selective history invalidation. Respect a cut even if it coincides with a frame shift.
export function changes(before,after) {
  const seek=before.epoch!==after.epoch, shift=before.revision!==after.revision
  return {history:seek||shift||before.cut!==after.cut||before.size!==after.size,
    endpoints:seek||shift, voices:seek}
}

// Read after the controller update. An invalid handle/measurement does not create contact.
export function wheelSample(vehicle,index) {
  if(!validInt(index)||!vehicle.wheelIsInContact(index))return null
  const p=vehicle.wheelContactPoint(index), load=vehicle.wheelSuspensionForce(index)
  const forward=vehicle.wheelForwardImpulse(index), side=vehicle.wheelSideImpulse(index)
  if(!p||![p.x,p.y,p.z,load,forward,side].every(Number.isFinite)||load<=0)return null
  return Object.freeze({position:vector([p.x,p.y,p.z]),loadN:load,forwardNs:forward,sideNs:side})
}

// Assumes exclusive ownership of these three overlay bindings during the shot.
export function linkClouds(clouds,aerial){
  const fields={atmosphereOverlay:'overlay',atmosphereShadow:'shadow',atmosphereShadowLength:'shadowLength'}
  const previous=Object.fromEntries(Object.values(fields).map(k=>[k,aerial[k]]))
  const sync=()=>{for(const [from,to] of Object.entries(fields))aerial[to]=clouds[from]}
  clouds.events.addEventListener('change',sync)
  sync()
  let active=true
  return ()=>{
    if(!active)return
    active=false
    clouds.events.removeEventListener('change',sync)
    Object.assign(aerial,previous)
  }
}

// Caller owns the scene, batch renderer, system lifetimes and opaque depth copy.
// Pass an existing THREE.Object3D parent. Keep allocation and prewarm outside the hot loop.
export function attachParticles(batch,parent,system){
  const emitter=system.emitter
  if(emitter.parent)throw Error('Expected an unparented emitter')
  parent.add(emitter)
  try{batch.addSystem(system)}catch(err){parent.remove(emitter);throw err}
  let active=true
  return ()=>{if(active){active=false;batch.deleteSystem(system);parent.remove(emitter)}}
}

// Pass pmndrs EffectPass as a constructor. Declare dependencies in actual consumption order.
// The returned passes belong to the caller. Register with its composer and dispose on exit.
export function effectPasses(EffectPass,camera,descriptors){
  const objects=new Map(descriptors.map(d=>[d.name,d.effect]))
  if(descriptors.some(d=>!d.effect))throw Error('Missing effect')
  return planPasses(descriptors).map(group=>new EffectPass(camera,...group.map(name=>objects.get(name))))
}
