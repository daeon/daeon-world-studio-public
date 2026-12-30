// Pure observers. Host-supplied measurements and thresholds, no device inference.
import {timings,governor} from './budgets.mjs'
const finite=x=>{if(!Number.isFinite(x))throw RangeError('finite value required');return x}
const positive=x=>{if(finite(x)<=0)throw RangeError('positive value required');return x}
export function passes({eye,occluded,valid,shadow,mirror,bounce}){
  if(![eye,occluded,valid,shadow,mirror,bounce].every(x=>typeof x==='boolean'))throw TypeError('incomplete visibility')
  return {eye:eye&&!(valid&&occluded),shadow,mirror,bounce}
}
export function reuse(old,now,epsilon){
  if(!old||!now||now.cut!==false||now.reactive!==false)return false
  const keys=['view','epoch','width','height','projection']
  return keys.every(k=>now[k]!=null&&now[k]===old[k]) &&
    Number.isFinite(old.depth)&&Number.isFinite(now.previousDepth)&&
    old.depth>0&&now.previousDepth>0&&Math.abs(now.previousDepth-old.depth)<=positive(epsilon)
}
// Screen displacement on a level receiver. Reject grazing projections.
export function drift(height,from,to,pxPerUnit){
  for(const a of [from,to])if(positive(a)>Math.PI/2)throw RangeError('solar elevation in radians')
  return positive(height)*positive(pxPerUnit)*Math.abs(1/Math.tan(from)-1/Math.tan(to))
}
// Integrate the overlap with a pixel cell, before tone mapping.
export function coverage(offset,width){
  const r=positive(width)/2,d=Math.abs(finite(offset))
  return Math.max(0,Math.min(.5,d+r)-Math.max(-.5,d-r))
}
export function pathFor(required,available,base){
  for(const n of [required,available,base])if(!Number.isSafeInteger(n)||n<0)throw RangeError('bytes')
  if(required<base)throw RangeError('inverted budgets')
  if(available<base)return {active:'unavailable',reason:'base allocation refused'}
  return available<required?{active:'base',reason:'optional memory'}:{active:'enhanced',reason:'fits'}
}
export function qualify({hostSame,cuesIntact,baselineMs,candidateMs,errors,limit}){
  if(hostSame!==true||cuesIntact!==true)return 'reject'
  if(!Array.isArray(errors)||errors.length<2)return 'unresolved'
  positive(limit)
  const ok=Array.from(errors,e=>{if(finite(e)<0)throw RangeError('negative error');return e<=limit})
  if(ok.some(Boolean)&&!ok.every(Boolean))return 'disputed'
  return ok.every(Boolean)&&positive(candidateMs)<positive(baselineMs)?'eligible':'retain'
}
// Frame trace includes presented intervals. Hidden spans must be labelled explicitly.
export function review(frames,{hz=60,window=60,fixed=false}={}){
  if(!Array.isArray(frames))throw TypeError('array required')
  const g=governor({hz,window,fixed}),actions=[],visible=[]
  frames.forEach(({dt,hidden=false,cause=null,workMs=null},i)=>{
    if(typeof hidden!=='boolean')throw TypeError('invalid hidden flag')
    positive(dt)
    if(!hidden)visible.push(dt)
    const change=g.frame(dt,{hidden,cause,workMs})
    if(change)actions.push({frame:i+1,...change})
  })
  return {stats:timings(visible,hz),excluded:g.excluded,actions}
}
// Evaluate one matched intervention before committing another reduction.
export function trial(before,after,{hostSame,cuesIntact,minGain=.05}={}){
  if(hostSame!==true||cuesIntact!==true)return 'rollback'
  if(finite(minGain)<=0||minGain>=1)throw RangeError('relative gain')
  if(before.length!==after.length||before.length<5)return 'inconclusive'
  const a=timings(before),b=timings(after)
  if(b.p99>a.p99||b.worst>a.worst)return 'rollback'
  return b.p95<=a.p95*(1-minGain)?'retain':'rollback'
}
export function firstLoss(layers){
  for(const key of ['depth','albedo','light','history','display']){
    if(typeof layers[key]!=='boolean')return 'unknown'
    if(!layers[key])return key
  }
  return 'none'
}
