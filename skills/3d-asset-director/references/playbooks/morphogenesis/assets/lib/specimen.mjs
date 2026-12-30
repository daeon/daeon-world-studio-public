import {compile} from './graph.mjs'
import {petal} from './surfaces.mjs'
import {radial} from './symmetry.mjs'
import {count} from './curves.mjs'
import {silk} from './materials.mjs'
import {gene} from './genome.mjs'
import {rhythms} from './oscillators.mjs'
export function rosette(){
 let mesh,last
 return compile({
  geometry:[[],({low=false})=>{
   if(!mesh||last!==low){mesh=petal({rows:low?8:20,cols:low?4:8});last=low}
   return mesh
  }],
  motion:[[],({time=0,wind=0,still=false})=>rhythms(time,{wind,still})],
  petals:[['motion'],({seed=1,choices=[],progress=0,petals=12,beat='arrival'},m)=>{
   const p=Math.min(1,Math.max(0,progress))
   return radial(count(petals,96)).map((angle,i)=>{
    const trait=gene(seed,i),choice=choices[i]
    return {angle,scale:.88+.16*trait,
      lift:.45*(1-p)+.07*m.swell+.05*m.sway*Math.cos(angle),
      marked:choice!==undefined,order:choice===undefined?null:i+1,
      color:choice===undefined ? .46+.05*trait:gene(seed,'choice:'+choice),
      accent:beat==='return'&&choice!==undefined}
   })
  }],
  surface:[['motion'],({wet=0},m)=>silk({wet,stretch:.5+.3*m.swell})]
 })
}
