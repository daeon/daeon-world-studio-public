import {sweep,report} from './simulation-lab.mjs'
import {detail} from './budgets.mjs'
import {drift,passes,reuse,coverage,pathFor,review,trial,qualify,firstLoss} from './render-policy.mjs'
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'

const frame={view:'eye',epoch:1,width:720,height:400,projection:'perspective',depth:4,previousDepth:4,reactive:false,cut:false}
const hidden={eye:false,occluded:true,valid:true,shadow:true,mirror:true,bounce:false}
const phases=Array.from({length:64},(_,i)=>(i+.5)/64)
const samples=(x,w,fault)=>[-1,0,1,2].reduce((sum,i)=>sum+(fault?Number(Math.abs(x-i)<w/2):coverage(x-i,w)),0)
const series=(n,value)=>Array.from({length:n},()=>value)
const pair=(name,unit,limit,measure)=>({name,unit,limit,measure})
// Each probe measures a residual. The oracle is separate from the injected implementation.
export const probes=[
 pair('Razor Ridge','px',2,bad=>{
   const view={height:900,depth:120,deviation:.32,fov:.6}
   const selection=detail({...view,fov:bad?1.6:view.fov})
   return detail(view).error*(selection.fine?.25:1)
 }),
 pair('Lantern Field','energy error',1e-6,bad=>Math.max(...phases.map(x=>Math.abs(samples(x,.25,bad)-.25)))),
 pair('Rooftop Reveal','missing contributions',0,bad=>{
   const v={...hidden,eye:true,valid:false}
   const out=passes({...v,valid:bad})
   return Number(!out.eye)+Number(!out.shadow)
 }),
 pair('Solar Sweep','px',1,bad=>{
   const delta=drift(6,.18,.19,5)
   const refresh=bad?(.19-.18)>.02:delta>1
   return refresh?0:delta
 }),
 pair('Whiteout','lost contrast',.02,bad=>{
   const y=[.8,.95].map(x=>Math.min(1,x*(bad?1.5:1)))
   const at=firstLoss({depth:true,albedo:true,light:true,history:true,display:y[1]>y[0]})
   return at==='display'?.15-(y[1]-y[0]):0
 }),
 pair('Glass River','missing reflection',0,bad=>{
   const v=passes(hidden)
   return Number(!(bad?v.eye:v.mirror))
 }),
 pair('Rapid Banking','luminance error',.01,bad=>{
   const valid=reuse(frame,{...frame,previousDepth:bad?4:18},.1)
   return Math.abs((valid?.9*.2+.1*.8:.8)-.8)
 }),
 pair('Warp Exit','stale weight',0,bad=>Number(reuse(frame,{...frame,epoch:bad?1:2},.1))*.9),
 pair('Thermal Descent','unaddressed windows',0,bad=>{
   const trace=series(120,16).concat(series(180,25)).map(dt=>({dt,cause:bad&&dt<=25?null:'pixels'}))
   return Number(!review(trace).actions.some(a=>a.action==='reduce'))
 }),
 pair('Crowded Bazaar','wasted ms',0,bad=>{
   const before=series(60,28),after=series(60,27.9)
   const action=trial(before,after,{hostSame:true,cuesIntact:true})
   return bad||action==='retain'?after[0]-1000/60:0
 }),
 pair('Memory Squeeze','excess MiB',0,bad=>{
   const active=pathFor(192,bad?256:48,24).active
   return Math.max(0,(active==='enhanced'?192:24)-48)
 }),
 pair('Twilight Alley','leaked irradiance',.02,bad=>{
   const weights=[.4,.6],incoming=[.1,.9],visible=[true,false]
   const w=weights.map((x,i)=>visible[i]||bad?x:0)
   return Math.abs(w.reduce((s,x,i)=>s+x*incoming[i],0)/(w[0]+w[1])-.1)
 }),
 pair('Thin Wire','missing phases',0,bad=>phases.filter(x=>samples(x,.16,bad)===0).length),
 pair('Camera Cut','stale views',0,bad=>Number(reuse(frame,{...frame,view:bad?'eye':'monitor'},.1))+Number(reuse(frame,{...frame,cut:!bad},.1))),
 pair('Broken Adapter','missing explanation',0,bad=>{
   const actual=pathFor(128,8,16)
   const presented=bad?{active:'enhanced'}:actual
   return Number(presented.active!==actual.active||!presented.reason)
 }),
 pair('Reference Disagreement','false approvals',0,bad=>{
   const errors=[.02,.08]
   const status=qualify({hostSame:true,cuesIntact:true,baselineMs:20,candidateMs:14,errors:bad?[errors[0],errors[0]]:errors,limit:.05})
   return Number(status==='eligible')
 })
]
function adapter({name,variant}){
  const probe=probes.find(x=>x.name===name)
  let tick=0,position=0,events=0
  return {
    step(){position+=1+(tick%3);if(++tick%30===0)events++},
    snapshot:()=>({tick,position,events}),
    present(){if(variant==='host-write')position++},
    measure(){
      const residual=probe.measure(variant==='fault')
      assert.ok(Number.isFinite(residual)&&residual>=0)
      return {residual,limit:probe.limit,rejected:Number(residual>probe.limit)}
    }
  }
}
export function run(){
  const cases=probes.flatMap(({name,unit})=>['control','fault'].map(variant=>({name,unit,variant})))
  cases.push({name:'Razor Ridge',unit:'px',variant:'host-write'})
  const rows=sweep(adapter,cases,{tickHz:120,ticks:240,interval:12},[30,60,90,120])
  for(const r of rows){
    if(r.c.variant==='host-write'){
      if(r.hz!==30)assert.notEqual(r.firstMismatch,null)
      continue
    }
    assert.equal(r.metrics.rejected,Number(r.c.variant==='fault'),r.c.name)
    assert.equal(r.firstMismatch,null)
    assert.equal(r.final,rows[0].final)
    assert.deepEqual(r.trace,rows[0].trace)
    assert.deepEqual(r.metricChanges,[])
  }
  return rows
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
  const [, ,prefix,file]=process.argv
  if(prefix==='--trace'){
    const {frames,options}=JSON.parse(readFileSync(file,'utf8'))
    console.log(JSON.stringify(review(frames,options),null,2))
  }else{
    const rows=run()
    if(prefix)report(prefix,'Rendering under motion',rows,'Synthetic residuals, lower is better. Filter by name before comparing units. Fault rows must exceed the limit. Host-write intentionally corrupts the timeline. No GPU timings.')
    console.log(JSON.stringify({pairs:probes.length,records:rows.length,rejected:rows.filter(r=>r.metrics.rejected).length,hostDivergences:rows.filter(r=>r.firstMismatch!==null).length}))
  }
}
