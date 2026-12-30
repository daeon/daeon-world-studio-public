// A deliberately small, inspectable renderer. CPU world geometry, hardware depth,
// a shared per-frame lighting uniform and ordered canvas fallback.
import {atmosphere} from './observations.mjs'
import {detail,crowd,stream} from './budgets.mjs'

const $=s=>document.querySelector(s)
let canvas=$('canvas')
const W=canvas.width,H=canvas.height
const palette={
  sky:[.44,.71,.81], haze:[.91,.84,.68],shade:[.48,.55,.59],
  rock:[.50,.47,.42], snow:[.98,.96,.88], grass:[.45,.51,.32],trail:[.79,.64,.43]
}
const mix=(a,b,t)=>a.map((v,i)=>v*(1-t)+b[i]*t)
const clip=x=>Math.max(0,Math.min(1,x))
const tint=(a,v)=>a.map(x=>clip(x*v))
const rgb=a=>'rgb('+a.map(x=>Math.round(clip(x)*255)).join(',')+')'
const hash=i=>{const x=Math.sin(731*i+63.1)*24731;return x-Math.floor(x)}
const {cos,sin}=Math

const wgsl=`
struct Weather { cover:f32, sun:f32, mist:f32, time:f32 }
@group(0) @binding(0) var<uniform> w:Weather;
struct Out {
  @builtin(position) p:vec4f,
  @location(0) colour:vec3f,
  @location(1) fog:f32
}
@vertex fn vertex(@location(0) p:vec3f, @location(1) c:vec3f) -> Out {
  var v:Out;
  v.p=vec4f(p.xy,1.0-0.5/p.z,1);
  v.colour=c;
  v.fog=clamp((p.z-10.0)*w.mist,0.0,0.88);
  return v;
}
@fragment fn surface(v:Out)->@location(0) vec4f {
  let air=mix(vec3f(0.91,0.84,0.68),vec3f(0.48,0.55,0.59),w.cover);
  let c=v.colour*(vec3f(0.55,0.63,0.73)+vec3f(0.48,0.39,0.25)*w.sun);
  return vec4f(mix(c,air,v.fog),1);
}`

let reason='', backend='canvas', draw, loss=false, fatal=null
async function renderer(force) {
  if(!force && navigator.gpu) try {
    const adapter=await navigator.gpu.requestAdapter()
    if(!adapter) throw Error('adapter unavailable')
    const device=await adapter.requestDevice()
    device.onuncapturederror=e=>{fatal=e.error.message}
    const ctx=canvas.getContext('webgpu'), format=navigator.gpu.getPreferredCanvasFormat()
    ctx.configure({device,format,alphaMode:'opaque'})
    const shader=device.createShaderModule({code:wgsl})
    const pipe=await device.createRenderPipelineAsync({layout:'auto',
      vertex:{module:shader,entryPoint:'vertex',buffers:[{arrayStride:24,attributes:[
        {shaderLocation:0,offset:0,format:'float32x3'},{shaderLocation:1,offset:12,format:'float32x3'}]}]},
      fragment:{module:shader,entryPoint:'surface',targets:[{format}]},
      depthStencil:{format:'depth24plus',depthWriteEnabled:true,depthCompare:'less-equal'}})
    const depth=device.createTexture({size:[W,H],format:'depth24plus',usage:GPUTextureUsage.RENDER_ATTACHMENT})
    const uniform=device.createBuffer({size:16,usage:GPUBufferUsage.UNIFORM|GPUBufferUsage.COPY_DST})
    const group=device.createBindGroup({layout:pipe.getBindGroupLayout(0),entries:[{binding:0,resource:{buffer:uniform}}]})
    const vertices=device.createBuffer({size:4*1024*1024,usage:GPUBufferUsage.VERTEX|GPUBufferUsage.COPY_DST})
    backend='webgpu'
    device.lost.then(()=>{loss=true})
    return (array,sky,w,settle)=>{
      if(array.byteLength>vertices.size) throw Error('vertex budget')
      device.queue.writeBuffer(vertices,0,array)
      device.queue.writeBuffer(uniform,0,new Float32Array([w.cover,w.direct,w.mist,w.drift]))
      const encoder=device.createCommandEncoder()
      const pass=encoder.beginRenderPass({colorAttachments:[{view:ctx.getCurrentTexture().createView(),
        clearValue:[...sky,1],loadOp:'clear',storeOp:'store'}],
        depthStencilAttachment:{view:depth.createView(),depthClearValue:1,depthLoadOp:'clear',depthStoreOp:'store'}})
      pass.setPipeline(pipe);pass.setBindGroup(0,group);pass.setVertexBuffer(0,vertices)
      pass.draw(array.length/6);pass.end();device.queue.submit([encoder.finish()])
      if(settle) return device.queue.onSubmittedWorkDone()
    }
  } catch(e) {reason=e.message}
  reason ||= force?'forced control':'WebGPU unavailable'
  canvas.replaceWith(canvas=canvas.cloneNode(false))
  const ctx=canvas.getContext('2d')
  backend='canvas'
  return (a,sky,w)=>{
    ctx.fillStyle=rgb(sky);ctx.fillRect(0,0,W,H)
    const indices=Array.from({length:a.length/18},(_,i)=>i*18)
    const z=i=>(a[i+2]+a[i+8]+a[i+14])/3
    const air=mix(palette.haze,palette.shade,w.cover)
    for(const i of indices.sort((i,j)=>z(j)-z(i))){
      ctx.beginPath()
      for(let j=i;j<i+18;j+=6) ctx.lineTo((1+a[j])*W/2,(1-a[j+1])*H/2)
      ctx.closePath()
      ctx.strokeStyle=ctx.fillStyle=rgb(mix(tint([...a.slice(i+3,i+6)],.63+.37*w.direct),air,Math.min(.88,clip((z(i)-10)*w.mist))))
      ctx.lineWidth=.6;ctx.fill();ctx.stroke()
    }
  }
}

