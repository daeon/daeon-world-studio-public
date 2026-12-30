// Run with Node 22+. Each healthy case has a rival that must fail for a named reason.
import assert from 'node:assert/strict'
import {detail,stream,crowd,governor,timings} from './budgets.mjs'
import {inspect,consistency,atmosphere,compare,imageStats,pipeline} from './observations.mjs'
import {writeFile} from 'node:fs/promises'

const output={name:'display',output:true,reads:['lit']}
const light={name:'light',writes:['lit','depth']}
const base={build:'fixture',backend:'webgpu',quality:'high',host:{events:[]},tick:1,objects:[],graph:{passes:[light,output]}}
const route=(tick,events=[])=>({...base,tick,host:{events}})
const results=[]
function check(name,reason,experiment) {
  const control=experiment(false), fault=experiment(true)
  assert.deepEqual(control,[],name+' control')
  assert(fault.includes(reason),name+' missed '+reason)
  results.push({name,control,fault})
}

check('ridge flyover','crest',bad=>{
  const view={height:720,fov:Math.PI/2,limit:2}
  const ridge={...view,deviation:2,depth:400,silhouette:true}
  const flat={...view,deviation:.001,depth:5}
  const pick=p=>bad?p.depth<100:detail(p).fine
  assert(detail({...flat,contact:true}).fine)
  assert(detail({...ridge,silhouette:false,fine:true}).fine)
  return !pick(ridge)||pick(flat)?['crest']:[]
})
check('district return','stale page',bad=>{
  const s=stream({capacity:12,upload:3,near:10,far:14,horizon:.5})
  const lot=(distance,closing=0,revision=1)=>({id:'lot',distance,closing,bytes:6,revision})
  const cold=s.plan([lot(16,14)])
  const old=cold.jobs[0]
  assert.equal(cold.issued,3)
  assert.equal(s.plan([lot(12)]).reserved,6)
  assert.deepEqual(s.plan([lot(15)]).evicted,[old.token])
  const fresh=s.plan([lot(8,0,2)]).jobs[0]
  assert(!s.complete(old))
  assert(s.complete(fresh))
  assert(!s.complete(fresh))
  const retry=s.plan([lot(9,0,2)]).jobs[0]
  assert(s.complete(retry,false))
  const next=s.plan([lot(9,0,2)]).jobs[0]
  assert(!s.complete(retry));assert(s.complete(next))
  assert.deepEqual(s.plan([lot(12,0,2)]).ready,['lot'])
  for(let i=0;i<40;i++) {
    const trace=s.plan([lot(6),{...lot(4),id:'new'+i},{...lot(7),id:'extra'}])
    assert(trace.reserved<=12 && trace.issued<=3 && trace.fallback.includes('extra'))
    trace.jobs.forEach(j=>s.complete(j))
  }
  const published=bad?old.token:next.token
  return published!==next.token?['stale page']:[]
})
const keys=[{time:0,wind:6,rain:0,cover:.1},{time:2,wind:-6,rain:10,cover:1},{time:4,wind:-6,rain:0,cover:.8}]
check('storm and shelter','hard-sun',bad=>{
  const peak=atmosphere(keys,2)
  assert.equal(peak.drift,0)
  assert.equal(atmosphere(keys,2,{sheltered:true}).water,0)
  assert(atmosphere(keys,4).water>peak.water)
  assert.deepEqual(consistency({...peak,cover:.2,shower:true}),[])
  assert(consistency({...peak,sheltered:true,localRain:1}).includes('shelter'))
  return consistency({...peak,direct:bad?1:peak.direct})
})
check('doorway exposure','clipping',bad=>{
  const patch=bad?[255,255,255,255,255,255,255,255]:[10,20,30,255,205,190,150,255]
  return inspect({...base,image:imageStats(patch)}).flags
})
check('crowd stress','lost-cue:runner',bad=>{
  const update=crowd({maxUpdates:3,farStride:4,bytesPerPose:64,paletteBytes:128})
  const actors=Array.from({length:35},(_,i)=>({id:'a'+i,critical:i===34}))
  const seen=new Set()
  for(let t=0;t<25;t++){
    const r=update(actors.reverse(),t,(a,t)=>a.id+'@'+t)
    assert.equal(r.palette,'cpu');assert(r.updates<=3)
    for(const p of r.poses) if(p.pose) seen.add(p.id)
    assert.equal(r.poses.find(p=>p.id==='a34').at,t)
    assert.equal(update(actors,t,(a,t)=>t).poses.find(p=>p.id==='a34').at,t)
  }
  assert.equal(seen.size,35)
  return inspect({...base,objects:[{id:'runner',critical:true,visible:!bad}]}).errors
})
check('quality switch','history:taa',bad=>{
  const taa={name:'taa',temporal:true,reads:['lit','depth'],writes:['filtered']}
  return pipeline({passes:[light,taa,{...output,reads:['filtered']}],history:true,cut:true,reset:!bad})
})
check('ground contact','float:foot',bad=>{
  const obj={id:'foot',surface:3,foot:bad?3.13:3,supported:true}
  assert.deepEqual(inspect({...base,objects:[{...obj,supported:false}]}).errors,[])
  assert.deepEqual(inspect({...base,objects:[{...obj,foot:2.8}]}).errors,['sink:foot'])
  return inspect({...base,objects:[obj]}).errors
})
check('camera obstruction','obstruction',bad=>inspect({...base,cameraBlocked:bad}).errors)
check('sustained pressure','lost stalls',bad=>{
  for(const cause of ['pixels','shadows','poses','residency','uploads']){
    const g=governor()
    for(let i=0;i<120;i++) g.frame(25,{cause})
    assert.equal(g.levels[cause],1)
    for(let i=0;i<300;i++) g.frame(16.7,{workMs:9})
    assert.equal(g.levels[cause],0)
  }
  const g=governor(), samples=[]
  for(let i=1;i<=180;i++) {
    const dt=i%60===0?300:16.67
    g.frame(dt,{cause:'uploads',hidden:bad && dt>250})
    samples.push(dt)
  }
  assert.equal(timings(samples).stalls,3)
  return g.levels.uploads===0?['lost stalls']:[]
})
check('deterministic replay','extra event',bad=>{
  const control={recipe:{seed:32},frames:[route(0),route(1,['step']),route(2)]}
  const test=structuredClone(control)
  if(bad) test.frames[1].host.events.push('step')
  const c=compare(control,test)
  assert.throws(()=>compare(control,{...test,recipe:{seed:33}}))
  return c.firstDivergence===1?['extra event']:[]
})
check('audio propagation','arrival',bad=>consistency({...atmosphere(keys,2),
  thunder:{strike:10,metres:686,heard:bad?10:12}}))
