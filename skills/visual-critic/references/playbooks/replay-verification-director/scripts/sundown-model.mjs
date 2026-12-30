// Small reference models. Units and success criteria belong to these experiments.
import {quantile, sweep} from './simulation-lab.mjs'

const check = (ok, message) => { if (!ok) throw new Error(message) }
const finite = x => Number.isFinite(x)
const id = x => typeof x === 'string' && x.trim().length > 0

// Project flat samples from a near edge and two receding masses through the same
// haze. A bright sky can collapse the far silhouette even at a fixed exposure.
export function imageProbe({distance, haze, exposure, albedo}) {
  check([distance,haze,exposure,albedo].every(finite) && distance>=0 && haze>=0 &&
    exposure>0 && albedo>=0 && albedo<=1, 'invalid optical inputs')
  return Math.min(1, exposure * (0.86 + (albedo - 0.86) * Math.exp(-distance*haze)))
}

export function skyline(fault=false) {
  const frames = [0, 0.006, 0.012].map(haze => {
    const at = (distance,albedo) => imageProbe({distance,haze,exposure:fault?3:1,albedo})
    const tower = Math.abs(at(60,.14)-at(100,.86))
    const lip = Math.abs(at(4,.22)-at(6,.62))
    const rival = Math.abs(at(60,.72)-at(100,.86))
    return {haze,tower,lip,rival}
  })
  return {ok:frames.every(f=>f.tower>f.rival+.1 && f.lip>.25),frames}
}

// Linear relative luminance of sRGB swatches. Test a shape-coded action separately
// from the edge contrast. No pixel statistic establishes human recognition.
export function luminance(rgb) {
  check(Array.isArray(rgb) && rgb.length===3 && rgb.every(v=>Number.isInteger(v) &&
    v>=0 && v<=255), 'expected sRGB bytes')
  return rgb.reduce((sum,value,i)=>{
    const q=value/255
    return sum+[.2126,.7152,.0722][i]*(q<=.04045?q/12.92:((q+.055)/1.055)**2.4)
  },0)
}
export function identity(fault=false) {
  const cues=[
    {action:'bank',shape:'closed',rgb:[245,217,132]},
    {action:'offer',shape:'open',rgb:[175,221,247]},
    {action:'ornament',shape:fault?'closed':'wave',rgb:fault?[40,42,46]:[182,156,128]}
  ]
  const base=luminance([40,42,46])
  const margins=cues.map(c=>Math.abs(luminance(c.rgb)-base))
  return {ok:new Set(cues.map(c=>c.shape)).size===cues.length && Math.min(...margins)>.15,margins,cues}
}

// Cardinal movement of a square body among solid cells. A visited-cell search
// to the perimeter is exact for this discrete controller, not for a mesh.
export function escape(seed,fault=false) {
  const n=11, start=60, blocked=new Set()
  let state=seed>>>0
  const random=()=>{state=(Math.imul(1664525,state)+1013904223)>>>0;return state/2**32}
  const dir=[1,-1,n,-n][seed%4]
  for(let i=0;i<n*n;i++) if(random()<.34) blocked.add(i)
  // The builder reserves one exit. The verifier sees only the final occupancy.
  for(let i=0;i<=5;i++) blocked.delete(start+i*dir)
  if(fault && seed%97===0) for(const d of [1,-1,n,-n]) blocked.add(start+d)
  const queue=[start], seen=new Set(queue)
  for(const cell of queue) {
    if(cell<n || cell>=n*(n-1) || cell%n===0 || cell%n===n-1) return true
    for(const d of [1,-1,n,-n]) {
      if(!blocked.has(cell+d) && !seen.has(cell+d)) {seen.add(cell+d);queue.push(cell+d)}
    }
  }
  return false
}
export function traps(fault=false) {
  const failed=[]
  for(let seed=1;seed<=10000;seed++) if(!escape(seed,fault)) failed.push(seed)
  return {ok:!failed.length,attempts:10000,trapped:failed.length,firstSeed:failed[0]??null}
}

