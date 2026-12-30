export function arrival(source,listener,height){
 const dx=source.x-listener.x,ds=source.s-listener.s,dy=source.y-listener.y
 const range=Math.hypot(dx,dy,ds)
 let blocked=false
 for(let i=1;i<9;i++){
   const q=i/9
   if(height(listener.x+dx*q,listener.s+ds*q)>listener.y+dy*q){blocked=true;break}
 }
 return {range,delay:range/330,gain:blocked?.21:1,pan:(dx*Math.cos(listener.yaw)-ds*Math.sin(listener.yaw))/(range+1)}
}
