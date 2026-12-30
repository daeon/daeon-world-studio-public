import {count} from './curves.mjs'
export const sphere=(p,r)=>Math.hypot(...p)-r
export function weld(a,b,k=.1){
 if(k<=0)return Math.min(a,b)
 const h=Math.max(0,Math.min(1,.5+.5*(b-a)/k))
 return b+(a-b)*h-k*h*(1-h)
}
// Gray-Scott reaction-diffusion. Periodic square domain, fixed unit step.
export function pattern(n=64,feed=.036,kill=.061){
 count(n,512,8)
 let a=new Float32Array(n*n).fill(1),b=new Float32Array(n*n),A=a.slice(),B=b.slice()
 for(let y=0;y<n;y++)for(let x=0;x<n;x++)
  if(Math.hypot(x-n/2,y-n/2)<n*.12)b[n*y+x]=1
 const clamp=x=>Math.max(0,Math.min(1,x))
 return ()=>{
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){
   const i=y*n+x,u=a[i],v=b[i],r=u*v*v
   const lap=f=>f[y*n+(x+1)%n]+f[y*n+(x+n-1)%n]+f[(i+n)%(n*n)]+f[(i+n*n-n)%(n*n)]-4*f[i]
   A[i]=clamp(u+.16*lap(a)-r+feed*(1-u))
   B[i]=clamp(v+.08*lap(b)+r-(kill+feed)*v)
  }
  ;[a,A]=[A,a];[b,B]=[B,b]
  return b
 }
}
