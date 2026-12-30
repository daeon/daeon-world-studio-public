// Small synthetic worlds. One call advances one fixed tick. Nothing here samples a real site.
import {stream} from '../budgets.mjs'

export const ticks = 360
export const tickHz = 90
export const seeds = [5, 17, 31, 43, 59, 73, 89, 103]
export const variants = ['control','change','fault']
export const rates = [30,60,120]
const clamp = x => Math.min(1,Math.max(0,x))
const triangle = u => 1 - Math.abs(2*u-1)
const noise = (seed,i=0) => {
  let x = Math.imul(seed + 1, 2654435761) ^ Math.imul(i + 1, 2246822519)
  x = Math.imul(x ^ x>>>16, 0x7feb352d)
  return ((x ^ x>>>15)>>>0) / 4294967296
}

// Optical distance in the medium differs from draft clearance. Angles are underwater.
export function lake({seed,changed,broken}) {
  const cosine = changed ? 0.72 : 1
  const draft = 0.44 + noise(seed)*0.03
  const state = {depth:0, clearance:0, transmission:0, groundedTicks:0, shallowest:Infinity}
  return {
    step(t) {
      const depth = 1.1 - 0.74*triangle(t/ticks)
      const path = depth/cosine
      state.depth = depth
      state.transmission = Math.exp(-0.6*path)
      state.clearance = (broken ? path : depth)-draft
      if (state.clearance <= 0) state.groundedTicks++
      state.shallowest = Math.min(state.shallowest,state.clearance)
      return [state.clearance, state.transmission]
    },
    snapshot:()=>({...state, shallowest:Number.isFinite(state.shallowest)?state.shallowest:null}),
    measure:()=>({minClearance:state.shallowest, groundedTicks:state.groundedTicks,
      draft, endTransmission:state.transmission})
  }
}

// Static equilibrium reachability only. No retained puddles, pressure or finite fill rates.
export function connected(bed,level,source=0) {
  const wet = new Set(), todo = [source], width = bed[0].length
  while(todo.length) {
    const i = todo.pop(), y = Math.floor(i/width), x=i%width
    if (wet.has(i) || bed[y][x]>=level) continue
    wet.add(i)
    if(x) todo.push(i-1)
    if(x+1<width) todo.push(i+1)
    if(y) todo.push(i-width)
    if(y+1<bed.length) todo.push(i+width)
  }
  return wet
}

export function shoreline({seed,changed,broken}) {
  const sill = 0.45+0.2*noise(seed)
  const bed = [[0,0,2,0.24,0.24],[0,0,changed?2:sill,0.24,0.24],[0,0,2,0.24,0.24]]
  const state = {level:0, wet:[], innerTicks:0, openTicks:0}
  return {
    step(t) {
      state.level = 0.1+0.8*triangle(t/ticks)
      const wet = broken ? new Set(bed.flat().flatMap((z,i)=>z<state.level?[i]:[])) :
        connected(bed,state.level)
      state.wet=[...wet].sort((a,b)=>a-b)
      state.openTicks+=Number(wet.has(5))
      const inner = state.wet.filter(i=>i%5>2).length
      if(inner) state.innerTicks++
      return [inner, state.level]
    },
    snapshot:()=>state,
    measure:()=>({innerTicks:state.innerTicks, openTicks:state.openTicks, sill,
      finalPond:state.wet.filter(i=>i%5>2).length})
  }
}

// Each tick represents a stylized growth day. Conditions are illustrative.
export function forest({seed,changed,broken}) {
  const plots=Array.from({length:24},(_,i)=>({
    viable: i%4!==0, need: 40+Math.floor(40*noise(seed,i)), age:0
  }))
  const state = {plots,first:0, mature:0, unsuitable:0}
  return {
    step(t) {
      const traffic = !changed || t<=120
      const growing = (t%90)<70
      for (const p of plots) {
        if(traffic || !p.viable) p.age=0
        else if(broken) p.age=t
        else if(growing) p.age++
      }
      const adults=plots.filter(p=>p.age>=p.need)
      state.mature=adults.length
      state.unsuitable=adults.filter(p=>!p.viable).length
      if(!state.first && state.mature) state.first=t
      return [state.mature,plots.filter(p=>p.age>0 && p.age<p.need).length]
    },
    snapshot:()=>state,
    measure:()=>({firstMature:state.first, mature:state.mature, unsuitable:state.unsuitable,
      earliest:Math.min(...plots.filter(p=>p.viable).map(p=>p.need))})
  }
}

