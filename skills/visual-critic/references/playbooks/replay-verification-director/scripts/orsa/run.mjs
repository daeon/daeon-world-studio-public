import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
import {models, tickHz, ticks, seeds, variants, rates} from './models.mjs'
import {checks,judge} from './checks.mjs'
import {sweep,compare} from '../simulation-lab.mjs'

export function adapter({trial,variant,seed}) {
  if(!Object.hasOwn(models,trial) || !variants.includes(variant) || !Number.isSafeInteger(seed))
    throw new TypeError('Expected a known trial, variant and integer seed')
  const world=models[trial]({seed,changed:variant!=='control',broken:variant==='fault'})
  const series=[]
  return {
    snapshot:world.snapshot,
    step(t){
      const observation=world.step(t+1)
      assert.ok(observation.length===2 && observation.every(Number.isFinite),trial)
      series.push(observation)
    },
    measure:()=>({...world.measure(),series})
  }
}

export function run(sample=seeds, clocks=rates) {
  assert.ok(sample.length && clocks.length && new Set(sample).size===sample.length &&
    new Set(clocks).size===clocks.length)
  assert.deepEqual(Object.keys(models).sort(),Object.keys(checks).sort())
  const rows=[]
  let challenges=0, clockPairs=0
  for (const trial of Object.keys(models)) {
    for (const seed of sample) {
      const group=sweep(adapter,variants.map(variant=>({trial,seed,variant})),
        {tickHz,ticks,interval:10},clocks)
      const first=new Map()
      for(const row of group) {
        const key=row.c.variant
        if(first.has(key)){
          assert.equal(row.firstMismatch,null,JSON.stringify([row.c,row.hz,row.firstMismatch]))
          clockPairs++
        }else first.set(key,row)
      }
      for(const hz of clocks) {
        const [a,b,f]=group.filter(r=>r.hz===hz)
        const label=trial+' seed '+seed+' at '+hz
        assert.equal(judge(trial,a.metrics,b.metrics),false,'rejected intervention: '+label)
        assert.equal(judge(trial,a.metrics,f.metrics),true,'missed fault: '+label)
        assert.notEqual(compare(a,b),null,'inert change: '+label)
        assert.notEqual(compare(b,f),null,'inert fault: '+label)
        for(const r of [a,b,f]) r.verdict=r===a?'baseline':r===b?'accepted':'detected'
        challenges++
      }
      rows.push(...group)
    }
  }
  return {rows,summary:{trials:Object.keys(models).length,seeds:sample.length,rates:clocks,
    runs:rows.length,clockPairs,detected:challenges,accepted:challenges}}
}

if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){
  const {rows,summary}=run()
  const prefix=process.argv[2]
  if(prefix) {
    const {html}=await import('./report.mjs')
    const page=html(rows,summary,checks)
    writeFileSync(prefix+'.json',JSON.stringify(rows)+'\n')
    writeFileSync(prefix+'.html',page)
  }
  console.log('Lake Orsa · synthetic fixtures only',JSON.stringify(summary))
}
