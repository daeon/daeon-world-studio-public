// Node, no dependencies. A case owns its world. The driver changes presentation cadence only.
import {isDeepStrictEqual} from 'node:util'
import {createHash,randomUUID} from 'node:crypto'
import {readFileSync,writeFileSync} from 'node:fs'
import {performance} from 'node:perf_hooks'
const sha=bytes=>createHash('sha256').update(bytes).digest('hex')
const harness=sha(readFileSync(new URL(import.meta.url)))
const limits=['Offline fixture. Only supplied inputs, projected state and outcomes are checked.',
  'Adapter source excludes closed-over values and transitive imports. Pin external dependencies separately.']

// Normalize JSON inputs identically in Node and Python. Sorting key/value pairs
// avoids integer-key reordering. Binary64 bytes avoid decimal spelling differences.
function wire(x) {
 if(typeof x==='number') {
   if(!Number.isFinite(x)) throw Error('nonfinite replay input')
   const bytes=Buffer.allocUnsafe(8)
   bytes.writeDoubleBE(x===0?0:x)
   return ['number',bytes.toString('hex')]
 }
 if(Array.isArray(x)) return ['array',x.map(wire)]
 if(x && typeof x==='object') {
   if(![null,Object.prototype].includes(Object.getPrototypeOf(x))) throw Error('expected JSON input')
   return ['object',Object.keys(x).sort().map(k=>[k,wire(x[k])])]
 }
 if(x===null || typeof x==='string' || typeof x==='boolean') return x
 throw Error('expected JSON input')
}
const inputHash=({c,hz,tickHz,ticks,interval})=>sha(JSON.stringify(wire([c,hz,tickHz,ticks,interval])))
const fingerprint=x=>typeof x==='string'&&/^[0-9a-f]{64}$/.test(x)
const text=x=>typeof x==='string'&&x.trim().length>0
export const digest=x=>createHash('sha256').update(JSON.stringify(x,(_,v)=>{
 if(typeof v==='number'&&!Number.isFinite(v))throw Error('Nonfinite state')
 if(v instanceof Map||v instanceof Set)return [...v]
 if(ArrayBuffer.isView(v))return createHash('sha256').update(new Uint8Array(v.buffer,v.byteOffset,v.byteLength)).digest('hex')
 return v
})).digest('hex').slice(0,24)
export function play(adapter,c,{hz=60,tickHz=90,ticks=180,interval=45}={}){
 for(const v of [hz,tickHz,ticks,interval])if(!Number.isSafeInteger(v)||v<=0)throw Error('Positive integer clock required')
 c=structuredClone(c)
 const input_sha256=inputHash({c,hz,tickHz,ticks,interval})
 const adapter_sha256=sha(Function.prototype.toString.call(adapter))
 const a=adapter(structuredClone(c)),trace=[],cost=[]
 let tick=0,credit=0
 const snapshot=()=>{
   const data=a.snapshot()
   if(data==null || (typeof data==='object' && !Object.keys(data).length && !data.size))
     throw Error('empty host snapshot')
   return digest(data)
 }
 const check=()=>trace.push([tick,snapshot()])
 check()
 while(tick<ticks){
  credit+=tickHz
  const start=performance.now()
  while(credit>=hz&&tick<ticks){
   a.step(tick,1/tickHz);credit-=hz
   if(++tick%interval===0||tick===ticks)check()
  }
  cost.push(performance.now()-start)
  a.present?.(tick,credit/hz)
 }
 // The last presentation call can still mutate the host after its last checkpoint.
 const final=snapshot()
 const metrics=a.measure()
 const row={schema:2,level:'fixture',limits:[...limits],run_id:randomUUID(),
   input_sha256,adapter_sha256,harness_sha256:harness,
   c,hz,tickHz,ticks,interval,trace,final,metrics,p95BatchMs:quantile(cost,.95)}
 validateReplay(row)
 return row
}
const record=x=>x!==null && typeof x==='object' && !Array.isArray(x)
const hash=x=>typeof x==='string' && /^[a-f0-9]{24}$/.test(x)
export function validateReplay(r){
 if(!record(r)||r.schema!==2||!record(r.c)||!Object.keys(r.c).length)
   throw Error('expected a version 2 replay with case identity')
 if(![r.hz,r.tickHz,r.ticks,r.interval].every(n=>Number.isSafeInteger(n)&&n>0))
   throw Error('invalid replay clock')
 if(r.level!=='fixture'||!text(r.run_id)||!Array.isArray(r.limits)||!r.limits.length||!r.limits.every(text))
   throw Error('missing run identity, fixture level or limits')
 if(!fingerprint(r.harness_sha256)||!fingerprint(r.adapter_sha256)||r.input_sha256!==inputHash(r))
   throw Error('invalid harness, adapter or input fingerprint')
 if(!Array.isArray(r.trace)||r.trace.length!==1+Math.ceil(r.ticks/r.interval)||!hash(r.final))
   throw Error('missing checkpoints or final host')
 for(let i=0;i<r.trace.length;i++){
   const pair=r.trace[i]
   if(!Array.isArray(pair)||pair.length!==2||pair[0]!==Math.min(i*r.interval,r.ticks)||!hash(pair[1]))
     throw Error('invalid checkpoint '+i)
 }
 if(!record(r.metrics)||!Object.values(r.metrics).some(Number.isFinite))
   throw Error('missing numeric metrics')
 // Reject nonfinite samples in nested arrays as well as top-level metrics.
 digest([r.c,r.metrics])
}
export function compare(a,b){
 validateReplay(a);validateReplay(b)
 // Direct callers can compare different variants and presentation rates.
 // Equal simulation clocks and checkpoint schedules are still mandatory.
 if(a.adapter_sha256!==b.adapter_sha256||a.harness_sha256!==b.harness_sha256)
   throw Error('incompatible replay sources')
 if(a.tickHz!==b.tickHz||a.ticks!==b.ticks||a.interval!==b.interval) throw Error('incompatible checkpoints')
 const i=a.trace.findIndex(([,h],j)=>b.trace[j][1]!==h)
 return i>=0?a.trace[i][0]:a.final!==b.final?a.ticks:null
}
export function metricChanges(a,b){
 return [...new Set([...Object.keys(a.metrics),...Object.keys(b.metrics)])]
   .filter(k=>!isDeepStrictEqual(a.metrics[k],b.metrics[k])).sort()
}
export function quantile(xs,p=.5){
 if(!xs.length)throw Error('Empty cohort')
 const a=xs.slice().sort((a,b)=>a-b),u=(a.length-1)*p
 return a[Math.floor(u)]*(1-u%1)+a[Math.ceil(u)]*(u%1)
}
export function sweep(adapter,cases,options={},rates=[30,60,120]){
 if(!Array.isArray(cases)||!cases.length||!Array.isArray(rates)||!rates.length||new Set(rates).size!==rates.length)
   throw Error('nonempty cases and unique rates required')
 const rows=[]
 for(const c of cases){
  let control
  for(const hz of rates){
   const r=play(adapter,c,{...options,hz});control??=r
   r.firstMismatch=compare(control,r)
   r.metricChanges=metricChanges(control,r)
   rows.push(r)
  }
 }
 return rows
}
export function summarize(rows,key='variant'){
 const val={}
 for(const name of new Set(rows.map(r=>r.c[key]))){
  const group=rows.filter(r=>r.c[key]===name)
  val[name]={samples:group.length,diverged:group.filter(x=>x.firstMismatch!==null).length,metricDifferences:group.filter(x=>x.metricChanges?.length).length}
  for(const k of Object.keys(group[0].metrics)){
   const ns=group.map(r=>r.metrics[k])
   if(ns.every(Number.isFinite))val[name][k]=[0,.5,.95,1].map(p=>+quantile(ns,p).toFixed(5))
  }
 }
 return val
}
export function report(path,title,rows,note){
 const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
 const data=rows.map(({c,hz,tickHz,ticks,metrics,p95BatchMs,firstMismatch,metricChanges,final})=>({...c,hz,tickHz,ticks,...metrics,p95BatchMs,firstMismatch,metricChanges,final}))
 writeFileSync(path+'.json',JSON.stringify(rows))
 writeFileSync(path+'.html',`<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>${esc(title)}</title>
<style>body{background:#101e25;color:#e2eeec;margin:auto;padding:5vw;font:16px/1.6 system-ui}h1{line-height:1.1}p{max-width:74ch}select,input{font:inherit;background:#203747;color:white;border:1px solid #8298a2;padding:.45em;border-radius:5px;margin:.5em}section{overflow:auto;max-height:50vh}td,th{padding:.4em .8em;text-align:right;border-bottom:1px solid #29404b}th{background:#18424a;position:sticky;top:0}strong{color:#ffc785}canvas{width:100%;height:210px}</style>
<strong>DAEON / SIMULATION LAB</strong><h1>${esc(title)}</h1><p>${esc(note)}</p>
<label>Subset <input type=search id=q placeholder="Filter by any value"></label><label>Metric <select id=m></select></label>
<p id=info></p><canvas id=plot width=1200 height=300></canvas><p>Horizontal axis follows the filtered rows in order. Vertical axis spans the displayed range. Orange marks host divergence. Metric changes are listed separately. Batch times measure local simulation CPU work excluding rendering and include instrumentation.</p>
<section><table id=grid></table></section><script>
const rows=${JSON.stringify(data).replaceAll('<','\\u003c')},cols=Object.keys(rows[0]),el=id=>document.getElementById(id),m=el('m'),q=el('q')
for(const k of ${JSON.stringify(Object.keys(rows[0].metrics).filter(k=>Number.isFinite(rows[0].metrics[k]))).replaceAll('<','\\u003c')})m.add(new Option(k,k))
function draw(){
 const a=rows.filter(r=>Object.values(r).join(' ').toLowerCase().includes(q.value.toLowerCase())),x=a.map(r=>r[m.value]),lo=Math.min(...x),hi=Math.max(...x)
 el('info').textContent=a.length+' runs • '+a.filter(r=>r.firstMismatch!=null).length+' divergent • '+(a.length?lo.toFixed(3)+' to '+hi.toFixed(3):'No matches')
 const p=el('plot').getContext('2d');p.clearRect(0,0,1200,300)
 a.forEach((r,i)=>{p.fillStyle=r.firstMismatch==null?'#74d7ce':'#ff9450';p.fillRect(i*1198/a.length,293-286*(x[i]-lo)/(hi-lo||1),Math.max(2,1100/a.length),6)})
 const table=el('grid');table.replaceChildren()
 for(const r of [null,...a]){const tr=table.insertRow();for(const k of cols){let cell=document.createElement(r?'td':'th'),v=r?r[k]:k;cell.textContent=typeof v==='number'?+v.toFixed(4):v??'–';tr.append(cell)}}
}
m.onchange=q.oninput=draw;draw()</script>`)
}
