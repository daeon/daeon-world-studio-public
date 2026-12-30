import * as m from './descent-model.mjs'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const [mode,file]=process.argv.slice(2)
if(mode){
  if(!['--frames','--parity'].includes(mode)||!file)throw Error('use --frames or --parity with a JSON file')
  const rows=JSON.parse(readFileSync(file,'utf8'))
  const result=mode==='--frames'?m.endurance(rows):m.parity(rows)
  console.log(JSON.stringify(result,null,2))
  if(result.pass===false)process.exitCode=1
}else{
  const results=[]
  function pair(name,good,bad,accept){
    assert.equal(accept(good),true,name+' control')
    assert.equal(accept(bad),false,name+' missed fault')
    results.push({name,control:good,fault:bad})
  }
  const series=(n,f)=>Array.from({length:n},(_,i)=>f(i))
  const max=a=>a.reduce((x,y)=>Math.max(x,y),-Infinity)
  const profile=r=>max([0,.25,.5,.75,1].map((x,i)=>Math.abs(m.height(x,100,100,r)-[100,106,108,106,100][i])))
  pair('held-out relief',profile(8),profile(0),x=>x<.01)
  const samples=series(129,i=>[i/128,4100,4120,9,Math.fround(4100+20*i/128+36*i/128*(1-i/128))])
  const broken=structuredClone(samples);broken[65][4]+=.25
  pair('numeric parity',m.parity(samples),m.parity(broken),x=>x.pass)
  const air=step=>max(series(200,i=>Math.abs(m.transmission(0,i+1,500)-m.transmission(0,i,500))+(step&&i===99?.2:0)))
  pair('altitude continuity',air(false),air(true),x=>x<.001)
  const drift=fn=>max(series(40,i=>Math.abs(fn(100+i*.001,1024,1024)-100)))
  pair('shadow drift',drift(m.shadowOrigin),drift(x=>x),x=>x<1e-6)
  const ghost=reject=>max([1,2,4,8,16,32,64].map(speed=>m.resolve(0,1,reject?speed*.2:0)))
  pair('disocclusion',ghost(true),ghost(false),x=>x<.05)
  const window=v=>series(240,i=>v+i%3*.1)
  const decision=(f)=>[f(window(23),window(16),window(23)),f(window(23),window(22),window(23)),f(window(23),window(16),window(19))]
  pair('bottleneck',decision(m.probe),decision(()=> 'keep'),x=>x.join()==='keep,restore,repeat')
  const trail=tag=>{const t=new m.Traces(8);t.mark(-1,1,0,1);const faded=t.read(-1,1,5)
    t.mark(7,1,6,.5);return [faded,t.read(tag?-1:7,1,6),t.cells.length]}
  pair('trace eviction',trail(true),trail(false),x=>Math.abs(x[0]-1/Math.E)<1e-6&&x[1]===0&&x[2]===64)
  function turn(hz,dt){let x=0;for(let i=0;i<hz;i++)x=m.camera(x,i<hz/2?1:-1,dt??1/hz);return x}
  pair('gaze reversal',Math.abs(turn(30)-turn(120)),Math.abs(turn(30,1/60)-turn(120,1/60)),x=>x<1e-6)
  pair('wind reference',m.wind(30,10).gain,m.wind(30,0).gain,x=>x===m.wind(20,0).gain)
  const route=reset=>{const seen=new Set(),g=[1,2,3]
    return [...m.advance(g,seen,0,2.5),...m.advance(g,seen,2.5,0),...m.advance(g,reset?new Set():new Set([...seen]),0,2.5)]}
  pair('skip and return',route(false),route(true),x=>x.join()==='2')
  const long=series(72000,()=>16.67),hot=long.map((x,i)=>i>66000?26:x)
  pair('sustained pacing',m.endurance(long).worstMinuteP95,m.endurance(hot).worstMinuteP95,x=>x<17)
  pair('fallback',m.tier({webgl2:true,floatTarget:false}),m.tier({webgl2:true,floatTarget:true}),x=>x==='ldr')
  assert.equal(m.tier({}),'map')
  assert.equal(m.camera(1,2,.1,false),0)
  assert.deepEqual(m.advance([1],new Set(),0,2,false),[])
  assert.throws(()=>m.parity([]));assert.throws(()=>m.endurance([0]))
  assert.equal(m.probe(window(23),window(14),window(23),false),'restore')
  const work=hz=>series(5*hz,()=>0).reduce(x=>m.reserve(x,1,0,1/hz),1)
  assert(Math.abs(work(30)-work(120))<1e-8&&Math.abs(work(60)-.55)<1e-8)
  assert.equal(m.reserve(0,0,1,30),1);assert.equal(m.reserve(.1,1,0,30),0)
  console.log(JSON.stringify({scope:'synthetic only',pairs:results.length,results},null,2))
}
