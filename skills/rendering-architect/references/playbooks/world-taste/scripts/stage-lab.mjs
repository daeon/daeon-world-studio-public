// Original Daeon implementation; conceptual reference:
// https://github.com/felixpy/vitrine/tree/main/skills/vitrine-visual-qa (MIT, Felix Yang).
// No upstream code copied. This module does not launch a browser or alter a live game by itself.
const own = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
const require = (ok, why) => { if (!ok) throw new Error(why); };
const copy = v => JSON.parse(JSON.stringify(v));
const finite = n => typeof n === 'number' && Number.isFinite(n);
const validSeed = seed => Number.isSafeInteger(seed) && seed >= 0;
const key = s => typeof s === 'string' && /^[A-Za-z][A-Za-z0-9_-]*$/.test(s);
const map = (o, label) => {
  require(o && typeof o === 'object' && !Array.isArray(o), label + ' map required');
  for (const [k, v] of Object.entries(o))
    require(key(k) && typeof v === 'function', label + ' invalid name/function');
  return Object.freeze(Object.assign(Object.create(null), o));
};

/**
 * Call only in an isolated QA build. Host callbacks are the sole state owners.
 * Host update must honor dt; reset must reset all dependent state (RNG, history,
 * pending events, camera, audio and inputs); present resolves after actual draw.
 * Host rebaseClock must re-anchor the real-time loop, not advance simulation.
 */
export function createStage({ enabled = false, host, actions = {}, observations = {} }) {
  require(enabled === true, 'Stage is test-only: explicit enabled required');
  for (const method of ['stopLoop','startLoop','rebaseClock','reset','advance','present'])
    require(typeof host?.[method] === 'function', 'Host lacks ' + method);
  const write = map(actions, 'actions'), read = map(observations, 'observations');
  for (const name of Object.keys(read)) require(!own(write, name), 'Action/observation collision: '+name);
  let manual = false, paused = false, time = 0, seed = null, scale = 1, busy = false;
  async function exclusive(f) {
    require(!busy, 'Concurrent stage operation');
    busy = true;
    try { return await f(); } finally { busy = false; }
  }
  function inManual() { require(manual, 'Require manual stage mode'); }
  return Object.freeze({
    contractVersion: 1,
    getCanvas: () => host.getCanvas?.() ?? null,
    getRenderer: () => host.getRenderer?.() ?? null,
    actions: () => Object.keys(write),
    observations: () => Object.keys(read),
    state: () => ({ manual, paused, time, seed, scale }),
    async setManualLoop(value) {
      require(typeof value === 'boolean','Expected boolean manual mode');
      return exclusive(async () => {
        if (manual === value) return;
        if (value) { await host.stopLoop(); manual = true; }
        else { await host.rebaseClock(); await host.startLoop(); manual = false; }
      });
    },
    async reset(nextSeed) {
      return exclusive(async () => {
        inManual(); require(validSeed(nextSeed), 'Explicit nonnegative integer seed required');
        await host.reset(nextSeed); seed = nextSeed; time = 0; paused = false; scale = 1;
      });
    },
    async stepFrame(dt = 1/60) {
      return exclusive(async () => {
        inManual(); require(seed !== null, 'Reset before stepping');
        require(finite(dt) && dt >= 0 && dt <= .1, 'dt outside [0, .1]');
        const effective = paused ? 0 : dt*scale;
        require(effective <= .1, 'Scaled dt exceeds host step budget');
        if (effective > 0) { await host.advance(effective); time += effective; }
        await host.present();
      });
    },
    setPaused(value) { inManual(); require(!busy && typeof value === 'boolean','Invalid pause'); paused = value; },
    setTimeScale(value) { inManual(); require(!busy && finite(value) && value >= 0 && value <= 4,'Invalid time scale'); scale = value; },
    async call(name, ...args) {
      return exclusive(async () => {
        inManual(); require(seed !== null, 'Reset before actions');
        require(own(write, name), 'Action not allowlisted: ' + name);
        await write[name](...copy(args));
      });
    },
    async observe(name) {
      return exclusive(async () => {
        inManual(); require(seed !== null, 'Reset before observation');
        require(own(read, name), 'Observation not allowlisted: ' + name);
        // Host-supplied observation functions must be pure; copying prevents mutation
        // of host references but cannot prove callbacks lack private side effects.
        return copy(await read[name]());
      });
    },
  });
}

export function installStage(target, stage, { enabled = false, key: name = '__DAEON_STAGE__' } = {}) {
  require(enabled === true, 'Explicit test-only install required');
  require(target && key(name.replace(/^_+/,'').replace(/_+$/,'')), 'Invalid stage target/key');
  require(!(name in target), 'Refusing to replace existing stage hook');
  target[name] = stage;
  return () => { if (target[name] === stage) delete target[name]; };
}

