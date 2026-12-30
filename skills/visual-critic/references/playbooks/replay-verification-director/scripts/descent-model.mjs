// SI units. Pure reference models except for explicitly constructed local state.
const unit=x=>Math.max(0,Math.min(1,x))
export function height(x, left, right, relief) {
  const u=unit(x)
  return left+(right-left)*u+relief*4*u*(1-u)
}
// Supply normalized position and endpoint heights in metres to a WebGL2 test pass.
export const terrainGLSL=`float ridge(float x,float a,float b,float r){
 float u=clamp(x,0.,1.); return mix(a,b,u)+4.*r*u*(1.-u);
}`
export function parity(rows,tolerance=.02){
  if(!Array.isArray(rows)||!rows.length||!Number.isFinite(tolerance)||tolerance<0)throw Error('missing samples or invalid tolerance')
  const errors=rows.map(row=>{
    if(!Array.isArray(row)||row.length!==5||!row.every(Number.isFinite))throw Error('expected [u,left,right,relief,readback]')
    return Math.abs(height(...row)-row[4])
  })
  const max=errors.reduce((a,b)=>Math.max(a,b),0)
  return {samples:rows.length,maxErrorM:max,index:errors.indexOf(max),pass:max<=tolerance}
}
export function transmission(z0,z1,d,beta=.001){
  // Analytic integral through an exponential atmosphere, including level rays.
  const k=(z1-z0)/1500
  return Math.exp(-beta*d*Math.exp(-z0/1500)*(k===0?1:-Math.expm1(-k)/k))
}
export const shadowOrigin=(world,span,size)=>Math.round(world*size/span)*span/size
export function resolve(current,history,depthError,valid=true){
  return !valid||Math.abs(depthError)>.1?current:.8*history+.2*current
}
export function stats(ms){
  if(!Array.isArray(ms)||!ms.length||!ms.every(x=>Number.isFinite(x)&&x>0))throw Error('expected positive frame intervals')
  const sorted=[...ms].sort((a,b)=>a-b), q=p=>sorted[Math.ceil(p*sorted.length)-1]
  return {p50:q(.5),p95:q(.95),p99:q(.99),late:ms.filter(x=>x>1000/60+.2).length/ms.length}
}
export function probe(before,cheap,restored,cueOK=true){
  const [a,b,c]=[before,cheap,restored].map(x=>stats(x).p95)
  if(Math.abs(a-c)>.07*a)return 'repeat'
  return cueOK&&a>17&&b<.9*Math.min(a,c)?'keep':'restore'
}
export function camera(offset,target,seconds,enabled=true){
  return enabled?target+(offset-target)*Math.exp(-seconds/.12):0
}
export function wind(velocity,air){
  const strength=unit(Math.abs(velocity-air)/50)
  return {gain:.16*strength**2,hz:250+3200*strength}
}
// Call from a user gesture with an existing AudioContext and a host-owned mix bus.
export function windVoice(ctx,bus){
  const source=ctx.createBufferSource(),filter=ctx.createBiquadFilter(),gain=ctx.createGain()
  const b=ctx.createBuffer(1,ctx.sampleRate*2,ctx.sampleRate),data=b.getChannelData(0)
  for(let i=0;i<data.length;i++)data[i]=2*Math.random()-1
  source.buffer=b;source.loop=true;gain.gain.value=0
  source.connect(filter).connect(gain).connect(bus);source.start()
  return {update(v,w){const p=wind(v,w)
    gain.gain.setTargetAtTime(p.gain,ctx.currentTime,.04)
    filter.frequency.setTargetAtTime(p.hz,ctx.currentTime,.04)},
    stop(){source.stop();source.disconnect();filter.disconnect();gain.disconnect()}}
}
export class Traces{
  constructor(n=32){if(!Number.isInteger(n)||n<1||n>1024)throw Error('bad extent')
    this.n=n;this.cells=new Array(n*n)}
  index(x,y){const mod=v=>((Math.floor(v)%this.n)+this.n)%this.n
    return mod(y)*this.n+mod(x)}
  read(x,y,t){
    const c=this.cells[this.index(x,y)]
    return c&&c.x===Math.floor(x)&&c.y===Math.floor(y)&&t>=c.t?c.v*Math.exp(-(t-c.t)/5):0
  }
  mark(x,y,t,v){this.cells[this.index(x,y)]={x:Math.floor(x),y:Math.floor(y),t,v:unit(this.read(x,y,t)+v)}}
}
export function advance(gates,seen,from,to,guided=true){
  if(!guided||to<=from)return []
  const crossed=gates.filter(g=>from<g&&g<=to&&!seen.has(g)).sort((a,b)=>a-b)
  for(const g of crossed)seen.add(g)
  return crossed.slice(-1)
}
export const reserve=(energy,effort,rest,dt)=>unit(energy+dt*(.06*unit(rest)-.09*unit(effort)))
export const tier=({webgl2,floatTarget})=>!webgl2?'map':floatTarget?'hdr':'ldr'
export function endurance(ms){
  const all=stats(ms)
  let duration=0,windows=[],start=0,chunk=[]
  for(const dt of ms){
    duration+=dt;chunk.push(dt)
    if(duration-start>=60000){windows.push(stats(chunk));start=duration;chunk=[]}
  }
  return {durationMs:duration,all,windows,coverage:duration>=1200000?'20min+':'short',worstMinuteP95:windows.length?Math.max(...windows.map(w=>w.p95)):null}
}
