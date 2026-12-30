import assert from 'node:assert/strict'
import {frameStats,adaptiveQuality,tiers} from '../assets/lib/quality.mjs'
for (const suite of ['light','surface','camera']) await import('./'+suite+'-check.mjs')
assert.deepEqual(frameStats([40,10,30,20]),{count:4,medianMs:20,p95Ms:40,p99Ms:40})
assert.throws(()=>frameStats([]))
assert.throws(()=>adaptiveQuality({fps:NaN}))
const q=adaptiveQuality({windowSize:10,cooldownMs:100})
const run=(n,ms)=>{while(n-->0)q.frame(ms)}
run(10,42);assert.equal(q.current,tiers[2])
run(10,42);assert.equal(q.current,tiers[1])
run(30,10);assert.equal(q.current,tiers[1])
run(50,16.7);assert.equal(q.current,tiers[2])
q.choose(4);run(500,55);assert.equal(q.current,tiers[4])
q.choose(null);run(20,66);assert.equal(q.current,tiers[3])
q.reset();assert.equal(q.stats,null)
assert.equal(adaptiveQuality({maxTier:0}).current,tiers[0])
console.log('Frame statistics, adaptation, cooldown and manual override passed.')
