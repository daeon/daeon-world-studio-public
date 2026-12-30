// Seconds and metres. Reference functions, no renderer or host-state writes.
export function approach(value,target,dt,tau){
 if(![value,target,dt,tau].every(Number.isFinite)||dt<0||tau<=0)throw RangeError('time or input')
 return value+(target-value)*-Math.expm1(-dt/tau)
}
export function dip(age,impact,reduced=false){
 if(reduced||age<0||age>.6||!Number.isFinite(age+impact))return 0
 const u=age/.064
 return .08*Math.min(1,Math.max(0,impact))*u*Math.exp(1-u)
}
if(typeof process!=='undefined'&&process.argv.includes('--test')){
 const {default:assert}=await import('node:assert/strict')
 for(const fps of [24,30,60,90,120]){
  let x=0
  for(let n=0;n<fps;n++)x=approach(x,1,1/fps,.23)
  assert.ok(Math.abs(x-(1-Math.exp(-1/.23)))<1e-10)
 }
 assert.equal(dip(-1,1),0);assert.equal(dip(.064,3),.08);assert.equal(dip(.064,1,true),0)
 assert.equal(dip(.8,1),0);assert.throws(()=>approach(1,1,-1,.1))
 console.log('Response bounds, decay, comfort and frame partition verified')
}
