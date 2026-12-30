// Run with node field-lab.mjs [report-prefix]. Node 22+. No external dependencies.
import assert from 'node:assert/strict'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {incident,trail,voices,howlerPlayback,relative,planPasses,cloudGaps,changes,wheelSample,linkClouds,attachParticles,effectPasses} from './field-adapters.mjs'
import {inspect} from './check-stack.mjs'
import {sweep,report} from './simulation-lab.mjs'

const hit=(id,tick=0,epoch=0)=>incident({id,epoch,tick,expires:tick+3,source:'axle',position:[1,0,0],
  revision:0,kind:'touchdown',surface:'sand',magnitude:4,unit:'m/s'})
const push=(t,x,revision=0,supported=true,perMetre=2)=>t.sample({position:[x,0,0],revision,supported,perMetre})
const layerSet=[[0,4],[2,5],[8,10],[11,12]]
const effects=[{name:'a',convolution:true},{name:'b',convolution:true},{name:'c',uv:true},{name:'d',input:'c'}]
const shot={epoch:0,revision:0,cut:0,size:1}
const dummy=()=>({stop(){}})
function tests(){
  const checks=[]
  // Inject a specific plausible fault into each scenario. An insensitive oracle is a failure.
  function pair(name,run,accept){
    const clean=run(false),fault=run(true)
    assert.equal(accept(clean),true,'control failed '+name)
    assert.equal(accept(fault),false,'missed fault '+name)
    checks.push({name,clean,fault})
  }
  pair('stationary rebase',bad=>{
    const t=trail({cap:4096});push(t,0)
    return push(t,1000,bad?0:1)
  },n=>n===0)
  pair('airborne gap',bad=>{
    const t=trail({cap:4096});push(t,0)
    const n=push(t,50,0,bad)
    return n+push(t,50,0,true)
  },n=>n===0)
  pair('zero rate then stop',bad=>{
    const t=trail({cap:4096});push(t,0)
    if(!bad)push(t,50,0,true,0)
    return push(t,50)
  },n=>n===0)
  pair('touching and overlapping decks',bad=>cloudGaps(bad?layerSet.filter((_,i)=>i!==1):layerSet),
    a=>JSON.stringify(a)==='[[5,8],[10,11]]')
  assert.deepEqual(cloudGaps([[2,3],[0,2],[3,4],[4,5]]),[])
  pair('pass dependencies',bad=>planPasses(bad?effects.map(e=>({name:e.name})):effects),a=>a.length===4)
  assert.deepEqual(planPasses([{name:'tint'},{name:'vignette'}]),[['tint','vignette']])
  assert.throws(()=>planPasses([{name:'x',input:'later'}]))
  pair('current opaque depth',bad=>{
    let depth=1,seen
    for(const action of bad?['particles','copy']:['copy','particles']){
      if(action==='copy')depth=2
      else seen=depth
    }
    return seen
  },x=>x===2)
  pair('motion history',bad=>changes(shot,{...shot,cut:bad?0:1}),v=>v.history&&!v.endpoints&&!v.voices)
  assert.deepEqual(changes(shot,{...shot,revision:1}),{history:true,endpoints:true,voices:false})
  assert.equal(changes(shot,{...shot,epoch:1}).voices,true)
  pair('HDR shoulder',bad=>[1,4].map(r=>{const x=bad?Math.min(1,r):r;return x/(1+x)}),a=>a[1]>a[0])
  pair('listener rebase',bad=>relative([1002,0,0],[bad?0:1000,0,0]),a=>a[0]===2)
  pair('voice pressure',bad=>{
    const v=voices({limit:bad?64:3,play:dummy})
    for(let i=0;i<6;i++)v.offer(hit('bed'+i),1)
    v.offer(hit('warning'),10);return v.keys()
  },a=>a.length===3&&a.includes('warning'))
  pair('expired warning',bad=>{
    const v=voices({limit:3,play:dummy});v.advance(bad?0:8);return v.offer(hit('old'),5)
  },x=>x===false)
  pair('same episode after release',bad=>{
    const v=voices({limit:2,play:dummy});v.offer(hit('a'),1);v.release('a')
    return v.offer(hit(bad?'b':'a'),1)
  },x=>x===false)
  pair('scene exit',bad=>{
    const v=voices({limit:3,play:dummy})
    for(let i=0;i<80;i++){v.advance(i);v.offer(hit('l'+i,i),1);if(!bad)v.cancel()}
    return v.size
  },n=>n===0)
  pair('invalid body containment',bad=>{
    let last=7
    for(const x of [8,NaN])if(bad||Number.isFinite(x))last=x
    return Number.isFinite(last)?last:'invalid'
  },x=>x===8)
  pair('cloud offset after seek',bad=>{
    let offset=0
    for(const t of [0,4,8,2])offset=bad?Math.max(t,offset):t
    return offset*3
  },x=>x===6)
  const t=trail({cap:3});push(t,0);assert.equal(push(t,100),3);assert.equal(push(t,100),0)
  assert.throws(()=>push(t,Number.NaN));assert.throws(()=>incident({...hit('x'),magnitude:Infinity}))
  const calls=[],callbacks=new Map()
  let seq=0
  const loops=[]
  const howl={loop:(state,id)=>loops.push([state,id]),state:()=> 'loaded',play:()=>++seq,once:(name,fn,id)=>callbacks.set(name+id,fn),
    off:(name,fn,id)=>callbacks.delete(name+id),stop:id=>calls.push(id),pos:(...p)=>calls.push(p)}
  const v=voices({limit:1,play:howlerPlayback(()=>({howl,position:[2,0,0]}))})
  assert(v.offer(hit('a'),1));const late=callbacks.get('end1')
  v.seek(1,0);assert(v.offer(hit('a',0,1),1));late()
  assert.equal(v.size,1);assert.deepEqual(calls,[[2,0,0,1],1,[2,0,0,2]])
  callbacks.get('playerror2')();assert.equal(v.size+callbacks.size,0)
  const lock={packages:{'node_modules/three':{version:'0.182.0'}}}
  assert.equal(inspect(lock).flags.length,0)
  lock.packages['nested/node_modules/three']={version:'0.180.0'}
  assert.equal(inspect(lock,'node-webgl').flags.length,3)
  assert.equal(push(t,2000),0)
  assert.throws(()=>relative(Array(3),[0,0,0]))
  assert.throws(()=>v.offer({epoch:1,id:'missing'},1))
  const broken=voices({limit:2,play:()=>({stop(){throw Error('no output')}})})
  broken.offer(hit('a'),1);broken.offer(hit('b'),1)
  assert.throws(()=>broken.seek(1,0),err=>err.errors?.length===2)
  assert.equal(broken.size,0)
  const loop=voices({limit:1,play:howlerPlayback(()=>({howl,loop:true}))})
  loop.offer(hit('music-free-loop'),0)
  assert.deepEqual(loops.at(-1),[true,3]);loop.cancel()
  assert.equal(callbacks.size,0)
  const controller={wheelIsInContact:i=>i!==1,wheelContactPoint:()=>({x:1,y:2,z:3}),
    wheelSuspensionForce:i=>i===2?NaN:300,wheelForwardImpulse:()=>-3,wheelSideImpulse:()=>2}
  assert.equal(wheelSample(controller,0).loadN,300)
  assert.equal(wheelSample(controller,1),null);assert.equal(wheelSample(controller,2),null)
  const a={overlay:'old'},c={events:new EventTarget(),atmosphereShadow:1,atmosphereOverlay:'bank'}
  const unlink=linkClouds(c,a);assert.equal(a.overlay,'bank')
  c.atmosphereOverlay='new';c.events.dispatchEvent(new Event('change'));assert.equal(a.overlay,'new')
  unlink();c.events.dispatchEvent(new Event('change'));assert.equal(a.overlay,'old')
  const set=new Set(),batch={addSystem:x=>set.add(x),deleteSystem:x=>set.delete(x)}
  const root={add:x=>set.add(x),remove:x=>set.delete(x)}
  const detach=attachParticles(batch,root,{emitter:{}});assert.equal(set.size,2);detach();detach();assert.equal(set.size,0)
  const passes=effectPasses(class {constructor(camera,...xs){this.xs=xs}}, {}, effects.map(e=>({...e,effect:e.name})))
  assert.deepEqual(passes.map(p=>p.xs),[['a'],['b'],['c'],['d']])
  return checks
}