check('surface memory','instant-dry',bad=>{
  const before=atmosphere(keys,2), after=atmosphere(keys,5)
  return consistency({...after,priorWater:before.water,water:bad?0:after.water})
})
check('pass compatibility','missing:display:lit',bad=>pipeline({passes:bad?[output]:[light,output]}))
check('budget attribution','wrong lane',bad=>{
  const g=governor({window:10})
  const tick=(cause,ms=23)=>Array.from({length:10},()=>g.frame(ms,{cause})).at(-1)
  assert.equal(tick(null).action,'profile')
  assert.equal(tick('poses').action,'hold')
  assert.equal(tick('poses').action,'reduce')
  assert.equal(g.levels.pixels,0)
  return g.levels[bad?'pixels':'poses']!==1?['wrong lane']:[]
})

assert.throws(()=>timings([]))
assert.throws(()=>timings([NaN]))
assert.throws(()=>atmosphere(keys,-1))
assert.throws(()=>stream({capacity:1,upload:2,near:8,far:7}))
assert.throws(()=>detail({deviation:1,height:90,fov:0,depth:1}))
assert(inspect({}).errors.includes('schema'))
assert(pipeline({passes:[light,{...output,needs:['hdr'],compute:true,singleSample:true}],backend:'canvas',samples:4}).length===3)
assert(pipeline({passes:[{...light,excludes:['display']},output]}).includes('conflict:light:display'))
const report={evidence:'offline fixtures',controls:results.length,detected:results.length,results}
if(process.argv[2]) await writeFile(process.argv[2],JSON.stringify(report,null,2),{flag:'wx'})
console.log(JSON.stringify(report))
