// A repeatable mistake can pass a clock sweep. Judge the outcome separately.
// validate(a,b) checks the controlled change. violates(a,b) must reject a known fault.
import assert from 'node:assert/strict'
import {ticks, tickHz} from './models.mjs'

const near=(x,y)=>Math.abs(x-y)<1e-8
export const checks={
  lake:{
    title:'Lake', question:'Can an oblique view change where a hull grounds?',
    control:'Look straight down over a shoal.', change:'Look along a longer path through the same water.',
    fault:'Use the optical path as physical depth.', protected:'The draft and the bed stay fixed.',
    reason:'Light travels farther through the water at an angle. Clearance still depends on vertical depth. Keep both samples separate when a shallow passage looks navigable.',
    follow:'Turn off reflections and compare an actual keel crossing with the depth readout. Inspect bottom visibility separately.',
    axis:'Keel clearance · m',secondary:'Light transmitted · fraction',value:'groundedTicks',unit:'ticks grounded',
    validate(a,b){
      assert.ok(a.groundedTicks>0 && near(a.minClearance,0.36-a.draft))
      assert.ok(a.draft===b.draft && b.endTransmission<a.endTransmission)
      assert.ok(near(b.endTransmission,Math.exp(-0.6*1.1/0.72)))
    },
    violates:(a,b)=>b.groundedTicks!==a.groundedTicks || !near(b.minClearance,a.minClearance)
  },
  shoreline:{
    title:'Shoreline', question:'Can the water reach the hollow behind a wall?',
    control:'Leave a low sill open during a rise and fall.',change:'Close the only inlet before the water rises.',
    fault:'Flood every low cell regardless of connection.',protected:'The outer channel remains wet.',
    reason:'A low elevation can make a pool possible. A connected path supplies the water. This test assumes instant drainage and an initially dry hollow.',
    follow:'Inspect an elevation section through the inlet and repeat with stored water. Add drainage time only when it affects the player’s prediction.',
    axis:'Wet cells behind wall',secondary:'Water level · m',value:'innerTicks',unit:'ticks flooded',
    validate(a,b){
      assert.ok(a.innerTicks>0 && a.innerTicks<ticks && a.finalPond===0)
      assert.equal(a.openTicks,ticks)
      assert.equal(a.sill,b.sill)
      assert.equal(b.openTicks,ticks)
      assert.equal(b.finalPond,0)
    },
    violates:(_,b)=>b.innerTicks!==0
  },
  forest:{
    title:'Forest',question:'When should a closed path grow back?',
    control:'Walk all 24 sites every day.',change:'End trampling after growth day 120.',
    fault:'Give seedlings the age of the whole world.',protected:'Six unsuitable plots stay bare.',
    reason:'A closed trail needs viable growing time. Instant maturity looks plausible in a final still. The first appearance tells a different story.',
    follow:'Compare an unused verge, the closed path and a dry patch after a season. Check the age of the first returning plants.',
    axis:'Mature plots',secondary:'Establishing plots',value:'firstMature',unit:'first mature day',zero:'Never',
    validate(a,b){
      assert.equal(a.mature,0)
      assert.equal(a.firstMature,0)
      assert.equal(b.mature,18)
      assert.equal(b.unsuitable,0)
      assert.equal(b.earliest,a.earliest)
    },
    violates:(_,b)=>{
      let age=0
      for(let day=121;day<=ticks;day++) {
        if(day%90<70) age++
        if(age===b.earliest) return b.firstMature!==day
      }
      return true
    }
  },
  wildlife:{
    title:'Wildlife',question:'Will an adult wait for the right companion?',
    control:'Pass a slower animal as a stranger.',change:'Keep the same animals in view and add a dependency.',
    fault:'Treat the nearest neighbour as the dependent.',protected:'A third traveller keeps its pace.',
    reason:'A stranger nearby can satisfy a spacing rule while the dependent falls behind. Waiting and resuming reveal the difference before the group comes together again.',
    follow:'Exchange identities at the same positions. Test loss of sight and a blocked reunion before relying on the relationship policy.',
    axis:'Separation · m',secondary:'Waiting · 1 means yes',value:'waitTicks',unit:'ticks waiting',
    validate(a,b){
      assert.equal(a.waitTicks,0)
      assert.ok(a.peakGap>1.4 && b.neighbour===a.neighbour && b.finalGap<0.1)
    },
    violates:(_,b)=>b.waitTicks<=0 || b.resumes!==1 || b.peakGap>0.95+1.8/tickHz+1e-8
  },
  activity:{
    title:'Human activity',question:'Does an interrupted exchange happen twice?',
    control:'Observe a handoff continuously.',change:'Leave after commitment and return to the same task.',
    fault:'Reset the task when its owner becomes visible.',protected:'The buyer ends up holding the same parcel.',
    reason:'A correct final pose can hide a duplicate transaction. Compare ordered task and object identities through interruption and re-entry.',
    follow:'Interrupt before and after release in the host. Verify a single commit, one prop, plausible support and appropriate refusal.',
    axis:'Committed transfers',secondary:'In view · 1 means yes',value:'transfers',unit:'commits',
    validate(a,b){
      assert.equal(a.transfers,1)
      assert.equal(a.hiddenTicks,0)
      assert.equal(b.hiddenTicks,99)
      assert.equal(b.buyer,1)
      assert.deepEqual(b.events[0],a.events[0])
    },
    violates:(a,b)=>b.events.length!==a.events.length || new Set(b.events.map(e=>e.task)).size!==b.events.length
  },
  aging:{
    title:'Material aging',question:'Should a repair inherit an old flood mark?',
    control:'Keep both boards through a high-water episode.',change:'Replace one dry board after the water falls.',
    fault:'Keep the removed board’s exposure on the new board.',protected:'The original neighbour retains its old mark.',
    reason:'A material can stay stained after drying. A replacement at the same location inherits current exposure, while the old deposit belongs to the removed object.',
    follow:'Move the light and inspect the seam after a detail change. Compare roughness, pigment and temporary wetness separately.',
    axis:'Stain · fraction',secondary:'Current wetness · fraction',value:'stain',unit:'stain fraction',
    validate(a,b){
      assert.ok(a.stain>0 && a.id===1 && b.id===2 && a.stain===b.old)
      assert.equal(b.protected,0)
      assert.equal(b.wet,0)
    },
    violates:(_,b)=>b.stain!==0
  },
  discovery:{
    title:'Discovery',question:'Can a seated passenger see the landmark before turning?',
    control:'Look back while departing at standing height.',change:'Keep the route and lower the eye to the seat.',
    fault:'Use the standing eye to test the seated view.',protected:'A higher landmark remains available before the turn.',
    reason:'The first clear line of sight may come after the last useful turn. A negative margin means the low marker arrives late. The tall marker is an alternative. Neither proves human recognition.',
    follow:'Ask a fresh visitor to identify the return bearing from the seat. Check input availability, approach speed and a deliberately missed turn.',
    axis:'Low marker visible · 1 means yes',secondary:'High marker visible · 1 means yes',value:'margin',unit:'s before turn',
    validate(a,b){
      assert.equal(a.first,1)
      assert.equal(a.wall,b.wall)
      assert.ok(b.eye<a.eye && b.high>ticks-135)
    },
    violates:(_,b)=>{
      const boundary=5*(b.wall-b.eye)/(2.1-b.wall)
      return b.first!==Math.floor(30*boundary)+1 || b.visible!==ticks-b.first+1 ||
        !near(b.margin,(135-b.first)/tickHz)
    }
  },
  streaming:{
    title:'Streaming',question:'Can an old upload replace the current pier?',
    control:'Keep the same pier in demand.',change:'Leave and return under a new revision before upload completes.',
    fault:'Publish a rejected completion over the new asset.',protected:'The upload fits the cache and the new revision arrives on schedule.',
    reason:'A larger cache cannot make a cancelled job valid. The cache can reject a stale token correctly while a presenter still uses its payload.',
    follow:'Trace an actual fast reversal, arrival order, fallback silhouette, uploaded bytes and frame intervals. Profile device time separately.',
    axis:'Published revision · 0 is coarse',secondary:'Requested revision',value:'staleTicks',unit:'stale ticks',
    validate(a,b){
      assert.equal(a.refused,0)
      assert.equal(a.staleTicks,0)
      assert.equal(a.finalRevision,1)
      assert.ok(a.readyTick>=24 && b.readyTick===18 && b.peakBytes<=4096)
      assert.equal(b.refused,1)
      assert.equal(b.pending,0)
    },
    violates:(_,b)=>b.staleTicks!==0 || b.finalRevision!==2
  }
}

export function judge(id,base,candidate) {
  const test=checks[id]
  test.validate(base,candidate)
  return test.violates(base,candidate)
}
