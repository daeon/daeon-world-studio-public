export const tau=2*Math.PI
export function count(n,max=4096,min=1){
 if(!Number.isInteger(n)||n<min||n>max) throw RangeError('count out of bounds')
 return n
}
export const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t)
export const sub=(a,b)=>a.map((v,i)=>v-b[i])
export const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0)
export const cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a]
export function unit(v){
 const n=Math.hypot(...v)
 if(!(n>1e-10&&Number.isFinite(n)))throw RangeError('singular frame')
 return v.map(x=>x/n)
}
export function cubic(a,b,c,d){
 return t=>mix(mix(mix(a,b,t),mix(b,c,t),t),mix(mix(b,c,t),mix(c,d,t),t),t)
}
export const profile=(waist=1)=>t=>Math.pow(Math.max(0,Math.sin(Math.PI*t)),waist)
