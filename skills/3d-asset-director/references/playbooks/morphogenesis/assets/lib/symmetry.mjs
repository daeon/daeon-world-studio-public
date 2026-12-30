import {count,tau} from './curves.mjs'
export const radial=(n,phase=0)=>Array.from({length:count(n)},(_,i)=>phase+tau*i/n)
export const phyllotaxis=(n,r=1)=>radial(n).map((_,i)=>{
 const a=i*Math.PI*(3-Math.sqrt(5)),d=r*Math.sqrt((i+.5)/n)
 return [d*Math.cos(a),d*Math.sin(a),0]
})
export function mirror(mesh,axis=1){
 count(axis,2,0)
 const {position,normal,index}=structuredClone(mesh)
 for(let i=axis;i<position.length;i+=3){position[i]*=-1;normal[i]*=-1}
 for(let i=0;i<index.length;i+=3)[index[i],index[i+1]]=[index[i+1],index[i]]
 return {...mesh,position,normal,index}
}
