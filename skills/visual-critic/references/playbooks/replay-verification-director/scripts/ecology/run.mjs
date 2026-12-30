import assert from 'node:assert/strict'
import {ecosystem,visible} from './ecology.mjs'
import {arrival} from './arrival.mjs'
const flat=()=>3000, ridge=x=>Math.abs(x-15)<3?3020:3000
const make=(h=flat,seed=73)=>{
 const e=ecosystem(h,[{x:0,s:-108,yaw:0}],seed)
 e.patches.splice(1)
 return e
}
const bird={x:0,s:0,y:3004,agl:4,tuck:1,yaw:0}
const run=(e,f,n=1,hunt=true,storm=0,tour=false)=>{
 let spent
 for(let i=0;i<n;i++)spent=e.step(f,{storm},hunt,tour)
 return spent
}
const tests={
 'pursuit and escape'(){
  const e=make()
  run(e,bird,2)
  assert.equal(e.catches,1)
  run(e,{...bird,x:800},15);run(e,bird,15);assert.equal(e.catches,1)
  run(e,bird,3601);assert.equal(e.catches,2)
  const quiet=make();run(quiet,bird,60,false);assert.equal(quiet.catches,0)
 },
 'sight and cover'(){
  const f={...bird,x:30},a=make(),b=make(ridge)
  run(a,f,16);run(b,f,16)
  assert(a.focus&&!b.focus);assert(a.patches[0].fear>b.patches[0].fear)
  assert(!visible(ridge,bird,f))
 },
 'eye height'(){
  const h=x=>Math.abs(x-15)<3?3000.85:3000
  const views=[.08,1.7,60].map(y=>visible(h,{...bird,y:3000+y},{...bird,x:30,y:3000.4}))
  assert.deepEqual(views,[false,true,true])
 },
 'alarm relay'(){
  const e=make(),p=e.patches[0],f={...bird,x:-18,s:-36}
  p.flock[3].x+=50
  run(e,f,2);assert(p.flock[0].up&&!p.flock[1].up)
  run(e,f,30);assert(p.flock[2].up&&!p.flock[4].up)
 },
 'vegetation recovery'(){
  const e=make();run(e,bird,1,false);assert.equal(e.patches[0].bend,1)
  run(e,{...bird,agl:18,y:3018},90,false);assert.equal(e.patches[0].bend,0)
 },
 'warning and relief'(){
  const e=make(),f={...bird,y:3070,agl:70}
  run(e,f,90);assert.equal(e.patches[0].mode,'warn')
  run(e,f,600);assert.equal(e.events.filter(a=>a.type==='warning').length,1)
  assert(e.events.some(a=>a.type==='close'))
  const dodge=make();run(dodge,f,130);run(dodge,{...f,x:290},300)
  assert(!dodge.events.some(a=>a.type==='close'))
 },
 'directional sound'(){
  const a=arrival({...bird,x:30},bird,flat),b=arrival({...bird,x:-30},bird,flat)
  assert(a.pan>0&&a.pan===-b.pan);assert.equal(a.delay,30/330)
  assert(arrival({...bird,x:30},bird,ridge).gain<a.gain)
 },
 'storm and survival'(){
  const e=make(),f={...bird,y:3070,agl:70}
  run(e,f,60,true,1);assert(!e.events.length&&e.energy<99.2)
  const x=e.energy
  run(e,{...f,rush:true},60);run(e,f,60,true,0,true);assert.equal(e.energy,x)
  e.energy=.001;assert(run(e,f))
 }
}
for(const [name,test] of Object.entries(tests)){test();console.log('PASS',name)}
function replay(group,seed,fault=false){
 const e=make(flat,seed),out=[]
 for(let frame=0;frame<720;frame+=group){
  for(let j=0;j<group;j++){
   const i=frame+j
   run(e,{...bird,x:i/4-80,y:i<260?3070:3004,agl:i<260?70:4})
   if(fault&&i===321)e.energy-=1
   if(i%12===0)out.push([i,e.catches,e.energy,e.patches[0].fear,e.patches[0].mode,e.patches[0].flock.map(m=>m.up)])
  }
 }
 return [out,e.events]
}
for(let k=1;k<=8;k++){
 const ref=replay(1,k)
 for(const g of [2,3,4,6])assert.deepEqual(replay(g,k),ref)
 assert.notDeepEqual(replay(3,k,true),ref)
}
console.log('PASS 8 seeds × 5 tick groupings, all 8 injected energy errors detected')
