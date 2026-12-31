// Synthetic host, measured presentation channels and separate acceptance checks.
// Run directly for a sweep. Importing never writes files or starts a clock.
import {existsSync, readFileSync, writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import * as view from './cinematic-model.mjs';

const hz = 120, end = 360;
const ids = ['gaze','reversal','zoom','warp','seam','contact','handoff','marker',
             'weave','history','lens','story','audio','interrupt','comfort','quality'];
const finite = Number.isFinite, abs = Math.abs, len = Math.hypot;
const diff = (a,b) => len(...a.map((x,i) => x-b[i]));
const options = ['portrait','low','reduced','interrupt','reverse','warp'];
export const sampleConfig = Object.freeze({
  rate:60, portrait:true, low:false, reduced:false, interrupt:true, reverse:true, warp:true
});
export function configurations() {
  return [30,60,120].flatMap(rate => Array.from({length:64},(_,mask) =>
    Object.fromEntries([['rate',rate], ...options.map((k,i) => [k,!!(mask & (1<<i))])])));
}
function valid(c) {
  if (![30,60,120].includes(c.rate) || !options.every(k => typeof c[k] === 'boolean'))
    throw new TypeError('incomplete configuration');
}
const actionTick = 119, releaseTick = 275;
const events = [{id:'gate',tick:actionTick},{id:'release',tick:releaseTick}];
const cuts = [{id:'wheel',first:42,end:222},{id:'arch',first:10,end:191}];
const rain = [{at:36,amount:.55},{at:240,amount:.18}];

// One tape per input pair, independent of presentation. No camera-side state writes.
export function hostTape(c) {
  valid(c);
  let x=0, z=0;
  const tape=[];
  for(let tick=0; tick<=end; tick++) {
    const ramp=Math.max(0,Math.min(1,(tick-36)/60,(240-tick)/60));
    const speed=1+(c.warp? 7:1)*ramp;
    const yaw=(tick<204 ? .08 : c.reverse ? -.16 : .13);
    x+=Math.sin(yaw)*speed/hz;
    z+=Math.cos(yaw)*speed/hz;
    tape.push(Object.freeze({tick,x,z,yaw,speed,gate:tick>=actionTick,
      driver:tick<releaseTick?'hand':'mount',warning:tick>=200 && tick<228}));
  }
  return Object.freeze(tape);
}

function surroundings(s,c) {
  const t=s.tick/hz;
  const width=c.portrait?390:844, height=c.portrait?844:390;
  const eye=[s.x,1.6,s.z];
  const aperture=[s.x+Math.sin(s.yaw+.06)*8,1.85,s.z+Math.cos(s.yaw+.06)*8];
  const support={origin:[2+.3*t,1+.1*Math.cos(t),3],yaw:.25*t};
  const receiver={origin:[1.5,1,3.1],yaw:-.4};
  return {eye,width,height,aperture,support,receiver};
}
const pad=[.31,.04,-.12];
// Switch once, on a host tick that some display schedules never sample.
function received(tape,c) {
  const {support,receiver}=surroundings(tape[releaseTick],c);
  const local=view.transfer(pad,support,receiver);
  const velocity=view.pointVelocity(view.attach(pad,support),support,
    [.3,-.1*Math.sin(releaseTick/hz),0],.25);
  return tick => view.attach(local,{...receiver,
    origin:receiver.origin.map((x,i)=>x+velocity[i]*(tick-releaseTick)/hz)});
}

// Readouts represent a slate of independent probes sampled against the same clock.
// They are not pixels, speaker output, captured gameplay or a hardware benchmark.
export function present(c, tape=hostTape(c)) {
  valid(c);
  const step=hz/c.rate, frames=[], receiving=received(tape,c);
  let previous;
  for(let tick=0; tick<=end; tick+=step) {
    const s=tape[tick], a=surroundings(s,c);
    const {eye,width,height,aperture,support}=a;
    const bearing=Math.atan2(aperture[0]-eye[0],aperture[2]-eye[2]);
    const manual=tick>=204 && tick<240;
    const yaw=view.lookAhead({heading:s.yaw,bearing,limit:.05,weight:c.reduced?0:.6,manual});
    const optical=view.lens({base:1,spread:.42,speed:(s.speed-1)/7,dt:step/hz,previous,reduced:c.reduced});
    previous=optical.fov;
    const camera={eye,yaw,fov:optical.fov,width,height};
    const target=view.project(aperture,camera);
    const visible=view.project(aperture,camera,tick>=80 && tick<140?4:null);
    const scale=c.low || (tick>=212 && tick<220) ? .5 : 1;
    const foreground=view.project([.2,0,2],{...camera,eye:[0,0,0],yaw:0});
    const background=view.project([.8,0,8],{...camera,eye:[0,0,0],yaw:0});
    const shot=view.shotAt(cuts,tick);
    const edge=shot.id==='wheel'? .2+.001*(shot.local-42):.38+.001*(shot.local-10);
    const grip=view.attach(pad,support);
    const carried=s.driver==='hand'?grip:receiving(tick);
    const installed=tick<156?0:156;
    const shift=view.refractOffset({coverage:tick<60?0:1,surface:4,source:tick<100?2:6,
        displaced:tick>=180 && tick<232?1:6,u:.5,delta:c.low?0:.01});
    const apertureMargin=Math.min(target[0],width-target[0],target[1],height-target[1]);
    const optional=tick>=72 && tick<(c.interrupt?144:192);
    const evidence=shot.id==='wheel' && shot.local>=90 && !s.gate ? 1 : s.gate?2:0;
    const cueSize=s.warning ? Math.max(12,16*scale):0;
    frames.push({tick,host:{...s},margin:apertureMargin,yaw,
      zoom:[foreground[0],background[0]],fov:optical.fov,accent:optical.accent,edge,
      pad:grip,carried,drivers:[s.driver],marker:visible?visible.slice(0,2):null,
      coverage:view.stripe(.021*tick, (c.low?8:4),.32),
      wear:view.patina({installed},rain,tick),shift,evidence,
      sounds:view.onsets(events,tick-step,tick),insert:optional,
      roll:c.reduced?0:.06*Math.sin(tick/20),cueSize});
  }
  return frames;
}

// Faults alter only the observed signal. No fault selector enters the oracle.
// Each tuple holds a human question, a failure mode and a check for a real take.
export const probes = {
  gaze:['Gaze tracking','The exit leaves the safe frame.','Compare both sides of the opening on the last usable turn.'],
  reversal:['Steering reversal','A prior gaze target wins over active steering.','Check the accepted heading first. Then compare time to reacquire with a manual view.'],
  zoom:['Optical zoom','The near mark shifts relative to its collinear far partner.','Separate a lens change from camera travel. A lean should reveal parallax.'],
  warp:['Warp acceleration','An accent persists while the lens is still.','Compare ramp, hold and release without changing the travel control.'],
  seam:['Cut registration','A moving edge jumps at the splice.','Turn off blur and inspect tangent, scale and direction on both sides.'],
  contact:['Support contact','The loaded pad slides on its moving support.','Watch a side view and check the deformed contact in support coordinates.'],
  handoff:['Object transfer','The lamp snaps on the receiving frame.','Check the first sample after release and the number of drivers.'],
  marker:['Marker occlusion','The contact label points through an obstruction.','Hide a blocked contact. A compass bearing may legitimately persist.'],
  weave:['Surface stability','Unfiltered threads flash at distance.','Pan at an angle. Compare mean coverage and a static reference.'],
  history:['Material history','A new part inherits damage from before installation.','Check a neighbour that survived the repair and ask whether the insert was reused.'],
  lens:['Lens boundary','A displaced sample pulls a foreground edge into glass.','Compare clean colour and both depths near a straight edge.'],
  story:['Silent evidence','The image loses the consequence of the action.','Ask a new observer what changed and why. A visible cue alone cannot answer that.'],
  audio:['Sound continuity','An edit plays the release twice.','Listen through the splice and measure delivered onset against the committed event.'],
  interrupt:['Interrupted direction','The authored view lingers after its exit.','Try skip, interruption and normal completion. Verify listener and input recovery.'],
  comfort:['Reduced motion','Secondary roll exceeds the chosen limit.','Check the quiet view with a person. The warning must still be available.'],
  quality:['Quality change','A warning shrinks below its useful size.','Check the first downgraded frame and warm recovery on a physical device.']
};
const inRange=(t,start,end) => t>=start && t<end;
const changes={
  gaze(f){if(inRange(f.tick,44,80)) f.margin=-4;},
  reversal(f){if(inRange(f.tick,204,220)) f.yaw=.08;},
  zoom(f){if(inRange(f.tick,60,140)) f.zoom=[f.zoom[0]+6,f.zoom[1]];},
  warp(f){if(inRange(f.tick,112,180)) f.accent=.44;},
  seam(f){if(f.tick>=180) f.edge+=.05;},
  contact(f){if(inRange(f.tick,236,268)) f.pad=[...f.pad.slice(0,2),f.pad[2]+.04];},
  handoff(f){if(inRange(f.tick,releaseTick,300)) f.carried=f.carried.map((x,i)=>i===0?x+.09:x);},
  marker(f){if(inRange(f.tick,80,140)) f.marker=[224,399];},
  weave(f){if(inRange(f.tick,140,240)) f.coverage=Number((f.tick*.021)%1<.32);},
  history(f){if(f.tick>=156) f.wear+=.55;},
  lens(f){if(inRange(f.tick,180,232)) f.shift=.01;},
  story(f){if(inRange(f.tick,actionTick,180)) f.evidence=0;},
  audio(f){if(f.sounds.includes('release')) f.sounds=[...f.sounds,'release'];},
  interrupt(f,c){if(inRange(f.tick,c.interrupt?144:192,208)) f.insert=true;},
  comfort(f){if(inRange(f.tick,68,120)) f.roll=.2;},
  quality(f){if(inRange(f.tick,212,220)) f.cueSize=6;}
};

export function disturb(frames,id,c) {
  if (!ids.includes(id)) throw new RangeError('unknown probe');
  return frames.map(source => {
    const frame={...source};
    changes[id](frame,c);
    return frame;
  });
}

// Analytic witnesses deliberately do not call the presentation helpers.
function witness(t) {
  const seconds=t/hz, a=seconds/4, x=.31*Math.cos(a)-.12*Math.sin(a);
  const z=-.31*Math.sin(a)-.12*Math.cos(a);
  return {p:[2+.3*seconds+x,1.04+.1*Math.cos(seconds),3+z],
          v:[.3+.25*z,-.1*Math.sin(seconds),-.25*x]};
}
function expected(c,s,prior) {
  const t=s.tick, w=c.portrait?390:844, h=c.portrait?844:390;
  const manual=inRange(t,204,240), focus=c.reduced||manual?0:.036;
  const fov=c.reduced?1:1+.06*(s.speed-1);
  const rate=!prior||c.reduced?0:(s.speed-prior.speed)*.06*c.rate;
  const bearing=.06-focus, focal=h/2/Math.tan(fov/2);
  const screen=[w/2+Math.tan(bearing)*focal,h/2-.25*focal/(8*Math.cos(bearing))];
  const release=witness(releaseTick), grip=witness(t).p;
  const carried=t<releaseTick?grip:release.p.map((x,i)=>x+release.v[i]*(t-releaseTick)/hz);
  const sounds=events.filter(e=>e.tick>(prior?.tick??-1) && e.tick<=t).map(e=>e.id);
  return {t, w,h, fov, screen, focal, grip, carried, sounds, manual, accent:Math.min(1,abs(rate)/1.6)};
}

const list=(a,n) => Array.isArray(a) && a.length===n && Array.from(a).every(finite);
const same=(a,b) => a.length===b.length && b.every((x,i)=>a[i]===x);
function checkShape(f,s) {
  if(!f || f.tick!==s.tick || !f.host || Object.keys(s).some(k=>f.host[k]!==s[k]))
    throw new Error('unaligned host or frame at tick '+s.tick);
  if(![f.margin,f.yaw,f.fov,f.accent,f.edge,f.coverage,f.wear,f.shift,
       f.evidence,f.roll,f.cueSize].every(finite) || !list(f.zoom,2) || !list(f.pad,3) ||
     !list(f.carried,3) || !(f.marker===null||list(f.marker,2)) ||
     !Array.isArray(f.drivers) || !Array.isArray(f.sounds) || typeof f.insert!=='boolean')
    throw new TypeError('incomplete observation at tick '+s.tick);
}
function residuals(f,s,x,c) {
  const {t,w,h,fov,screen,focal,grip,carried,sounds,manual,accent}=x;
  const margin=Math.min(screen[0],w-screen[0],screen[1],h-screen[1]);
  const expectedZoom=w*.5+focal*.1;
  const blocked=inRange(t,80,140);
  const expectedWear=inRange(t,36,156) ? .55 : t>=240 ? .18 : 0;
  const insert=inRange(t,72,c.interrupt?144:192);
  const optical=!c.low && (inRange(t,100,180)||t>=232) ? .01 : 0;
  return [
    Math.max(0,24-f.margin,abs(f.margin-margin)-.5),
    manual ? abs(Math.atan2(Math.sin(f.yaw-s.yaw),Math.cos(f.yaw-s.yaw))) : 0,
    Math.max(abs(f.fov-fov),...f.zoom.map(px=>abs(px-expectedZoom))),
    abs(f.accent-accent), abs(f.edge-(.2+.001*t)),
    inRange(t,216,releaseTick)?diff(f.pad,grip):0,
    same(f.drivers,[s.driver])?diff(f.carried,carried):1,
    blocked ? Number(f.marker!==null) : f.marker?Math.max(0,diff(f.marker,screen)-.5):1,
    abs(f.coverage-.32), abs(f.wear-expectedWear), abs(f.shift-optical),
    Number(f.evidence!==(s.gate?2:t>=48?1:0)),
    Number(!same(f.sounds,sounds)), Number(f.insert!==insert),
    Math.max(0,abs(f.roll)-(c.reduced?0:.06)),
    s.warning?Math.max(0,12-f.cueSize):abs(f.cueSize)
  ];
}
function oracle(c,tape) {
  valid(c);
  const step=hz/c.rate, refs=tape.filter(s=>s.tick%step===0);
  const targets=refs.map((s,i)=>expected(c,s,refs[i-1]));
  return (frames,trace=false)=>{
    if(!Array.isArray(frames)||frames.length!==end/step+1) throw new Error('incomplete take');
    const first={}, series=trace?Object.fromEntries(ids.map(id=>[id,[]])):null;
    for(let i=0;i<frames.length;i++){
      const f=frames[i], s=refs[i];
      checkShape(f,s);
      const residual=residuals(f,s,targets[i],c);
      for(let j=0;j<ids.length;j++){
        const id=ids[j], r=residual[j];
        if(!finite(r)) throw new RangeError('invalid residual');
        const value=r>1e-8?r:0;
        if(value && first[id]===undefined) first[id]=s.tick;
        if(trace) series[id].push(value);
      }
    }
    return {ok:Object.keys(first).length===0,first,series};
  };
}
// Only accepts the published fixture contract. Arbitrary game telemetry needs its own witnesses.
export function inspect(c,frames,trace=false) {return oracle(c,hostTape(c))(frames,trace);}

export function sweep() {
  const configs=configurations(), rows=[];
  const hosts=new Map(), seen=new Map();
  for(const c of configs){
    const key=[c.warp,c.reverse].join('/');
    if(!hosts.has(key)) hosts.set(key,hostTape(c));
    const tape=hosts.get(key), check=oracle(c,tape), frames=present(c,tape);
    const control=check(frames);
    if(!control.ok) throw new Error('control rejected '+JSON.stringify({c,control}));
    // Compare the actual common display samples, not only the ending state.
    const track=frames.filter(f=>f.tick%4===0).map(f=>[f.host,f.marker,f.edge,f.carried,f.wear,f.insert,f.evidence]);
    const scheduleKey=options.map(k=>+c[k]).join('');
    const serialized=JSON.stringify(track);
    if(seen.has(scheduleKey) && seen.get(scheduleKey)!==serialized) throw new Error('cadence drift');
    seen.set(scheduleKey,serialized);
    const found={};
    for(const id of ids){
      const {first}=check(disturb(frames,id,c));
      if(!same(Object.keys(first),[id])) throw new Error('undetected or confounded '+id+JSON.stringify({c,first}));
      found[id]=first[id];
    }
    rows.push({config:c,firstFaultTick:found});
  }
  return {schema:1,scope:'fixture',clockHz:hz,lastTick:end,configurations:configs.length,
    probes:ids.length, pairs:rows.length*ids.length, matchedCadenceGroups:seen.size,
    limits:'Synthetic observations only. Device speed, player understanding and comfort are unmeasured.',rows};
}

export function reviewData(c=sampleConfig) {
  const control=present(c);
  const series=inspect(c,control,true).series;
  return {config:c,clockHz:hz,frames:control,probes:ids.map(id=>{
    const altered=disturb(control,id,c), bad=inspect(c,altered,true);
    const delta=altered.map((f,i)=>Object.fromEntries(Object.entries(f).filter(([k,v])=>v!==control[i][k])));
    return {id,notes:probes[id],first:bad.first[id],control:series[id],residual:bad.series[id],delta};
  })};
}
export function reviewHtml(report) {
  const template=readFileSync(new URL('cinematic-review.html',import.meta.url),'utf8');
  const {rows,...summary}=report;
  const payload=JSON.stringify({summary,...reviewData()}).replaceAll('<','\\u003c');
  return template.replace('/*@fixture*/null',()=>payload);
}
// A paired capture can test factual claims without assuming the synthetic flight geometry.
// The reference is an independent list of required observations, the candidate is measured.
// Tick values here identify host state, not a presentation timestamp.
export function compareCuts(plan, take) {
  const named=x=>typeof x==='string' && x.trim().length>0;
  const tags=xs=>Array.isArray(xs) && Array.from(xs).every(named);
  const point=p=>p===null || list(p,2);
  if (!plan || !take || !named(plan.tape) || plan.tape!==take.tape ||
      !named(take.build) || !named(plan.control) || !finite(plan.tolerancePx) || plan.tolerancePx<0 ||
      !Number.isSafeInteger(plan.count) || plan.count<2 || !Array.isArray(plan.frames) ||
      !Array.isArray(take.frames) || plan.frames.length!==plan.count || take.frames.length!==plan.count)
    throw new TypeError('incomplete or unpaired capture');
  const first={},seen=new Set();
  let previous=-1, maxOffsetPx=0, visible=0;
  for(let i=0;i<plan.count;i++){
    const a=plan.frames[i], b=take.frames[i];
    if (!a || !b || a.frame!==i || b.frame!==i || !Number.isSafeInteger(a.tick) ||
        a.tick<previous || b.tick!==a.tick || !named(a.host) || a.host!==b.host)
      throw new Error('unmatched host at frame '+i);
    previous=a.tick;
    if (![a,b].every(row=>named(row.view) && typeof row.warning==='boolean' &&
        point(row.anchor) && tags(row.onsets)))
      throw new Error('malformed row at frame '+i);
    for(const key of a.onsets){
      if (seen.has(key)) throw new Error('duplicate reference onset');
      seen.add(key);
    }
    if(a.view!==b.view) first.view??=i;
    if(a.warning!==b.warning) first.warning??=i;
    if(!same(a.onsets,b.onsets)) first.onsets??=i;
    if((a.anchor===null)!==(b.anchor===null)) first.visibility??=i;
    else if(a.anchor!==null){
      const error=diff(a.anchor,b.anchor);
      if(!finite(error)) throw new Error('unbounded anchor error');
      maxOffsetPx=Math.max(maxOffsetPx,error);
      visible++;
      if(error>plan.tolerancePx) first.registration??=i;
    }
  }
  return {scope:'supplied observations',control:plan.control,build:take.build,tape:plan.tape,
    count:plan.count,ok:Object.keys(first).length===0,first,visiblePairs:visible,
    maxOffsetPx:visible?maxOffsetPx:null,
    limits:'Only supplied rows compared. No independent verification of origin, completeness outside the interval or player response.'};
}

if(process.argv[1] && pathToFileURL(process.argv[1]).href===import.meta.url){
  const prefix=process.argv[2];
  if(prefix==='--help') console.log('node cinematic-lab.mjs [fresh-output-prefix] | --compare plan.json take.json');
  else if(prefix==='--compare') {
    try {
      if(process.argv.length!==5) throw new Error('supply a plan and a take');
      const [plan,take]=process.argv.slice(3).map(file=>JSON.parse(readFileSync(file,'utf8')));
      const result=compareCuts(plan,take);
      console.log(JSON.stringify(result,null,2));
      if(!result.ok) process.exitCode=1;
    } catch(error) {
      console.error(error.message);
      process.exitCode=2;
    }
  }
  else if(process.argv.length>3 || prefix?.startsWith('-')) {
    console.error('unexpected argument. See --help');
    process.exitCode=2;
  }
  else {
    const report=sweep(),{rows,...summary}=report;
    if(prefix){
      if(existsSync(prefix+'.json') || existsSync(prefix+'.html')) throw new Error('use a fresh prefix');
      const html=reviewHtml(report);
      writeFileSync(prefix+'.json',JSON.stringify(report,null,2)+'\n',{flag:'wx'});
      writeFileSync(prefix+'.html',html,{flag:'wx'});
    }
    console.log(JSON.stringify(summary,null,2));
  }
}