// Fixed 120 Hz host. Coordinate x=0 is the lip. Grace and buffer are in ticks.
// One press, one consumption. A hem responds to a reversal in presentation only.
export function runner(c) {
  let x=-.5,y=0,vy=0,buffer=-1,lastSupport=-100,presses=0,landed=-1
  let facing=1, hem=0, speed=0, peak=0, frames=0
  return {
    step(t,dt) {
      if(t===c.press) buffer=t+4
      if(t===c.cancel) buffer=-1
      if(x<=1e-8 && y===0 && t>=c.ready) lastSupport=t
      if(!presses && buffer>=t && t-lastSupport<=3) {
        presses++; vy=4.5; buffer=-1
      }
      x+=5*dt
      if(presses || x>1e-8 || t<c.ready) {
        // Spawn just before contact for the buffer case.
        if(t>=c.ready && landed<0) {vy-=12*dt;y+=vy*dt}
        if(x>=c.gap && y<=0 && vy<0 && y>=-.05 && landed<0) {
          landed=t; y=0;vy=0
        }
      }
      if(t===48) facing=-1
    },
    present(t,fraction) {
      const dt=(t+fraction-frames)/120
      frames=t+fraction
      speed+=(80*(facing-hem)-14*speed)*dt
      hem+=speed*dt
      peak=Math.max(peak,Math.abs(hem))
      if(c.fault && t<45) x+=.004 // Deliberate display-rate-dependent root motion.
    },
    snapshot:()=>({x,y,vy,buffer,lastSupport,presses,landed,facing}),
    measure:()=>({presses,landed,settled:Number(Math.abs(hem-facing)<.02),bounded:Number(peak<1.25)})
  }
}
export function jumps(fault=false) {
  const cases=[
    ['on lip',12,-1,0,3,1,true],['last grace',15,-1,0,3,1,true],
    ['too late',16,-1,0,3,0,false],['buffer',4,-1,8,3,1,true],
    ['expired',3,-1,8,3,0,false],['cancel',4,6,8,3,0,false],
    ['forbidden',12,-1,0,5,1,false]
  ].map(([name,press,cancel,ready,gap,count,land])=>({name,press,cancel,ready,gap,count,land,fault}))
  const records=sweep(runner,cases,{tickHz:120,ticks:180,interval:1},[30,60,90,120])
  const failures=records.filter(r=>r.firstMismatch!==null || r.metricChanges.length ||
    r.metrics.presses!==r.c.count || (r.metrics.landed>=0)!==r.c.land ||
    !r.metrics.settled || !r.metrics.bounded)
  return {ok:!failures.length,runs:records.length,divergences:failures.length,
    first:failures.length?{name:failures[0].c.name,hz:failures[0].hz,tick:failures[0].firstMismatch}:null,records}
}

// Explicitly include people who did not reach the second attempt.
export function transfer(rows,windowSeconds=60) {
  check(Array.isArray(rows) && rows.length && finite(windowSeconds) && windowSeconds>0,'bad observation window')
  const people=new Set()
  let independent=0, prompted=0, dropped=0
  for(const r of rows) {
    check(id(r.id) && !people.has(r.id) && finite(r.seconds) && r.seconds>=0 &&
      ['quit','miss','hint','transfer'].includes(r.result),'invalid observation')
    people.add(r.id)
    if(r.result==='quit') dropped++
    if(r.result==='hint') prompted++
    if(r.result==='transfer' && r.seconds<=windowSeconds) independent++
  }
  return {participants:rows.length,independent,prompted,dropped,share:independent/rows.length}
}
export function lesson(fault=false) {
  const summary=transfer(['transfer','transfer','transfer','quit'].map((result,i)=>
    ({id:'fixture-'+i,seconds:10+15*i,result:fault&&i===1?'hint':result})))
  return {ok:summary.share>=.75,...summary}
}

export function town(fault=false) {
  const layouts=[]
  for(const fixed of [false,true]) for(const night of [false,true]) {
    const save=JSON.stringify({repairs:fixed?['east']:[]})
    const scene=new Set()
    function stream(district) {
      const earned=JSON.parse(save).repairs.includes(district)
      if(night) scene.add(district+' lamp')
      if(earned || (fault&&night)) scene.add(district+' working mill')
      if(earned && !night) scene.add(district+' potter')
    }
    stream('west');stream('east')
    const first=[...scene]
    stream('east')
    const correct=scene.size===first.length && scene.has('east working mill')===fixed &&
      !scene.has('west working mill') && scene.has('east potter')===(fixed&&!night)
    layouts.push({fixed,night,first,correct})
  }
  return {ok:layouts.every(c=>c.correct),layouts}
}
export function clock(fault=false) {
  function play(early,restore) {
    let state={day:true,events:0,offers:['market','shelter']}
    for(let t=0;t<=12;t++) {
      if(state.day && (t===early || t===10)) {
        state.before=state.offers[0];state.at=t;state.day=false;state.events++
        if(!fault) state.offers=['roof','shelter']
      }
      if(restore===t) state=JSON.parse(JSON.stringify(state))
    }
    return state
  }
  const states=[8,10,11,null].map(t=>play(t,10))
  return {ok:states.every((s,i)=>s.at===(i===0?8:10) && s.before==='market' && s.events===1 && !s.day && s.offers.includes('roof') &&
    !s.offers.includes('market') && s.offers.includes('shelter')),states}
}

