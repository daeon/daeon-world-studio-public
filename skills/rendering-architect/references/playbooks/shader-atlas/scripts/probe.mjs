// Optional Playwright smoke test. Measures CPU-visible readback latency, not GPU throughput.
import {createRequire} from 'node:module'
import {kernels} from '../assets/kernels.mjs'
const {chromium}=createRequire(process.cwd()+'/probe.cjs')('playwright')
const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined})
try{
 const page=await browser.newPage()
 const result=await page.evaluate(ks=>{
  const c=document.createElement('canvas');c.width=c.height=64
  const gl=c.getContext('webgl2')
  if(!gl)throw Error('WebGL2 unavailable')
  function compile(kind,src){
   const shader=gl.createShader(kind)
   gl.shaderSource(shader,'#version 300 es\nprecision highp float;\n'+src)
   gl.compileShader(shader)
   if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(shader))
   return shader
  }
  const vs=compile(gl.VERTEX_SHADER,'void main(){gl_Position=vec4(vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.,0.,1.);}')
  return ks.map(k=>{
   const fs=compile(gl.FRAGMENT_SHADER,k.glsl+'out vec4 color;void main(){float v=sa_'+k.id+'(gl_FragCoord.xy/32.-1.,0.7);color=vec4(vec3(v),1.);}')
   const program=gl.createProgram()
   gl.attachShader(program,vs);gl.attachShader(program,fs);gl.linkProgram(program)
   if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program))
   gl.useProgram(program)
   const pixels=new Uint8Array(64*64*4)
   function run(){
    gl.drawArrays(gl.TRIANGLES,0,3)
    gl.readPixels(0,0,64,64,gl.RGBA,gl.UNSIGNED_BYTE,pixels)
   }
   run();const t=performance.now();run();const ms=performance.now()-t
   let lo=255,hi=0,hash=2166136261
   for(let i=0;i<pixels.length;i+=4){
    lo=Math.min(lo,pixels[i]);hi=Math.max(hi,pixels[i]);hash=Math.imul(hash^pixels[i],16777619)
   }
   if(gl.getError()||hi-lo<10)throw Error('Render failure '+k.id)
   gl.deleteShader(fs);gl.deleteProgram(program)
   return {id:k.id,hash:hash>>>0,lo,hi,readbackMs:ms}
  })
 },kernels)
 console.log(JSON.stringify(result))
}finally{await browser.close()}
