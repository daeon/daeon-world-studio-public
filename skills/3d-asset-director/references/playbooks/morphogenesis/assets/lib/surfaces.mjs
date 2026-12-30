import {count,cross,dot,unit,sub,tau,profile} from './curves.mjs'
// Row major, u along the spine. Weld periodic columns by index.
export function grid(fn,rows=24,cols=8,wrap=false){
 count(rows);count(cols,4096,wrap?3:1)
 const w=cols+Number(!wrap),n=w*(rows+1)
 if(n>500000)throw RangeError('mesh budget')
 const position=new Float32Array(n*3),normal=new Float32Array(n*3)
 const index=new (n>65535?Uint32Array:Uint16Array)(rows*cols*6)
 let k=0
 function triangle(a,b,c){
  index[k++]=a;index[k++]=b;index[k++]=c
  const p=i=>position.subarray(3*i,3*i+3)
  const v=cross(sub(p(b),p(a)),sub(p(c),p(a)))
  for(const id of [a,b,c])for(let j=0;j<3;j++)normal[3*id+j]+=v[j]
 }
 for(let i=0;i<=rows;i++)for(let j=0;j<w;j++){
  const p=fn(i/rows,j/cols,i)
  if(p.length!==3||!Array.from(p).every(Number.isFinite))throw RangeError('bad point')
  position.set(p,3*(i*w+j))
 }
 for(let i=0;i<rows;i++)for(let j=0;j<cols;j++){
  const a=i*w+j,b=i*w+(j+1)%w
  triangle(a,a+w,b);triangle(b,a+w,b+w)
 }
 for(let i=0;i<n;i++)normal.set(unit(normal.subarray(i*3,i*3+3)),3*i)
 return {position,normal,index,columns:w}
}
export function sweep(path,section,{rows=24,cols=10,wrap=false}={}){
 count(rows)
 const points=Array.from({length:rows+1},(_,i)=>path(i/rows))
 let side
 const frames=points.map((_,i)=>{
  const t=unit(sub(points[Math.min(rows,i+1)],points[Math.max(0,i-1)]))
  if(!side||Math.abs(dot(t,side))>.9999)side=Math.abs(t[2])<.9?[0,0,1]:[0,1,0]
  const up=unit(cross(t,side))
  side=unit(cross(up,t))
  return [side,up]
 })
 return grid((u,v,i)=>{
  const [x,y]=section(u,v),[a,b]=frames[i]
  return points[i].map((p,j)=>p+x*a[j]+y*b[j])
 },rows,cols,wrap)
}
export const tube=(path,r=u=>.05,opts={})=>sweep(path,(u,v)=>
 [r(u)*Math.cos(tau*v),-r(u)*Math.sin(tau*v)],{...opts,wrap:true})
export const ribbon=(path,width,opts={})=>sweep(path,(u,v)=>[(v-.5)*width(u),0],{...opts,wrap:false})
export function petal({length=1,width=.3,cup=.1,lift=.2,rows=20,cols=8}={}){
 const shape=profile(.75)
 return grid((u,v)=>{
  const x=2*v-1,s=.015+.985*shape(u)
  return [length*u,width*x*s,lift*u*u+cup*x*x*s]
 },rows,cols)
}
