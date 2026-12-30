import {sweep,report,summarize} from './simulation-lab.mjs'
import assert from 'node:assert/strict'
// Deliberately faulty presentation writer to make sure the detector can fail.
function adapter({variant,start,button}){
 let position=0,grip=start
 return {step(t,dt){position+=dt*grip*(t<button?1:0);grip+=dt*.01},
  present(){if(variant==='invalid')grip+=.001},
  snapshot:()=>[position,grip],measure:()=>({position,grip})}
}
const cases=[]
for(let i=0;i<200;i++)for(const variant of ['fixed','invalid'])cases.push({variant,trial:i,start:1+(i%10)/10,button:10+i%100})
const rows=sweep(adapter,cases)
const result=summarize(rows)
assert.equal(result.fixed.diverged,0);assert.equal(result.invalid.diverged,400)
console.log(result)
report('example','Clock sensitivity',rows,'Synthetic example with an intentionally incorrect writer. The first schedule is the reference for each case.')
