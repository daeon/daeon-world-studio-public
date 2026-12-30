import {vertex,fragment} from './hall.mjs'
import {kelvin,toSRGB} from './lib/photometry.mjs'
import {bounce} from './lib/indirect-light.mjs'
import {ageSurface} from './lib/material-age.mjs'
import {verticalFov} from './lib/optics.mjs'
import {bindLightInspector} from './lib/light-inspector.mjs'
import {interpolateShot} from './lib/cinematography.mjs'
import {capturePNG} from './lib/photography.mjs'
import {tiers} from './lib/quality.mjs'
import {composite,shafts} from './lib/volumetrics.mjs'
import {mixReflection} from './lib/reflections.mjs'
const $=id=>document.getElementById(id)
const canvas=$('view')
const val=id=>Number($(id).value), on=id=>$(id).checked
tiers.forEach((tier,i)=>$('quality').add(new Option(tier.name,i)))
$('quality').value='2'
function createRenderer(canvas){
  const gl=canvas.getContext('webgl2',{antialias:false,alpha:false,preserveDrawingBuffer:true})
  if(!gl) return relief(canvas)
  const program=gl.createProgram()
  for(const [type,src] of [[gl.VERTEX_SHADER,vertex],[gl.FRAGMENT_SHADER,fragment]]){
    const s=gl.createShader(type)
    gl.shaderSource(s,src)
    gl.compileShader(s)
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s))
    gl.attachShader(program,s);gl.deleteShader(s)
  }
  gl.linkProgram(program)
  if(!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program))
  const locations=new Map()
  function loc(k){
    if(!locations.has(k))locations.set(k,gl.getUniformLocation(program,k))
    return locations.get(k)
  }
  return {
    mode:'WebGL2',
    draw(data){
      gl.viewport(0,0,canvas.width,canvas.height)
      gl.useProgram(program)
      gl.uniform2f(loc('size'),canvas.width,canvas.height)
      for(const [k,x] of Object.entries(data)){
        if(Array.isArray(x))gl.uniform3fv(loc(k),x)
        else if(typeof x==='boolean'||k==='steps')gl.uniform1i(loc(k),Number(x))
        else gl.uniform1f(loc(k),x)
      }
      gl.drawArrays(gl.TRIANGLES,0,3)
    },
    dispose(){gl.deleteProgram(program)}
  }
}
// An intentionally inexpensive tile study for devices unable to create WebGL2.
function relief(canvas){
  const g=canvas.getContext('2d')
  if(!g)throw Error('Canvas is unavailable')
  return {mode:'2D',dispose(){},draw(d){
    const w=canvas.width,h=canvas.height,r=Math.min(w,h)/9
    const rgb=x=>'rgb('+toSRGB(x,d.ev).map(n=>Math.round(255*n)).join(',')+')'
    g.fillStyle='#10202a';g.fillRect(0,0,w,h)
    const air=shafts({sun:d.color,density:d.shafts ? .048 : 0,distance:8,steps:4,cosTheta:d.sun[2]})
    for(let i=-7;i<=7;i++)for(let j=-6;j<=6;j++){
      g.save();g.translate(w/2+i*2*r,h/2+j*2*r)
      for(let k=0;k<16;k++){
        const a=k*Math.PI/8+d.time*.05
        const dot=Math.max(0,.58*d.sun[2]+.81*(Math.cos(a)*d.sun[0]+Math.sin(a)*d.sun[1]))
        const base=d.color.map((x,c)=>[.045,.4,.39][c]*d.patina[c]*(.19+dot*x*2+(d.bounced?d.fill[c]:0)))
        const lit=mixReflection(base,d.color,{cosTheta:1-dot,roughness:d.rough,visibility:d.reflection?d.wet:0})
        const l=k%2?r*.68:r
        g.beginPath();g.moveTo(0,0)
        g.lineTo(Math.cos(a)*l,Math.sin(a)*l)
        g.lineTo(Math.cos(a+Math.PI/8)*(k%2?r:r*.68),Math.sin(a+Math.PI/8)*(k%2?r:r*.68))
        g.closePath();g.fillStyle=rgb(composite(lit,air));g.fill()
        g.strokeStyle='#e8ab5b';g.lineWidth=r*.01;g.stroke()
      }
      g.restore()
    }
  }}
}
let renderer=createRenderer(canvas),time=0,last=0,frame=0,pose
const home={azimuth:245,elevation:20}
const inspector=bindLightInspector(canvas,p=>{pose=p;request()},home)
const a={eye:[0,1.56,0],target:[-1.3,1.29,-10],fov:verticalFov(18)}
const b={eye:[0,.54,-4.6],target:[-3.1,1.68,-12],fov:verticalFov(23)}
function sample(){
  const tier=tiers[val('quality')],wet=val('wet')/100
  const shot=interpolateShot(a,b,val('move')/100)
  const mat=ageSurface({wetness:wet,drainage:.7,material:'stone',contact:.52})
  const sun=pose.direction,color=kelvin(val('temp'))
  const fill=bounce(color.map(c=>6*c),[.26,.55,.51],[1,1,1],{formFactor:.25,visibility:Math.max(0,-sun[0])})
  return {sun,color,fill,patina:mat.tint,ev:val('ev'),time,wet,rough:mat.roughness,steps:tier.samples,
    fov:shot.fov,pitch:Math.atan2(shot.target[1]-shot.eye[1],shot.eye[2]-shot.target[2]),
    yaw:Math.atan2(shot.target[0],shot.eye[2]-shot.target[2]),height:shot.eye[1],travel:-shot.eye[2],
    lens:.018,bounced:on('bounce'),shafts:on('air'),reflection:on('reflection')&&tier.reflectionScale>0}
}
function request(){if(!frame)frame=requestAnimationFrame(draw)}
function draw(now){
  frame=0
  if(on('motion')&&last)time+=Math.min(.1,(now-last)/1000)
  last=on('motion')?now:0
  const tier=tiers[val('quality')],box=canvas.getBoundingClientRect()
  const scale=Math.min(devicePixelRatio,2,1600/Math.max(1,box.width,box.height))*tier.scale
  const w=Math.max(1,Math.round(box.width*scale)),h=Math.max(1,Math.round(box.height*scale))
  if(w!==canvas.width||h!==canvas.height){canvas.width=w;canvas.height=h}
  renderer.draw(sample())
  for(const [k,u] of [['ev',' EV'],['temp',' K'],['wet','%'],['move','%']]) $(k+'Val').value=val(k)+u
  $('note').textContent=renderer.mode+' · '+w+' × '+h+' · '+Math.round(pose.azimuth)+'° / '+Math.round(pose.elevation)+'°'
  $('air').disabled=tier.samples===0
  $('reflection').disabled=tier.reflectionScale===0
  if(on('motion'))request()
}
if(renderer.mode==='2D'){
  $('info').textContent='WebGL2 unavailable. Drag to relight a 2D tile relief.'
  $('move').disabled=true
  $('motion').parentElement.lastChild.textContent=' Rotate tiles'
}
document.querySelector('aside').addEventListener('input',request)
$('reset').onclick=()=>{
  for(const input of document.querySelectorAll('input')){
    if(input.type==='range')input.value=input.defaultValue
    else input.checked=input.defaultChecked
  }
  $('quality').value='2';time=last=0;inspector.set(home)
}
$('save').onclick=async()=>{
  $('save').disabled=true
  let off
  try{
    const data=sample(),factor=1920/Math.max(canvas.width,canvas.height)
    const image=await capturePNG({width:Math.max(1,Math.round(canvas.width*factor)),height:Math.max(1,Math.round(canvas.height*factor)),
      render(target){
        off=renderer.mode==='WebGL2'?createRenderer(target):relief(target)
        if(off.mode!==renderer.mode)throw Error('No matching capture context')
        off.draw(data)
      }})
    const a=document.createElement('a')
    a.href=URL.createObjectURL(image);a.download='Gallery-of-light.png';a.click()
    setTimeout(()=>URL.revokeObjectURL(a.href),30000)
  }catch(e){$('info').textContent='Still unavailable. '+e.message}
  finally{off?.dispose();$('save').disabled=false}
}
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();$('info').textContent='Restoring the graphics context…'})
canvas.addEventListener('webglcontextrestored',()=>{renderer=createRenderer(canvas);$('info').textContent='Drag to relight the hall.';request()})
new ResizeObserver(request).observe(canvas)