// One 50 m airborne interval. Rendering, mute and rate should leave the contact trace alone.
function landing({variant}){
  let x=0, hostEvents=[],requests=0,plays=0,air=0,queue=[]
  const dust=trail(),mix=voices({limit:3,play(){plays++;return dummy()}})
  return {
    step(tick){
      const grounded=tick===0||tick>=51
      if(tick>0&&tick<=50)x++
      if(tick>=52)x+=0.5
      if(tick===51){const e=hit('landing',tick);hostEvents.push(e.id);queue.push(e,e)}
      const n=push(dust,x,0,grounded,variant==='cheap'?1:2)
      if(!grounded)air+=n
      if(variant!=='off')requests+=n
    },
    present(tick){
      if(variant==='broken')x+=0.001
      mix.advance(tick)
      if(variant!=='off')for(const e of queue)mix.offer(e,2)
      queue=[]
    },
    snapshot:()=>({x,hostEvents:[...hostEvents]}),
    measure:()=>({requests,plays,air,events:hostEvents.length})
  }
}
export function run(){
  const checks=tests(), rows=sweep(landing,['full','cheap','off','broken'].map(variant=>({variant})),
    {tickHz:90,ticks:120,interval:5},[30,60,120])
  for(const r of rows){
    if(r.c.variant==='broken')continue
    assert.deepEqual(r.trace,rows[0].trace)
    assert.equal(r.firstMismatch,null)
    assert.equal(r.metrics.plays,r.c.variant==='off'?0:1)
    assert.equal(r.metrics.requests,({full:68,cheap:34,off:0})[r.c.variant])
    assert.equal(r.metrics.air,0);assert.equal(r.metrics.events,1)
  }
  assert.equal(rows.filter(r=>r.firstMismatch!==null).length,2)
  return {checks,rows}
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
  const {checks,rows}=run()
  if(process.argv[2])report(resolve(process.argv[2]),'One landing across three clocks',rows,
    'Fixtures only. Broken deliberately writes into the host on presentation. Batch times exclude drawing and sound.')
  console.log(JSON.stringify({pairedControls:checks.length,schedules:rows.length,expectedDivergences:2,checks},null,2))
}