const path=z=>2.2*sin(z*.18)
const ground=(x,z)=>.055*z+.23*sin(z*.4)+.09*cos(1.3*x+z*.3)+.06*Math.abs(x-path(z))
const keys=[{time:0,wind:2,rain:0,cover:.1},{time:3,wind:5,rain:0,cover:.75},
  {time:5,wind:-3,rain:18,cover:1},{time:7,wind:-4,rain:0,cover:.8},{time:10,wind:2,rain:0,cover:.1}]
let tick,quality,view,skyMode,poses,cache,state,playing=false,prev=0,reader
// The test traveler owns fixed-step motion. Reset on a seek and replay from the supplied start.
function rewind() { reader={tick:0,travel:0,lane:0,events:[]} }
function advance(to,held=[]) {
  if(to<reader.tick) rewind()
  while(reader.tick<to){
    reader.tick++
    reader.lane=Math.min(.85,Math.max(-.85,reader.lane+
      (Number(held.includes('right'))-Number(held.includes('left')))/60))
    reader.travel=reader.tick/30
    if(reader.tick%120===0)
      reader.events.push({tick:reader.tick,id:'gate'+reader.tick,side:Math.sign(reader.lane)})
  }
  tick=to
}
function setTier(value) {
  if(!['high','medium','low'].includes(value)) throw Error('quality')
  quality=value
  poses=crowd({maxUpdates:quality==='low'?2:6,farStride:quality==='high'?2:6})
  cache=stream({capacity:quality==='low'?6:12,upload:2,near:32,far:43})
}
function setup(options={}) {
  tick=0;quality=options.quality??'high';view=options.view??'trail';skyMode=options.sky??'front'
  if(!['low','medium','high'].includes(quality)||!['ridge','trail','reverse'].includes(view)||
     !['front','clear'].includes(skyMode)) throw Error('unknown variant')
  rewind();setTier(quality)
  for(const [id,v] of [['#tier',quality],['#view',view],['#sky',skyMode]]) $(id).value=v
}
function scene() {
  const t=tick/60, zCam=reader.travel, xCam=path(zCam)+reader.lane, reverse=view==='reverse'
  const elevation=(view==='ridge'?6.6:1.85)+ground(xCam,zCam)
  const w=atmosphere(keys,skyMode==='clear'?0:t)
  w.mist=.003+.007*w.cover
  const a=[], objects=[]
  const eye=reverse?-1:1
  const project=([x,y,z])=>[(x-xCam)*eye*1.17/(z-zCam)/eye,
    .12+(y-elevation)*2.08/((z-zCam)*eye),(z-zCam)*eye]
  const tri=(u,v,r,c)=>{
    if(Math.min(u[2],v[2],r[2])<.55) return
    for (const p of [u,v,r]) a.push(...p,...c)
  }
  const face=(p,q,r,c)=>tri(project(p),project(q),project(r),c)
  const quad=(p,q,r,s,c)=>{face(p,q,r,c);face(p,r,s,c)}
  const plane=(x,y,d)=>[x,y,d]
  // Sun and drifting cloud bands are distant silhouettes behind the actual relief.
  for(let i=0;i<40;i++){
    const angle=i*Math.PI/20, edge=v=>[.49+.055*cos(v),.64+.098*sin(v),300]
    tri([.49,.64,300],edge(angle),edge(angle+Math.PI/20),[1,.97,.74])
  }
  for(let i=0;i<28;i++) {
    const x=hash(i)*2.7-1.35+w.drift*.009,y=.26+hash(i+44)*.76,b=.08+.4*w.cover
    const c=mix([1,.97,.85],[.45,.56,.64],w.cover*(.45+.48*hash(31+i)))
    tri(plane(x-b,y,240),plane(x,y+.06+w.cover*.22,240),plane(x+b,y-.02,240),c)
  }
  for(let layer=0;layer<3;layer++) {
    const d=140-32*layer
    for(let i=-16;i<16;i++){
      const peak=j=>[j*.08,.16+(.62-.16*layer)*Math.max(.05,1-Math.abs(j+3-layer*5)*.084)+hash(j+45*layer)*.18,d]
      const p=peak(i),q=peak(i+1),base=[(i-.5)*.08,-.5,d-8],next=[(i+.5)*.08,-.5,d-8]
      const c=tint(layer===2?[.31,.4,.42]:palette.rock,.7+.45*hash(i+3))
      tri(p,q,base,c);tri(q,base,next,tint(c,.88))
      if(p[1]>.49){
        const low=[p[0]-.01,p[1]-.045-.12*hash(2*i),d-.6]
        tri(p,q,low,tint(palette.snow,.73+hash(i)*.27))
      }
    }
  }
  const cells=Array.from({length:14},(_,i)=>({id:'grove'+i,bytes:1,distance:Math.abs(5*i-18-zCam),closing:2}))
  const pages=cache.plan(cells)
  for(const job of pages.jobs) cache.complete(job)
  const surface=(x,z)=>[path(z)+x,ground(path(z)+x,z),z]
  const limit={high:1.5,medium:3,low:6}[quality]
  let fineRows=0
  const rows=[]
  for(let d=.6;d<62;){
    const fine=detail({deviation:.11,depth:d,height:H,fov:.9,limit,contact:d<7}).fine
    fineRows+=Number(fine)
    const step=fine?1:3, z=zCam+d*eye, next=z+step*eye
    rows.push({z,next})
    const edges=[-90,-20,-9,-4,-1.35,1.35,4,9,20,90]
    for(let i=1;i<edges.length;i++){
      const l=edges[i-1],r=edges[i],road=i===5
      const c=road?tint(palette.trail,1-clip(w.water*22)*.4):palette.grass
      const j=Math.floor(z)*13+i
      face(surface(l,z),surface(r,z),surface(l,next),tint(c,.82+.2*hash(j)))
      face(surface(r,z),surface(r,next),surface(l,next),tint(c,.83+.2*hash(76+j)))
    }
    d+=step
  }
  for(let i=0;i<160;i++){
    const z=hash(i+100)*74-23,x=path(z)+(i%2?1:-1)*(3+hash(i+10)*19),y=ground(x,z)
    const h=1.5+hash(i+80)*3
    const tree=pages.ready.includes('grove'+Math.round((z+18)/5))
    for(let k=0;k<(tree?3:1);k++){
      const r=h*(.23-.04*k),base=y+h*(.21*k-.025)
      const apex=[x+w.wind*.023,y+h*(tree ? .67+.165*k : 1),z]
      face([x-r,base,z],[x+.04,base,z-.25],apex,[.13,.25,.23])
      face([x+.04,base,z-.25],[x+r,base,z],apex,[.24,.38,.29])
    }
  }
  // Query the actual two road triangles at a projected stance, separate from the field.
  function support(x,z){
    const row=rows.find(r=>(r.z-z)*(r.next-z)<=0)
    if(!row) return null
    const v=(z-row.z)/(row.next-row.z)
    const left=surface(-1.35,row.z), right=surface(1.35,row.z)
    const farLeft=surface(-1.35,row.next), farRight=surface(1.35,row.next)
    const u=(x-left[0]*(1-v)-farLeft[0]*v)/2.7
    if(u<0||u>1) return null
    return u+v<=1 ? left[1]*(1-u-v)+right[1]*u+farLeft[1]*v :
      right[1]*(1-v)+farLeft[1]*(1-u)+farRight[1]*(u+v-1)
  }
  const walkers=Array.from({length:12},(_,i)=>({id:'walker'+i,z:10+3*i+1.8*t,critical:i===0}))
  const animation=poses(walkers,tick,(actor,n)=>sin(n*.115+actor.z*.1))
  for(const [i,actor] of walkers.entries()){
    const z=actor.z,x=path(z)+(i%2 ? .63 : -.45),drawn=support(x,z)
    const y=drawn??ground(x,z),step=animation.poses[i].pose??0
    const body=(dx,h,wide,high,c,dz=0)=>quad([x+dx-wide,y+h,z+dz],[x+dx+wide,y+h,z+dz],
      [x+dx+wide,y+h+high,z+dz],[x+dx-wide,y+h+high,z+dz],c)
    let foot=null, surfaceY=null
    for(const side of [-1,1]){
      const dz=side*.2*step
      const supportY=support(x+side*.102,z+dz)
      const lift=Math.max(0,step*side*.105)
      const sole=(supportY??y)+lift
      if(!lift) {foot=sole; surfaceY=supportY}
      body(side*.102,sole-y,.075,.86,[.16,.19,.22],dz)
      body(side*.245,.78+side*.1*step,.056,.54,[.24,.2,.19],-side*.16*step)
    }
    body(0,.77,.21,.65,i%2?[.9,.49,.12]:[.81,.23,.11])
    body(0,1.42,.127,.24,[.25,.22,.21]);body(0,1.61,.145,.09,[.97,.72,.31])
    body(0,.93,.158,.39,[.25,.3,.36],-.16)
    const [px,py,pz]=project([x,y+1,z])
    objects.push({id:actor.id,foot,surface:surfaceY,supported:surfaceY!=null,fieldGap:drawn==null?null:drawn-ground(x,z),
      critical:!reverse&&i===0&&view==='trail',visible:pz>.55&&Math.abs(px)<1&&Math.abs(py)<1})
  }
  // Streak density is cosmetic. World rain and stored water never depend on the tier.
  const drops=Math.floor(w.rain*(quality==='low'?6:15))
  for(let i=0;i<drops;i++){
    const x=((hash(1000+i)+w.drift*.007+2)%1)*2-1
    const y=1-((hash(2000+i)+t*(.9+hash(3000+i)))%1)*2
    tri([x,y,.91],[x+.0028,y,.91],[x+w.wind*.003,y-.045,.91],[.78,.84,.9])
  }
  return {data:new Float32Array(a),w,objects,fineRows,pages,updates:animation.updates,sky:mix(palette.sky,palette.shade,w.cover)}
}
async function render(settle=true) {
  if(loss){ loss=false; draw=await renderer(true); reason='device lost' }
  if(fatal) throw Error(fatal)
  const start=performance.now(), r=scene(), built=performance.now()
  const fence=draw(r.data,r.sky,r.w,settle)
  const submitted=performance.now()
  if(fence) await fence
  state={build:'ridge-5.2.0',backend,reason,tick,quality,view,host:{...structuredClone(reader),weather:skyMode,windDrift:r.w.drift,water:r.w.water},
    graph:{passes:[{name:'landscape',output:true}]},weather:r.w,objects:r.objects,
    cpuMs:{scene:built-start,submit:submitted-built},gpuMs:null,triangles:r.data.length/18,
    fineRows:r.fineRows,reserved:r.pages.reserved,updates:r.updates}
  $('#device').textContent=backend==='webgpu'?'WebGPU · depth test':'Canvas · '+reason
  $('input').value=tick
  $('#report').textContent='Tick '+tick+' / 600  ·  '+state.triangles+' triangles  ·  '+r.updates+' pose updates  ·  '+r.w.rain.toFixed(1)+' mm/h  ·  wind '+r.w.wind.toFixed(1)+' m/s'
  return state
}
function pause(){ playing=false;$('#play').textContent='Play' }
function loop(time) {
  if(!playing) return
  advance(Math.max(0,Math.min(600,Math.floor((time-prev)*.06))))
  render(false)
  if(tick===600) pause()
  else requestAnimationFrame(loop)
}
draw=await renderer(new URLSearchParams(location.search).get('backend')==='canvas')
setup()
try { await render() }
catch(e){
  if(backend!=='webgpu') throw e
  draw=await renderer(true); loss=false; fatal=null; reason='initial frame: '+e.message
  await render()
}
$('#play').onclick=()=>{
  if(playing) return pause()
  if(tick===600) advance(0)
  prev=performance.now()-tick/.06; playing=true
  $('#play').textContent='Pause'; requestAnimationFrame(loop)
}
$('input').oninput=e=>{pause();advance(Number(e.target.value));render()}
for(const el of document.querySelectorAll('select')) el.onchange=()=>{
  pause(); const at=tick;setup({view:$('#view').value,quality:$('#tier').value,sky:$('#sky').value})
  advance(at);render()
}
window.daeonLab={
  async reset(options){pause();setup(options);await render()},
  async step(frame,settle=true){
    if(!Number.isInteger(frame.tick)||frame.tick<0||frame.tick>600) throw RangeError('tick')
    advance(frame.tick,frame.held)
    if(frame.view){
      if(!['trail','ridge','reverse'].includes(frame.view)) throw Error('view')
      view=frame.view
    }
    if(frame.quality && frame.quality!==quality) setTier(frame.quality)
    await render(settle)
  },
  inspect:()=>structuredClone(state)
}
