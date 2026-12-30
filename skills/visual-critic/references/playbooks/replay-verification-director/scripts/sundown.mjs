// Node 22+. No network, dependencies or project mutation.
import {readFileSync, writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {skyline,identity,traps,jumps,lesson,town,clock,purse,endurance,touch,pacing} from './sundown-model.mjs'

const probes={skyline,identity,traps,jumps,lesson,town,clock,purse,endurance,touch}
function run([option,file,...rest]) {
  if(option==='--help') {
    console.log('node sundown.mjs [--records new.json | --trace intervals.json]')
    return
  }
  if(option && (!file || !['--records','--trace'].includes(option) || rest.length)) throw Error('see --help')
  const hash=bytes=>createHash('sha256').update(bytes).digest('hex')
  const model=hash(readFileSync(new URL('./sundown-model.mjs',import.meta.url)))
  if(option==='--trace') {
    const input=readFileSync(file)
    const result=pacing(JSON.parse(input))
    console.log(JSON.stringify({level:'supplied intervals',model,input:hash(input),
      limits:'No capture authentication, thermal sensors or proof of cause.',result},null,2))
    if(!result.within) process.exitCode=1
    return
  }
  const results={}
  for(const [name,fn] of Object.entries(probes)) {
    const {records,...control}=fn(false)
    const {records:ignored,...fault}=fn(true)
    results[name]={passed:control.ok===true&&fault.ok===false,control,fault}
    if(!results[name].passed) process.exitCode=1
    if(records&&option==='--records') writeFileSync(file,JSON.stringify(records,null,2)+'\n',{flag:'wx'})
  }
  console.log(JSON.stringify({level:'fixture',model,
    limits:'Synthetic controls only. No project, player, hardware or deployment was observed.',
    passed:Object.values(results).filter(r=>r.passed).length,results},null,2))
}
try {run(process.argv.slice(2))} catch(error) {console.error(error.message);process.exitCode=2}
