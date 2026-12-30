import assert from 'node:assert/strict'
import {ageSurface} from '../assets/lib/material-age.mjs'
import {lightPose,bindLightInspector} from '../assets/lib/light-inspector.mjs'
const sample={seed:'relief',x:.246,y:-.87,contact:.24,edge:.5,shelter:.8,drainage:.2}
for (const material of ['stone','marble','metal','bronze','ceramic','wood','textile','glass']) {
  const at=opts=>ageSurface({...sample,material,...opts}), dry=at()
  assert.deepEqual(dry,at())
  assert.notDeepEqual(dry,at({seed:32}))
  assert.notDeepEqual(dry,at({x:.51}))
  assert(Math.abs(at({x:0}).stain-at({x:-1e-7}).stain)<.00001)
  assert.deepEqual(at({age:0}).tint,[1,1,1])
  assert(at({contact:1}).wear>dry.wear)
  assert.equal(at({contact:1}).dust,0)
  assert.equal(at({drainage:0}).stain,0)
  assert.equal(at({shelter:0}).dust,0)
  assert(at({wetness:1}).roughness<dry.roughness)
  for(const v of [...dry.tint,dry.roughness,dry.dust,dry.wear,dry.stain,dry.patina])
    assert(v>=0&&v<=1)
}
assert.throws(()=>ageSurface({x:NaN}))
assert.throws(()=>ageSurface({material:'__proto__'}))
assert.throws(()=>lightPose(0,Infinity))
for (let deg=-360; deg<=360; deg+=15) {
  const p=lightPose(deg,deg)
  assert(p.azimuth>=0&&p.azimuth<360&&p.elevation>=1&&p.elevation<=89)
  assert(Math.abs(Math.hypot(...p.direction)-1)<1e-12)
}
const el=Object.assign(new EventTarget(),{
  style:{touchAction:'pan-y'}, tabIndex:-1,focus(){},
  getAttribute(){return null},removeAttribute(){this.tabIndex=-1},
  setPointerCapture(i){this.capture=i},hasPointerCapture(i){return this.capture===i},
  releasePointerCapture(){this.capture=null},getBoundingClientRect(){return {width:360,height:88}}
})
let calls=0
const ctl=bindLightInspector(el,p=>{calls++;p.direction[0]=88})
assert.deepEqual(ctl.get(),lightPose())
const send=(type,props)=>el.dispatchEvent(Object.assign(new Event(type,{cancelable:true}),props))
send('pointerdown',{button:0,pointerId:2,clientX:0,clientY:0})
send('pointermove',{pointerId:1,clientX:12,clientY:24})
assert.equal(calls,1)
send('pointermove',{pointerId:2,clientX:12,clientY:24})
assert.deepEqual(ctl.get(),lightPose(47,1))
send('pointercancel',{pointerId:2})
assert.equal(el.capture,null)
send('keydown',{key:'ArrowUp',shiftKey:true})
assert.equal(ctl.get().elevation,2)
send('keydown',{key:'Home'})
assert.deepEqual(ctl.get(),lightPose())
ctl.set({azimuth:-10})
assert.equal(ctl.get().azimuth,350)
send('pointerdown',{button:0,pointerId:3,clientX:0,clientY:0})
ctl.dispose();ctl.dispose()
assert.equal(el.capture,null)
assert.equal(el.style.touchAction,'pan-y')
assert.equal(el.tabIndex,-1)
send('keydown',{key:'Home'})
assert.equal(calls,5)
console.log('Surface masks, light pose, input events and teardown passed')