// Compare visible, equally informed travellers. Neighbour distance alone is ambiguous.
export function wildlife({seed,changed,broken}) {
  const pace=1.4+noise(seed)*0.4
  const state={adult:0, dependent:0, neighbour:0.12, waiting:false, waitTicks:0,
    resumes:0, peakGap:0}
  return {
    step(t) {
      const {adult,dependent,neighbour,waiting}=state
      const gap=adult-dependent
      const watched=broken ? Math.min(gap,Math.abs(adult-neighbour)) : gap
      state.waiting=changed && watched>(waiting?0.28:0.95)
      if(state.waiting) state.waitTicks++
      if(waiting && !state.waiting) state.resumes++
      state.adult+=(state.waiting?0:pace)/tickHz
      state.neighbour+=pace/tickHz
      if(t>100) state.dependent+=Math.min(pace*1.6/tickHz,Math.max(0,gap))
      const distance=state.adult-state.dependent
      state.peakGap=Math.max(state.peakGap,distance)
      return [distance,Number(state.waiting)]
    },
    snapshot:()=>state,
    measure:()=>({peakGap:state.peakGap,waitTicks:state.waitTicks,resumes:state.resumes,
      neighbour:state.neighbour,finalGap:state.adult-state.dependent})
  }
}

// Departure and return must preserve a completed transaction.
export function activity({seed,changed,broken}) {
  const handoff=90+Math.floor(25*noise(seed)), retry=handoff+100
  const state={holder:'seller',visible:true,hiddenTicks:0,events:[],pending:true}
  return {
    step(t) {
      if(changed && t===handoff+1) state.visible=false
      if(changed && t===retry) {
        state.visible=true
        if(broken) state.pending=true
      }
      if(!state.visible) state.hiddenTicks++
      if(state.pending && state.visible && t>=handoff) {
        state.events.push({tick:t,task:'order-12',prop:'parcel-8',to:'buyer'})
        state.pending=false
        state.holder='buyer'
      }
      return [state.events.length,Number(state.visible)]
    },
    snapshot:()=>state,
    measure:()=>({transfers:state.events.length,hiddenTicks:state.hiddenTicks,first:state.events[0]?.tick??-1,
      buyer:Number(state.holder==='buyer'),events:state.events})
  }
}

// Separate permanent exposure from temporary dampness. A replaced board starts clean.
export function aging({seed,changed,broken}) {
  const height=0.45+0.2*noise(seed)
  const state={id:1,stain:0,wet:0,old:0,protected:0}
  return {
    step(t) {
      const level=t<=180 ? triangle(t/180) : 0
      if(changed && t===225) {
        state.id++
        if(!broken) state.stain=0
        state.wet=0
      }
      const dose=level>height?1:0
      state.stain=clamp(state.stain+dose/110)
      state.old=clamp(state.old+dose/110)
      state.protected=clamp(state.protected+Number(level>1.1)/110)
      state.wet=dose || Math.max(0,state.wet-1/50)
      return [state.stain,state.wet]
    },
    snapshot:()=>state,
    measure:()=>({...state})
  }
}

// Look back while departing a low quay. The near marker is inland behind it.
// An unchanged second, taller marker provides a return bearing.
export function sight(eye, distance, barrier, setback, top) {
  return eye+(top-eye)*distance/(distance+setback) > barrier
}
export function discovery({seed,changed,broken}) {
  const wall=1.46+0.12*noise(seed), eye=changed?0.95:1.7
  const state={first:0, visible:0, high:0, eye, wall}
  return {
    step(t) {
      const d=t/30, h=broken?1.7:eye
      const visible=sight(h,d,wall,5,2.1)
      if(visible && !state.first) state.first=t
      state.visible+=Number(visible)
      const high=sight(h,d,wall,5,4.1)
      if(high) state.high++
      return [Number(visible),Number(high)]
    },
    snapshot:()=>state,
    measure:()=>({...state,margin:(135-state.first)/tickHz})
  }
}

// Fixed service ticks, synthetic byte budgets. The old completion arrives after a turn.
// Both revisions refer to the same site. The coarse opening remains usable throughout.
export function streaming({seed,changed,broken}) {
  const cache=stream({capacity:4096,upload:1024,near:10,far:22})
  const lag=24+Math.floor(20*noise(seed))
  const state={pending:[],published:0,staleTicks:0,refused:0,peak:0,ready:0,revision:1}
  return {
    step(t) {
      const away=changed && t>=8 && t<12
      const revision=changed && t>=12?2:1
      state.revision=revision
      if(away) state.published=0
      const plan=cache.plan(away?[]:[{id:'pier',revision,bytes:1024,distance:4}])
      state.peak=Math.max(state.peak,plan.reserved)
      for(const job of plan.jobs) state.pending.push({job,revision,due:t+(revision===1?lag:6)})
      for(const item of state.pending.filter(p=>p.due===t)) {
        const accepted=cache.complete(item.job)
        if(!accepted) state.refused++
        if(accepted || broken) state.published=item.revision
      }
      state.pending=state.pending.filter(p=>p.due>t)
      if(state.published===revision && !state.ready) state.ready=t
      const stale=state.published!==0 && state.published!==revision
      if(stale) state.staleTicks++
      return [state.published,revision]
    },
    snapshot:()=>state,
    measure:()=>({staleTicks:state.staleTicks,refused:state.refused,peakBytes:state.peak,
      readyTick:state.ready,finalRevision:state.published,pending:state.pending.length})
  }
}

export const models={lake,shoreline,forest,wildlife,activity,aging,discovery,streaming}
