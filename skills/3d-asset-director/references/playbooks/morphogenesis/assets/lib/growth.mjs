import {gene} from './genome.mjs'
import {count} from './curves.mjs'
export function branches({seed=1,depth=6,spread=.52,ratio=.72,progress=1}={}){
 count(depth,12)
 const result=[]
 function grow(x,y,a,len,i,id){
  const f=Math.min(1,progress*depth-i)
  if(f<=0||i>=depth)return
  const X=x+Math.cos(a)*len*f,Y=y+Math.sin(a)*len*f
  result.push({id,from:[x,y,0],to:[X,Y,0],level:i})
  for(const s of [-1,1])grow(X,Y,a+s*spread*(.8+.4*gene(seed,id+s)),len*ratio,i+1,id+s)
 }
 grow(0,0,Math.PI/2,1,0,'root')
 return result
}
