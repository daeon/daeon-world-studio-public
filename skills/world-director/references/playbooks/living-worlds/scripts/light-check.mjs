import assert from 'node:assert/strict'
import {kelvin,fromSRGB,toSRGB,expose,adaptEV} from '../assets/lib/photometry.mjs'
import {bounce,patchFactor} from '../assets/lib/indirect-light.mjs'
import {phase,shafts,fog,composite} from '../assets/lib/volumetrics.mjs'
import {reflect,fresnel,mixReflection} from '../assets/lib/reflections.mjs'

function near(a,b) {
  assert.ok(Math.abs(a-b)<1e-10, String(a)+' should equal '+String(b))
}
const black = [0,0,0], white = [1,1,1], hdr = [1.3,.5,6]
const warm = kelvin(2300), cool = kelvin(14000)
assert.ok(warm[0] > warm[1] && warm[1] > warm[2])
assert.ok(cool[0] < cool[1] && cool[1] < cool[2])
for (let t=1000;t<=25000;t+=500) near(Math.max(...kelvin(t)),1)
const rgb = [.01,.43,.97]
toSRGB(fromSRGB(rgb),0,false).forEach((v,i)=>near(v,rgb[i]))
assert.deepEqual(expose(hdr,1),[2.6,1,12])
assert.ok(toSRGB([1e8,1e7,1e5],100).every(x=>x>=0&&x<=1))
near(adaptEV(1,2,.6),adaptEV(adaptEV(1,2,.3),2,.3))
for (const v of [NaN,Infinity,-Infinity]) assert.throws(()=>kelvin(v))
assert.throws(()=>expose([0,1],0))
assert.deepEqual(bounce(hdr,white,white,{visibility:0}),black)
assert.deepEqual(bounce(hdr,[1,0,0],white),[1.3*.25,0,0])
assert.deepEqual(bounce(hdr,[3,2,2],white,{gain:2,formFactor:2}),hdr)
near(patchFactor(1,1,1,1),4*patchFactor(1,2,1,1))
near(patchFactor(1,0,-1,1),0)

near(fog(0,.1),1)
near(phase(1,0),1/(4*Math.PI))
assert.ok(phase(1,.6)>phase(-1,.6))
const ray={distance:30,density:.03,sky:black,sun:white}
assert.deepEqual(composite(hdr,shafts({...ray,density:0})),hdr)
const shade=shafts({...ray,visibility:()=>0})
assert.deepEqual(shade.scatter,black)
for (const steps of [1,4,12,80]){
  const medium=shafts({...ray,steps})
  near(medium.transmittance,fog(ray.distance,ray.density))
  near(medium.scatter[0],phase(0,.35)*(1-medium.transmittance))
}
const nearLight=shafts({...ray,visibility:t=>t<.5?1:0})
const farLight=shafts({...ray,visibility:t=>t>.5?1:0})
assert.ok(nearLight.scatter[0]>farLight.scatter[0] && farLight.scatter[0]>0)
let samples=0
shafts({...ray,steps:1e6,visibility:()=>{samples++;return 1}})
assert.equal(samples,128)

near(fresnel(0),1)
near(fresnel(1),.04)
assert.deepEqual(reflect([2,-3,4],[0,2,0]),[2,3,4])
assert.throws(()=>reflect(white,black))
assert.deepEqual(mixReflection(hdr,white,{visibility:0}),hdr)
assert.deepEqual(mixReflection(black,white,{cosTheta:0,roughness:1,blurred:rgb}),rgb)
assert.deepEqual(mixReflection(black,white,{cosTheta:0}),white)
console.log('Light checks passed: exposure, color, bounce, directional scattering and reflection')
