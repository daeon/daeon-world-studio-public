// Dependency-free report. Retain a single cadence in the plot only after the sweep agrees.
export function html(rows,summary,checks) {
  if(rows.some(r=>r.firstMismatch!==null)) throw Error('Resolve cadence mismatches before grouping traces')
  const data=rows.filter(r=>r.hz===summary.rates[0]).map(({c,metrics})=>{
    const {series,...values}=metrics
    return {...c,values,series:series.map(pair=>pair.map(x=>+x.toFixed(5)))}
  })
  const json=JSON.stringify({data,summary,checks}).replaceAll('<','\\u003c')
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lake Orsa · Daeon Simulation Lab</title>
<style>
*{box-sizing:border-box}
:root{--ink:#142f34;--sub:#456065;--line:#c8d3ce;--paper:#fafaf6;--teal:#006d5a;--rust:#b14122;--blue:#325985}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.52 system-ui,sans-serif}
main,header>div{max-width:1160px;margin:auto;padding:0 clamp(16px,4vw,52px)}
header{background:#103139;color:#f4f4e9;padding:22px 0 26px}
header>div,.row,.controls,.options,.foot{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px}
h1,h2,h3,p{margin:0}h1,h2{font:normal clamp(32px,4.5vw,56px)/1.07 Georgia,serif;letter-spacing:-.035em}
h2{font-size:clamp(27px,3.6vw,43px);max-width:780px;margin:10px 0 18px}
h3{font-size:17px}p{max-width:66ch}
small,.eyebrow,dt,output{font:600 12px/1.4 ui-monospace,monospace;letter-spacing:.045em}
.eyebrow,dt{text-transform:uppercase}header .eyebrow{color:#9bd3c7;margin-bottom:9px}
dl{display:flex;gap:22px;margin:0}
dd{margin:0;font:normal 30px/1.25 Georgia,serif}dt{color:#c2dcd7;font-size:11px}
nav{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:24px 0}
button,select{color:var(--ink);background:transparent;font:inherit;border:1px solid var(--line);padding:10px 12px;border-radius:6px;cursor:pointer}
button{text-align:left;font-size:15px;font-weight:550}button small{margin-right:9px;opacity:.78}
button[aria-pressed=true]{background:var(--ink);color:white;border-color:var(--ink)}
button:hover,select:hover{border-color:var(--teal)}
:focus-visible{outline:3px solid #db8b43;outline-offset:3px}
#tag{color:var(--teal)}.options{gap:16px}.options label{display:flex;align-items:center;gap:7px;font-size:14px}
select{padding:6px 8px;font-size:14px;max-width:100%}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:4px 0 16px}
article{border-top:3px solid;padding-top:9px}
article p{color:var(--ink);font-size:15px;margin-top:4px}
article strong{display:block;font-size:26px;line-height:1.3;font-weight:550;font-variant-numeric:tabular-nums}
article strong span{font-size:13px;font-weight:500}
#chart{padding:16px;background:white;border:1px solid var(--line);border-radius:8px}
canvas{display:block;width:100%;height:205px;touch-action:pan-y;cursor:crosshair}
input{accent-color:var(--teal);width:calc(100% - 62px);margin:4px 0 0 48px}
#readout{margin:5px 0 0;display:flex;gap:16px;flex-wrap:wrap;font-variant-numeric:tabular-nums;font-size:14px}
.split{margin:20px 0;display:grid;grid-template-columns:1fr 1fr;gap:28px}
.split p{margin-top:5px;color:var(--sub)}
#protected{margin-top:10px;color:var(--teal);font-size:15px}
details{border-top:1px solid var(--line);padding:12px 0}
summary{font-weight:600;cursor:pointer}
pre{max-height:280px;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}
.foot{color:var(--sub);padding:16px 0 32px;border-top:1px solid var(--line);font-size:13px}
.foot p{max-width:90ch}
@media(max-width:700px){nav{grid-template-columns:repeat(2,1fr);margin:16px 0}button{padding:9px 7px;font-size:14px}button small{margin-right:5px}
.cards,.split{grid-template-columns:1fr;gap:12px}
article{border-top:0;border-left:3px solid;padding:0 0 0 10px;display:grid;grid-template-columns:1fr auto;align-items:center}
article strong{font-size:19px}article p{grid-column:1/-1;margin:1px 0;font-size:14px}
#chart{padding:10px}#readout{gap:7px;font-size:12px}
canvas{height:170px}dl{gap:18px}dd{font-size:24px}dt{font-size:10px}
header{padding:18px 0}h2{margin:10px 0 16px}.options{gap:9px}.controls select{font-size:13px}}
</style></head><body>
<header><div><div><div class="eyebrow">Daeon &nbsp; / &nbsp; Simulation Lab &nbsp;·&nbsp; 5.5</div><h1>Lake Orsa</h1></div>
<dl><div><dt>Runs</dt><dd id="runs"></dd></div><div><dt>Faults caught</dt><dd id="caught"></dd></div><div><dt>Clock matches</dt><dd id="matches"></dd></div></dl></div></header>
<main><nav aria-label="Choose experiment" id="tabs"></nav>
<div class="row"><div class="eyebrow" id="tag"></div><div class="options"><label>Seed <select id="seed"></select></label>
<label>Signal <select id="metric"><option value="0">Primary</option><option value="1">Secondary</option></select></label></div></div>
<h2 id="question"></h2><section class="cards" id="cards" aria-label="Results"></section>
<div id="chart"><div class="controls"><h3 id="axis"></h3><output id="pos" for="cursor"></output></div>
<canvas id="plot" aria-label="Three time series. Use the slider to compare their values."></canvas>
<input id="cursor" type="range" min="1" max="360" value="180" aria-label="Trace position"><div id="readout"></div></div>
<div class="split"><div><h3>What changed</h3><p id="reason"></p><p id="protected"></p></div><div><h3>Check in a game</h3><p id="follow"></p></div></div>
<details><summary>Inspect the measurements</summary><pre id="raw"></pre></details>
<div class="foot"><p id="scope"></p><small>OFFLINE &nbsp; / &nbsp; SYNTHETIC</small></div>
</main>
<script>
const {data,summary,checks}=${json};
const el=id=>document.getElementById(id), put=(id,x)=>el(id).textContent=x
const colors=['#325985','#006d5a','#b14122'], names=['Control','Change','Fault'], keys=Object.keys(checks)
let trial=keys[0], group=[],metric=0
put('runs',summary.runs);put('caught',summary.detected+' / '+summary.detected);put('matches',summary.clockPairs)
put('scope','Each row compares one change with a control and a deliberately broken version. The '+summary.rates.join(', ')+' Hz presentation schedules matched at each sampled checkpoint and across the full signal histories. The chart shows one schedule. These fixtures do not measure a device, the reference game or player behaviour.')
for(const seed of new Set(data.map(d=>d.seed))) el('seed').add(new Option(seed,seed))
keys.forEach((key,i)=>{
 const b=document.createElement('button'),n=document.createElement('small')
 n.textContent=String(i+1).padStart(2,'0');b.append(n,checks[key].title)
 b.onclick=()=>{trial=key;refresh()};el('tabs').append(b)
})
const fmt=x=>Number(x.toFixed(3)).toString()
function refresh(){
 const test=checks[trial]
 Array.from(el('tabs').children).forEach((b,i)=>b.setAttribute('aria-pressed',String(keys[i]===trial)))
 put('tag','Experiment '+(keys.indexOf(trial)+1)+' / '+keys.length+'  ·  '+test.title)
 for(const k of ['question','reason','protected','follow'])put(k,test[k])
 group=data.filter(d=>d.trial===trial && d.seed===Number(el('seed').value))
 el('cards').replaceChildren()
 group.forEach((d,i)=>{
  const a=document.createElement('article'),h=document.createElement('small'),p=document.createElement('p'),v=document.createElement('strong'),u=document.createElement('span')
  h.textContent=['01   CONTROL','02   CHANGE','03   FAULT'][i]
  a.style.color=colors[i];p.textContent=test[d.variant]
  const x=d.values[test.value];v.textContent=x===0&&test.zero?test.zero:fmt(x)
  u.textContent=x===0&&test.zero?'':' '+test.unit;v.append(u);a.append(h,v,p);el('cards').append(a)
 })
 put('raw',JSON.stringify(group.map(({variant,values})=>({variant,...values})),null,2))
 const first=group[1].series.findIndex((pair,i)=>pair[0]!==group[2].series[i][0])
 el('cursor').value=first<0?180:first+1
 draw()
}
function draw(){
 const c=el('plot'),w=c.clientWidth,h=c.clientHeight,ctx=c.getContext('2d'),ratio=window.devicePixelRatio||1
 c.width=w*ratio;c.height=h*ratio;ctx.scale(ratio,ratio)
 const i=Number(el('cursor').value)-1,test=checks[trial],day=trial==='forest'?'Day':'Tick'
 metric=Number(el('metric').value)
 put('pos',day+' '+(i+1)+' / 360');put('axis',metric?test.secondary:test.axis)
 const lines=group.map(d=>d.series.map(p=>p[metric])),all=lines.flat(),low=Math.min(0,...all),high=Math.max(.01,...all)
 const X=j=>48+(w-62)*j/(lines[0].length-1),Y=v=>h-24-(h-40)*(v-low)/(high-low)
 ctx.font='11px monospace';ctx.textAlign='right'
 for(let k=0;k<5;k++){
  let v=low+(high-low)*k/4
  ctx.fillStyle='#506467';ctx.fillText(fmt(v),42,Y(v)+3)
  ctx.fillStyle='#e3ebe7';ctx.fillRect(48,Y(v),w-62,1)
 }
 ctx.textAlign='center';ctx.fillStyle='#506467'
 for(let t of [1,90,180,270,360])ctx.fillText(t,X(t-1),h-5)
 el('readout').replaceChildren()
 lines.forEach((line,j)=>{
   ctx.beginPath();ctx.strokeStyle=colors[j];ctx.lineWidth=[5,3,2][j];ctx.setLineDash([[],[10,3],[3,4]][j])
   line.forEach((v,k)=>k?ctx.lineTo(X(k),Y(v)):ctx.moveTo(X(k),Y(v)));ctx.stroke()
   const item=document.createElement('b');item.style.color=colors[j]
   item.textContent=names[j]+' '+fmt(line[i]);el('readout').append(item)
 })
 ctx.fillStyle='#102f33';ctx.fillRect(X(i),8,1,h-24)
 lines.forEach((l,j)=>{ctx.fillStyle=colors[j];ctx.beginPath();ctx.arc(X(i),Y(l[i]),6-1.6*j,0,Math.PI*2);ctx.fill()})
}
el('plot').onpointerdown=e=>{el('cursor').value=1+Math.round(359*(e.offsetX-48)/(el('plot').clientWidth-62));draw()}
el('seed').onchange=refresh;el('cursor').oninput=draw;el('metric').onchange=draw;window.onresize=draw;refresh()
</script></body></html>`
}
