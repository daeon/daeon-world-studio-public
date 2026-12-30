// View-only route memory. Positions are projected metres, time is host simulation time.
const clamp=x=>Math.min(1,Math.max(0,x))
export function crossing(distance,width,speed,latency,ready){
 if(![distance,width,speed,latency].every(Number.isFinite)||width<=0||latency<0)throw RangeError('crossing')
 const t=clamp(.5+distance/(2*width))
 return {prepare:Math.abs(distance)<=width+Math.abs(speed)*latency,blend:ready?t*t*(3-2*t):0}
}
export function routeMemory(profile){
 if(!['flight','courier'].includes(profile))throw RangeError('profile')
 const step=profile==='flight'?45:3
 const pages=new Map()
 let page,previous,clock=0
 function sample(place,x,y,time,hazard=false){
  if(!place||![x,y,time].every(Number.isFinite))return
  const changed=page?.place!==place
  if(changed){
   page=pages.get(place)
   if(!page){
    if(pages.size>=20)pages.delete(pages.keys().next().value)
    page={place,points:[],marks:[],reunions:0,scout:'alongside',next:0}
    pages.set(place,page)
   }
  }
  const reset=changed||time<previous
  const dt=reset?0:time-previous
  previous=time
  clock+=dt
  const a=page.points.at(-1)
  const delta=a?Math.hypot(x-a.x,y-a.y):Infinity
  if(reset||delta>step*16){
   page.points.length=0
   page.scout='alongside'
   page.next=clock+3
  }else if(delta<step)return
  const point={x,y,t:clock}
  page.points.push(point)
  if(page.points.length>128)page.points.shift()
  const origin=page.marks[0]??point
  const separation=Math.hypot(x-origin.x,y-origin.y)/step
  if(!page.marks.length)page.marks.push(point)
  if(separation>7&&page.scout==='alongside'&&clock>=page.next&&!hazard){
   page.scout='waiting'
   page.marks[1]=point
  }
  if(separation<3&&page.scout==='waiting'&&!hazard){
   page.scout='alongside'
   page.reunions++
   page.next=clock+12
   page.flash=clock
  }
 }
 function view(){
  if(!page)return null
  const points=page.points.slice(),end=points.at(-1),start=page.marks[0]
  const range=Math.hypot(start.x-end.x,start.y-end.y)
  const blend=crossing(range-5*step,4*step,0,0,true).blend
  const bird=page.scout==='waiting'?start:end
  const marks=page.marks.filter((m,i)=>!i||clock-m.t<120)
  const all=[...points,...marks]
  const xs=all.map(p=>p.x),ys=all.map(p=>p.y)
  const left=Math.min(...xs),top=Math.min(...ys),w=Math.max(...xs)-left,h=Math.max(...ys)-top
  const scale=Math.min(262/Math.max(step,w),122/Math.max(step,h))
  const project=p=>[+(160+(p.x-left-w/2)*scale).toFixed(2),+(88+(p.y-top-h/2)*scale).toFixed(2)]
  return {place:page.place,profile,blend,scout:page.scout,reunions:page.reunions,
   recent:clock-page.flash<4,range:Math.round(range),points:points.map(project),
   marks:marks.map(project),bird:project(bird),end:project(end)}
 }
 return {sample,view,get recent(){return !!page&&clock-page.flash<4}}
}
// Use the same coordinates in both representations. Ornament is never a route instruction.
export function textile(v,woven=true){
 if(!v)return '<p>Travel a little way to start your thread.</p>'
 const [x,y]=v.bird
 const style=woven?v.blend:0
 const line=v.points.join(' ')
 const ink=style>.5?'#7ce4cf':'#f4c275'
 const diamonds=Array.from({length:19},(_,i)=>'<path transform="translate('+(16+i*16)+' 0)" d="M-5 10l5 -4 5 4 -5 4Z M-5 166l5 -4 5 4 -5 4Z"/>').join('')
 const label=String(v.place).replace(/[&<>"']/g,'')
 const bird='<g transform="translate('+x+' '+(y-10)+')"><path fill="#fff0c2" d="M-13 -5 Q-6 -6 0 0 Q6 -6 13 -5 L5 -1 0 5 -5 -1Z"/><circle r="2" fill="#b33e38"/></g>'
 return '<svg role="img" aria-label="Recent path in '+label+', ring at origin and dot at current position" viewBox="0 0 320 176" style="display:block;width:100%;height:auto;max-height:36vh;background:#132937;border-radius:12px">'+
 '<rect x="6" y="6" width="308" height="164" rx="6" fill="none" stroke="#da9957" stroke-opacity=".5"/>'+
 '<g fill="'+ink+'" opacity="'+(.15+.85*style)+'">'+diamonds+'</g>'+
 '<polyline points="'+line+'" fill="none" stroke="#bd513f" stroke-linejoin="round" stroke-width="'+(3+style*4)+'"/>'+
 '<polyline points="'+line+'" fill="none" stroke="'+ink+'" stroke-width="2" stroke-dasharray="'+(woven?'5 2':'none')+'"/>'+
 v.marks.map(([a,b],i)=>'<circle cx="'+a+'" cy="'+b+'" r="'+(i?4:8)+'" fill="none" stroke="#f3c376" stroke-width="2"/>').join('')+
 '<circle cx="'+v.end[0]+'" cy="'+v.end[1]+'" r="4" fill="white"/>'+bird+'</svg>'+
 '<p style="font-size:1rem;line-height:1.45">'+label+' · '+v.range+' m from the first stitch. '+(v.scout==='waiting'?'The bird waits by the first ring. Return to bring it alongside.':v.reunions?'Together again · '+v.reunions+' returns.':'The bird follows your thread.')+'</p>'
}

// Preserve transport on reversal. Only ambience may yield to attention cues.
export function mixMoment(time,period,hazard,reunion){
 if(!Number.isFinite(time)||!Number.isFinite(period)||period<=0)throw RangeError('transport')
 return {phase:((time%period)+period)%period,ambience:hazard?.55:reunion?.78:1,warning:1}
}
