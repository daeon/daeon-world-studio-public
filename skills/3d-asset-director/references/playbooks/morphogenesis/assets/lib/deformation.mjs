import {pulse} from './oscillators.mjs'
// Return a point transform. Evaluate from rest coordinates to avoid drift.
export function bend({time=0,amount=.12,period=4,travel=.6,twist=0}={}){
 return ([x,y,z],u)=>{
  const a=u*twist,c=Math.cos(a),s=Math.sin(a)
  return [x,y*c-z*s,z*c+y*s+amount*u*u*pulse(time,period,-travel*u)]
 }
}
export function spring(x,v,target,dt,frequency=8){
 const a=x-target,b=v+frequency*a,e=Math.exp(-frequency*dt)
 return [target+(a+b*dt)*e,(v-frequency*b*dt)*e]
}
