// Fictional encounters on the elevation grid. Positions in metres, +s south.
const {hypot,sin,cos,max,min}=Math
export function visible(h,a,b) {
 for(let i=1;i<9;i++){
  const k=i/9
  if(h(a.x+(b.x-a.x)*k,a.s+(b.s-a.s)*k)>a.y+(b.y-a.y)*k)return false
 }
 return true
}
export function ecosystem(h,perches,seed=73){
 const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
 const patches=[],events=[]
 function patch(x,s){
  const y=h(x,s)
  if(y>4550||y<2150||Math.hypot(h(x+8,s)-y,h(x,s+8)-y)>8)return
  const flock=Array.from({length:7},(_,i)=>({x:x-18+i*5,s:s-37+rnd()*7,up:0,delay:i*.065}))
  patches.push({x,s,y,flock,alarm:-1,bend:0,hide:0,fear:0,run:0,
    hare:{x,s,y:y+.3},rival:{x:x+85,s:s+45,y:y+94},phase:rnd()*6,mode:'patrol',wait:0})
 }
 for(const p of perches)for(const d of [108,325,670])patch(p.x+sin(p.yaw)*d,p.s+cos(p.yaw)*d)
 for(let i=0;i<370;i++)patch(rnd()*14600-7300,rnd()*14600-7300)
 let active=[],tick=0,relief=0,lastX=Infinity,lastS=0
 const game={patches,events,energy:100,catches:0,enabled:false,signal:null,focus:null,
   get nearby(){return active},step,reset}
 function reset(){
  game.energy=100;game.catches=0;game.focus=null;relief=0;game.signal=null
  for(const p of active){p.mode='patrol';p.wait=0}
 }
 function emit(type,a){
  const e={type,x:a.x,s:a.s,y:a.y,tick}
  events.push(e);if(events.length>48)events.shift()
  game.signal=e
 }
 function step(f,sky,hunt=false,tour=false){
  tick++
  const dt=1/60,t=tick*dt,storm=sky.storm||0
  if(tick%12===1||hypot(f.x-lastX,f.s-lastS)>80){
   lastX=f.x;lastS=f.s
   const old=active
   active=patches.filter(p=>hypot(f.x-p.x,f.s-p.s)<540)
   for(const p of old)if(!active.includes(p)){p.mode='patrol';p.wait=0;p.alarm=-1;for(const m of p.flock){m.up=0;m.alert=false}p.bend=p.fear=p.run=0}
  }
  game.enabled=hunt&&!f.perched&&!f.rush&&!tour
  if(!hunt||f.perched)game.energy=100
  if(game.enabled)game.energy=max(0,game.energy-dt*(.46+.4*storm+.36*(f.effort||0)))
  relief=max(0,relief-dt)
  let nearest=240,focus=null
  for(const p of active){
   const a=p.hare,b=p.rival,d=hypot(f.x-p.x,f.s-p.s)
   p.hide=max(0,(p.until||0)-t);p.wait=max(0,p.wait-dt)
   p.bend=max(0,p.bend-dt*.75)
   if(d<6&&f.agl<5&&!f.perched)p.bend=1
   const angle=t*.105+p.phase
   if(p.mode==='patrol'){
    b.x=p.x+cos(angle)*85;b.s=p.s+sin(angle)*85
    b.y=max(p.y+70,h(b.x,b.s)+22)
    if(game.enabled&&!relief&&!p.wait&&storm<.65&&hypot(f.x-b.x,f.s-b.s,f.y-b.y)<102&&visible(h,b,f)){
     p.mode='warn';p.wait=2;relief=28;emit('warning',b)
    }
   }else{
    if(!game.enabled||storm>.72||d>230){p.mode='return';p.wait=0}
    if(p.mode==='warn'){
     b.x+=cos(angle)*dt*2;b.s+=sin(angle)*dt*2;b.y=max(h(b.x,b.s)+8,b.y+dt*1.5)
    }
    if(p.mode==='warn'&&!visible(h,b,f))p.mode='return'
    if(p.mode==='warn'&&!p.wait){
     p.mode='pass';p.wait=5
     const l=max(1,hypot(f.x-b.x,f.s-b.s))
     p.vx=(f.x-b.x)/l*29;p.vs=(f.s-b.s)/l*29;p.vy=max(-12,min(12,(f.y-b.y)/l*29))
    }
    if(p.mode==='pass'){
     b.x+=p.vx*dt;b.s+=p.vs*dt;b.y=max(h(b.x,b.s)+6,b.y+p.vy*dt)
     if(hypot(f.x-b.x,f.s-b.s,f.y-b.y)<12&&game.enabled&&visible(h,b,f)){
      game.energy=max(0,game.energy-12);emit('close',b);p.mode='return'
     }else if(!p.wait)p.mode='return'
    }
    if(p.mode==='return'){
     b.x+=(p.x+cos(angle)*85-b.x)*dt;b.s+=(p.s+sin(angle)*85-b.s)*dt
     b.y=max(h(b.x,b.s)+8,b.y+(p.y+70-b.y)*dt)
     if(hypot(b.x-p.x-85*cos(angle),b.s-p.s-85*sin(angle))<11){p.mode='patrol';p.wait=25}
    }
   }
   const q=p.flock[0]
   q.y=h(q.x,q.s)+.5+q.up
   if(p.alarm<0&&!f.perched&&hypot(q.x-f.x,q.s-f.s,q.y-f.y)<53-19*storm&&visible(h,q,f)){
    p.alarm=0;emit('flush',q)
   }
   if(p.alarm>=0){
    p.alarm+=dt
    if(p.alarm>14&&d>95)p.alarm=-1
   }
   for(let j=0;j<p.flock.length;j++){
    const m=p.flock[j],prev=p.flock[j-1]
    if(p.alarm<0)m.alert=false
    else if(!j||(prev.alert&&p.alarm>=m.delay&&hypot(prev.x-m.x,prev.s-m.s)<10))m.alert=true
    const u=m.alert?p.alarm-m.delay:0
    m.up=u>0?min(1,u/2)*max(0,min(1,(12-u)/5))*(14+12*m.delay):0
   }
   if(p.hide)continue
   const r=hypot(f.x-a.x,f.s-a.s,f.y-a.y)
   const seen=r<240-108*storm&&visible(h,a,f)
   if(seen&&r<nearest&&game.enabled){nearest=r;focus=a}
   const threat=!f.perched&&((seen&&r<38-15*storm)||r<10||(p.flock.at(-1).alert&&p.alarm>.4&&p.alarm<2))
   p.fear=min(1,max(0,p.fear+dt*(threat?3:-.65)))
   if(p.fear>.72&&!p.run){
    p.run=1;p.dir=Math.atan2(a.x-f.x,a.s-f.s)+.78
   }
   if(p.run){
    a.x+=sin(p.dir)*dt*6;a.s+=cos(p.dir)*dt*6;p.run+=dt
    if(p.run>5){p.until=t+22;p.hide=22;if(focus===a)focus=null;p.run=p.fear=0;a.x=p.x;a.s=p.s;a.y=p.y+.32;continue}
   }else{a.x=p.x+1.4*sin(.8*t+p.phase);a.s=p.s+cos(.42*t)}
   a.y=h(a.x,a.s)+.32+(p.run?.26*Math.abs(sin(t*12)):0)
   if(game.enabled&&seen&&r<5.5&&f.tuck>.22&&f.agl<5){
    game.catches++;game.energy=min(100,game.energy+38);p.until=t+60;p.hide=60;p.run=p.fear=0
    a.x=p.x;a.s=p.s;a.y=p.y+.32;emit('catch',f);focus=null;relief=18
   }
  }
  game.focus=focus
  return game.enabled&&game.energy<=0
 }
 return game
}
