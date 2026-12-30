import {writeFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
import {routeMemory,crossing,textile} from './return-world.mjs'
export function replay(profile,hz){
 const unit=profile==='flight'?45:3
 const memory=routeMemory(profile), frames=[]
 let tick=0
 for(let frame=1;frame<=hz*24;frame++){
  while(tick<Math.floor(frame*60/hz)){
   tick++
   const sec=(tick-1)/60
   const d=Math.min(sec,24-sec)
   memory.sample('A',d*unit,Math.sin(d/3)*unit,sec,sec>20&&sec<22)
   if(tick%60===0)frames.push(memory.view())
  }
 }
 return frames
}
export function run(){
 const results=[]
 for(const profile of ['flight','courier']){
  const frames=replay(profile,60),far=frames[11],near=frames.at(-1)
  const test=(name,control,fault,judge)=>results.push({profile,name,control:judge(control),rejected:!judge(fault)})
  test('World style',[near.blend,far.blend],[0,0],([a,b])=>b-a>.8)
  test('Place identity',frames,frames.map((v,i)=>i===9?{...v,place:'B'}:v),a=>a.every(v=>v.place==='A'))
  const ramp=[-2,-1,0,1,2,1,0,-1,-2].map(d=>crossing(d,2,3,.5,true).blend)
  test('Half turn',ramp,ramp.map((x,i)=>i===7?1:x),a=>a[4]===1&&a.every((v,i)=>v===a[8-i]))
  test('Reunion',[far,near],[far,far],([a,b])=>a.scout==='waiting'&&b.reunions===1)
  test('Craft response',textile(far),textile(far,false),s=>s.includes('5 2')&&s.includes('Return to bring'))
  const m=routeMemory(profile)
  for(let i=0;i<3;i++)m.sample('A',i*500,i*500,i)
  m.sample('B',0,0,4);m.sample('A',500,500,5)
  test('Revisit',m.view().range,0,r=>r===707)
  test('Map endpoint',far.end,[0,0],a=>a.join()===far.points.at(-1).join())
  test('Defer under hazard',frames[20].reunions,1,n=>n===0)
  test('Memory pressure',Array.from({length:500},(_,i)=>{m.sample('A',i*50,0,i);return m.view().points.length}),[129],a=>Math.max(...a)<=128)
  test('64x lookahead',crossing(-65,2,64,1,true),crossing(-65,2,1,1,true),c=>c.prepare)
  test('Cold refusal',crossing(2,2,1,1,false),crossing(2,2,1,1,true),c=>!c.blend)
  for(const hz of [30,90,120])test(hz+' Hz',replay(profile,hz),frames.slice(1),a=>JSON.stringify(a)===JSON.stringify(frames))
 }
 return results
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const rows=run(),failed=rows.filter(r=>!r.control||!r.rejected)
 console.log(JSON.stringify({pairs:rows.length,failed}))
 if(failed.length)process.exitCode=1
 if(process.argv[2]){
  const scenes=['flight','courier'].map(p=>replay(p,60))
  writeFileSync(process.argv[2]+'.json',JSON.stringify({rows,scenes},null,2))
  writeFileSync(process.argv[2]+'.html','<!doctype html><meta name="viewport" content="width=device-width"><title>Return Lab</title><style>body{max-width:680px;margin:5vh auto;padding:16px;background:#091820;color:#ffeacc;font:17px system-ui}input{width:100%}</style><h1>Return Lab</h1><p>Scrub the two scripted journeys. The bird waits while the path doubles back.</p><input type="range" min="0" max="23" value="11" aria-label="Second"><main>'+scenes[0].map((_,i)=>'<section '+(i===11?'':'hidden')+'>'+scenes.map(s=>'<h2>'+s[i].profile+' · '+(i+1)+' s</h2>'+textile(s[i])).join('')+'</section>').join('')+'</main><script>document.querySelector("input").oninput=e=>document.querySelectorAll("section").forEach((s,i)=>s.hidden=i!==+e.target.value)</script>')
 }
}

// Compare measured screen positions to an independently supplied view-projection matrix.
// Coordinates are normalized device coordinates. Reject uncaptured or behind-eye samples.
export function anchorError(samples){
 if(!samples.length)throw Error('missing frames')
 return Math.max(...samples.map(({matrix:m,point:p,screen:s})=>{
  if(m.length!==16||p.length!==3||s.length!==2||![...m,...p,...s].every(Number.isFinite))throw Error('invalid capture')
  const dot=i=>p[0]*m[i]+p[1]*m[i+4]+p[2]*m[i+8]+m[i+12]
  const w=dot(3)
  if(w<=0)throw Error('behind camera')
  return Math.hypot(s[0]-dot(0)/w,s[1]-dot(1)/w)
 }))
}

// One matched block at a time. Report tradeoffs without assigning arbitrary weights.
export function teamBlock(rows){
 const modes=['solo','fixed','dynamic']
 if(rows.length!==3||!modes.every(mode=>rows.some(r=>r.mode===mode)))throw Error('unbalanced')
 for(const field of ['brief','baseline','budget','judge','seed']){
  if(rows.some(r=>r[field]==null||r[field]===''||r[field]!==rows[0][field]))throw Error('unmatched '+field)
 }
 return rows.map(r=>{
  if(![r.accepted,r.regressions].every(n=>Number.isInteger(n)&&n>=0)||
     ![r.cost,r.seconds,r.budget].every(n=>Number.isFinite(n)&&n>=0)||!r.seconds||
     r.cost>r.budget||!r.blinded)throw Error('invalid trial')
  return {mode:r.mode,accepted:r.accepted,regressions:r.regressions,seconds:r.seconds,
   cost:r.cost,costPerAccepted:r.accepted?r.cost/r.accepted:null}
 })
}
