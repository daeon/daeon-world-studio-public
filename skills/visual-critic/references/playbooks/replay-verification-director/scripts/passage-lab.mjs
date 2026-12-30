// Offline controls. Compare each channel with an independent observable.
import assert from 'node:assert/strict'
import {sweep,report} from './simulation-lab.mjs'
import {pathToFileURL} from 'node:url'
export const trials=['The Flyby','The Wake','Into the Cloud','The Observer','The Sand Curtain','The Time Machine']
export function experiment({trial,variant}){
 const fault=variant==='fault',state={clock:0,x:0,onset:-1,centre:0,direct:1,roll:0,peak:0,z:0,v:4,walk:0}
 let error=0,expired=false
 const check=e=>error=Math.max(error,Math.abs(e))
 return {
  step(i,dt){
   const t=state.clock=(i+1)*dt
   state.x+=dt*(t<1?12:96)
   switch(trial){
    case trials[0]:{
     // Closing listener at 30 m/s and a single emission 360 m away.
     if(state.onset<0&&(fault||330*t>=360-30*t))state.onset=t
     if(state.onset>=0)check(state.onset-1)
     break}
    case trials[1]:{
     if(t>=1.6){expired=true;state.centre=0;break}
     state.centre+=dt*(fault?12:2)
     check(state.centre-2*t)
     break}
    case trials[2]:{
     const density=Math.max(0,1-Math.abs(t-1)*2)
     state.direct=1
     for(let j=0;j<8;j++)state.direct*=Math.exp(-(fault?0:density)*.2)
     check(state.direct-Math.exp(-1.6*density))
     break}
    case trials[3]:{
     const bank=t<.5?0:t<1?.8:t<1.5?-.8:0
     const before=state.roll
     state.roll+=(bank*.08-before)*(fault?1:1-Math.exp(-9*dt))
     state.peak=Math.max(state.peak,Math.abs(state.roll-before)/dt)
     check(Math.max(0,state.peak-1.25))
     break}
    case trials[4]:{
     // Integrated reference versus direct evaluation at each query age.
     state.z+=state.v*dt-4.905*dt*dt;state.v-=9.81*dt
     const age=fault?Math.floor(t*30)/30:t
     check(Math.max(0,state.z)-Math.max(0,4*age-4.905*age*age))
     break}
    case trials[5]:
     state.walk+=dt*(fault&&t>=1?8:1)
     check(state.walk-t)
     break
    default:throw Error(trial)
   }
  },
  snapshot:()=>({...state,error,expired}),
  measure(){
   if(trial===trials[0]&&state.onset<0)check(2)
   if(trial===trials[1]&&!expired)check(2)
   if(trial===trials[3]&&(!state.peak||Math.abs(state.roll)>.003))check(2)
   return {maxError:error,detected:Number(error>1e-6),onsetSeconds:state.onset,peakRadiansPerSecond:state.peak}
  }
 }
}
export function verify(){
 const cases=trials.flatMap(trial=>['reference','fault'].map(variant=>({trial,variant})))
 const rows=sweep(experiment,cases,{tickHz:90,ticks:180,interval:9})
 for(const row of rows){
  assert.equal(row.firstMismatch,null)
  assert.equal(row.metrics.detected,Number(row.c.variant==='fault'),row.c.trial)
 }
 return rows
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const rows=verify()
 if(process.argv[2])report(process.argv[2],'Passage experiments',rows,'Filter by one trial before comparing errors. Faults reproduce consistently. Batch times exclude rendering.')
 console.table(rows.filter(r=>r.hz===60).map(r=>({...r.c,error:r.metrics.maxError})))
 console.log('PASS',rows.length,'runs with matched replay checkpoints')
}