function validatePlan(plan, stage) {
  require(plan && validSeed(plan.seed), 'Explicit seed required');
  const { frames, stepSeconds, actions = {}, observe, regions } = plan;
  require(finite(stepSeconds) && stepSeconds > 0 && stepSeconds <= .1, 'Invalid step seconds');
  require(Array.isArray(frames) && frames.length && frames.every((n,i)=>Number.isSafeInteger(n) && n>=0 && n<=100000 && (!i||n>frames[i-1])),
    'Sample frames must increase');
  require(Array.isArray(observe) && observe.length && new Set(observe).size===observe.length &&
    observe.every(n=>stage.observations().includes(n)), 'Invalid observations');
  require(Array.isArray(regions) && regions.some(r=>r?.kind==='positive') && regions.some(r=>r?.kind==='control'), 'Need positive and control regions');
  require(new Set(regions.map(r=>r?.name)).size===regions.length, 'Duplicate region');
  for (const r of regions) {
    require(key(r.name) && ['positive','control'].includes(r.kind) && observe.includes(r.observation), 'Invalid region');
    require(finite(r.driftMax) && r.driftMax>=0, 'Invalid drift tolerance');
    require(r.kind==='positive' ? finite(r.changeMin)&&r.changeMin>0 : finite(r.changeMax)&&r.changeMax>=0, 'Invalid region threshold');
    require(r.frame===undefined||frames.includes(r.frame), 'Region sample frame unavailable');
    require(r.direction===undefined||['increase','decrease'].includes(r.direction), 'Invalid direction');
  }
  for (const take of Object.keys(actions)) require(['setup','a','b'].includes(take), 'Unknown take');
  for (const take of ['setup','a','b']) {
    const list=actions[take]??[];
    require(Array.isArray(list),'Invalid action list');
    let previous=-1;
    for (const e of list) {
      require(e && Number.isSafeInteger(e.frame) && e.frame>=previous && e.frame>=0 && e.frame<=frames.at(-1), 'Invalid event frame/order');
      require(stage.actions().includes(e.name) && Array.isArray(e.args??[]), 'Unknown action/arguments');
      previous=e.frame;
    }
  }
}
function score(plan, takes) {
  const rows=[];
  for (const region of plan.regions) {
    for (const frame of region.frame===undefined?plan.frames:[region.frame]) {
      const values=['a','b','repeat'].map(k=>takes[k].find(x=>x.frame===frame)?.readings[region.observation]);
      let status='UNVERIFIED', change=null, drift=null;
      if (values.every(finite)) {
        const [a,b,repeat]=values; change=b-a; drift=Math.abs(repeat-a);
        // Reject a drift-contaminated result instead of attributing change to the candidate.
        if (drift <= region.driftMax) {
          const effect=region.kind==='positive'
            ? Math.abs(change)>=region.changeMin && (region.direction==='increase'?change>0:region.direction==='decrease'?change<0:true)
            : Math.abs(change)<=region.changeMax;
          status=effect?'PASS':'FAIL';
        }
      }
      rows.push({region:region.name,kind:region.kind,frame,values,change,drift,status});
    }
  }
  return rows;
}
/**
 * Same build, isolated test session, A/B/repeat-A. Frame 0 renders after setup
 * events (including frame 0 events), later events occur before numbered steps.
 * Optional capture callback resolves to caller-owned evidence descriptor.
 * Capture/input callbacks must not mutate authoritative game state.
 */
export async function runComparison({stage,plan,capture}) {
  validatePlan(plan,stage);
  require(!stage.state().manual,'Runner expects to own a fresh test loop');
  const takes={};
  await stage.setManualLoop(true);
  try {
    for (const [label,variant] of [['a','a'],['b','b'],['repeat','a']]) {
      await stage.reset(plan.seed);
      const schedules=[plan.actions?.setup??[],plan.actions?.[variant]??[]];
      const samples=[];
      for(let frame=0;frame<=plan.frames.at(-1);frame++) {
        for(const list of schedules)for(const e of list)if(e.frame===frame)await stage.call(e.name,...(e.args??[]));
        await stage.stepFrame(frame===0?0:plan.stepSeconds);
        if (!plan.frames.includes(frame)) continue;
        const readings={};
        for(const name of plan.observe) readings[name]=await stage.observe(name);
        const sample={frame,time:stage.state().time,readings};
        if(capture)sample.artifact=copy(await capture({take:label,frame,stageState:stage.state()}));
        samples.push(sample);
      }
      takes[label]=samples;
    }
  } finally {
    await stage.setManualLoop(false);
  }
  const checks=score(plan,takes);
  return {contractVersion:1,plan:copy(plan),takes,checks,status: checks.some(x=>x.status==='FAIL')?'FAIL':checks.some(x=>x.status==='UNVERIFIED')?'UNVERIFIED':'PASS'};
}