export function decision(legs) {
  check(Array.isArray(legs)&&legs.length,'empty ladder')
  const result=[]
  let future
  for(const {bank,win,salvage,cost,p} of legs.slice().reverse()) {
    check([bank,win,salvage,cost,p].every(finite) && p>=0 && p<=1 && cost>=0 &&
      bank>=0 && salvage>=0 && win>=0,'invalid payout')
    check(future===undefined || win===result[0].bank,'broken ladder')
    const success=future??win
    const push=p*success+(1-p)*salvage-cost
    check(finite(push),'overflow')
    future=Math.max(push,bank)
    result.unshift({bank,push,best:future,choice:push>bank?'push':push<bank?'bank':'tie'})
  }
  return result
}
export function purse(fault=false) {
  const policies=[.3,.8].map(p=>decision([
    {bank:100,win:170,salvage:40,cost:fault?200:5,p},
    {bank:170,win:250,salvage:55,cost:12,p}
  ]))
  return {ok:policies[0][0].choice==='bank' && policies[1][0].choice==='push',policies}
}

// Evaluate complete, consecutive frame intervals in ms. Retain each contiguous
// minute to expose a slowing tail even if the pooled percentile looks fine.
export function pacing({build,device,run,quality,targetHz,intervals}) {
  check([build,device,run,quality].every(id)&&finite(targetHz)&&targetHz>0&&targetHz<=1000 &&
    Array.isArray(intervals)&&intervals.length>=2,'missing trace metadata')
  const budget=1000/targetHz, buckets=[]
  let ms=0
  for(const dt of intervals) {
    check(finite(dt)&&dt>0&&dt<=60000,'invalid interval or interrupted trace')
    const bucket=Math.floor(ms/60000)
    ;(buckets[bucket]??=[]).push(dt)
    ms+=dt
  }
  check(ms>=1200000-.001,'need at least 20 minutes')
  const summarize=xs=>({frames:xs.length,p95:quantile(xs,.95),p99:quantile(xs,.99),
    late:xs.filter(x=>x>budget*1.05).length/xs.length, worst:xs.reduce((a,b)=>Math.max(a,b))})
  const minutes=buckets.map(summarize)
  return {build,device,run,quality,targetHz,ms,budget,minutes,overall:summarize(intervals),
    within:minutes.every(x=>x.late<=.05 && x.worst<=budget*3)}
}
export function endurance(fault=false) {
  const intervals=Array.from({length:75000},(_,i)=>fault&&i>=71250?24:16)
  const {within,minutes,overall}=pacing({build:'fixture',device:'synthetic',run:'repeat',quality:'low',targetHz:60,intervals})
  return {ok:within,overall,slowestMinute:Math.max(...minutes.map(x=>x.p95))}
}

export function hitTest(width,height,actions,minSize=44) {
  check([width,height,minSize].every(x=>finite(x)&&x>0) && Array.isArray(actions)&&actions.length,'invalid viewport')
  const issues=[], names=new Set()
  for(const [i,a] of actions.entries()) {
    check(id(a.id) && !names.has(a.id) && [a.x,a.y,a.w,a.h].every(finite) && a.w>0&&a.h>0,'invalid target')
    names.add(a.id)
    if(a.x<0||a.y<0||a.x+a.w>width||a.y+a.h>height) issues.push(a.id+' clipped')
    if(Math.min(a.w,a.h)<minSize) issues.push(a.id+' small')
    for(const b of actions.slice(0,i)) {
      if(Math.max(a.x,b.x)<Math.min(a.x+a.w,b.x+b.w)&&Math.max(a.y,b.y)<Math.min(a.y+a.h,b.y+b.h))
        issues.push(a.id+' overlaps '+b.id)
    }
  }
  return issues
}
export function touch(fault=false) {
  const views=[[320,640],[640,320]].map(([w,h])=>{
    const actions=[{id:'accept',x:w-72,y:h-72,w:56,h:56},{id:'cancel',x:fault?w-90:16,y:h-72,w:56,h:56}]
    return {w,h,issues:hitTest(w,h,actions)}
  })
  return {ok:views.every(v=>!v.issues.length),views}
}
