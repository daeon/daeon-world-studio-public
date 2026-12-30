// Synthetic actions through the same runtime and presentation helpers shipped to hosts.
import {sweep} from './simulation-lab.mjs'
import {tutorial} from '../../../../../game-dev-techniques/scripts/tutorial-runtime.mjs'
import {auditLayout,feedback,prompt,returnFocus} from '../../../../../ui-ux-director/scripts/player-experience.mjs'
import {summarizeVisits} from './player-analytics.mjs'
import {writeFileSync,readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {pathToFileURL} from 'node:url'

const spec = {id:'ridge',version:1,steps:[{id:'turn',action:'bank',outcome:'cleared'}]}
const open = (seq,context) => ({type:'open',run:'a',step:'turn',seq,context})
const result = (seq,success=true) => ({type:'resolved',run:'a',step:'turn',seq,
  opportunity:seq-1,action:'bank',outcome:'cleared',success})
const target = {id:'land',x:260,y:562,w:68,h:52}
const phone = {safe:{x:12,y:28,w:336,h:598},reach:{x:323,y:600,radius:125},minimum:44}
const visits = [
  {visit:1,attempts:1,hint:false,outcome:'transfer'},
  {visit:2,attempts:0,hint:false,outcome:'skip'},
  {visit:3,attempts:2,hint:true,outcome:'exit'},
  {visit:4,attempts:0,hint:false,outcome:'unknown'}
]
// Change one cause in each paired tape. The oracle is independent of the fault flag.
export const scenarios = {
  'adaptive-tutorial-director': {
    profile:'beginner', risk:'same route counted as transfer',
    tape:f=>['start',open(1,'east'),'help','dismiss',result(2),open(3,f?'east':'west'),result(4)],
    check:s=>s.status==='complete' && s.results.join()==='practice,transfer'
  },
  'player-psychology-director': {
    profile:'curious explorer',risk:'idle exploration triggers compulsory help',
    tape:f=>['start',open(1,'east'),null,null,null,f?'help':null],
    check:s=>s.hint===0 && s.status==='active' && !s.offerHelp
  },
  'mobile-ergonomics-director': {
    profile:'one-handed',risk:'mirrored control leaves thumb reach',
    tape:f=>[{layout:{...phone,targets:[{...target,x:f?20:260}]}}],
    check:s=>s.issues.length===0
  },
  'interaction-feedback-director': {
    profile:'impatient',risk:'success before resolution',
    tape:f=>[{cue:f?'resolved':'pending'},{cue:'rejected'}],
    check:s=>s.cues.length===2 && !s.cues.some(c=>c.success)
  },
  'ux-research-lab': {
    profile:'experienced',risk:'assisted second attempt pooled with independent attempts',
    tape:f=>['start',open(1,'east'),result(2),open(3,'west'),f?'help':null,result(4)],
    check:s=>s.results.at(-1)==='transfer'
  },
  'tutorial-runtime': {
    profile:'return after 30 days',risk:'old run replayed into new session',
    tape:f=>['start',open(1,'east'),result(2),'restore',{...open(1,'west'),run:'b'},
      {...result(2),run:f?'a':'b'}],
    check:s=>s.status==='complete' && s.results.at(-1)==='transfer'
  },
  'design-system-director': {
    profile:'one-handed',risk:'compact theme shrinks the hit area with the icon',
    tape:f=>[{layout:{...phone,targets:[{...target,h:f?28:52}]}}],
    check:s=>s.issues.length===0
  },
  'accessibility-director': {
    profile:'assistive controls',risk:'meaning lost with sound and motion off',
    tape:f=>[{cue:'resolved',quiet:true,hideLabel:f}],
    check:s=>s.cues.some(c=>c.label==='resolved' && !c.play && !c.animate && !c.pulse)
  },
  'information-architecture-director': {
    profile:'skips every tutorial',risk:'back returns to a deleted menu anchor',
    tape:f=>['skip',{stack:['route','lesson'],visible:f?['home']:['route','home']}],
    check:s=>s.status==='skipped' && s.focus==='route'
  },
  'player-analytics-director': {
    profile:'impatient',risk:'unknown visits silently dropped',
    tape:f=>[{rows:f?visits.slice(0,-1):visits}],
    check:s=>s.stats.eligible===4 && s.stats.counts.unknown===1 &&
      s.stats.transferBounds.join()==='0.25,0.5'
  },
  'localization-director': {
    profile:'assistive controls',risk:'mixed Persian text clips the binding',
    tape:f=>[{locale:'fa-IR',layout:{...phone,targets:[{...target,x:180,w:f?86:140,textWidth:126}]}}],
    check:s=>s.copy.dir==='rtl' && s.copy.text.includes('\u2068LT+R2\u2069') && !s.issues.length
  }
}
function adapter({id,tape}) {
  let lesson = tutorial(spec,'a')
  const log = {results:[],cues:[]}
  const snapshot = () => ({...lesson.view({bank:'LT+R2'}),...log})
  return {
    step(tick) {
      const e = tape[tick]
      if (!e) return
      if (e==='restore') lesson = tutorial(spec,'b',lesson.save())
      else if (typeof e==='string') lesson.command(e)
      else if (e.type) {
        const outcome = lesson.observe(e)
        if (e.type==='resolved') log.results.push(outcome)
      } else if (e.layout) {
        log.issues = auditLayout(e.layout)
        if (e.locale) log.copy = prompt(e.locale,'bank',lesson.view({bank:'LT+R2'}).binding,4)
      } else if (e.cue) {
        const cue = feedback(e.cue,{motion:!e.quiet,sound:!e.quiet})
        if (e.hideLabel) cue.label = ''
        log.cues.push(cue)
      } else if (e.stack) log.focus = returnFocus(e.stack,e.visible,'home')
      else if (e.rows) log.stats = summarizeVisits(e.rows)
      else throw Error('unknown input')
    },
    snapshot,
    measure:()=>({meetsContract:Number(scenarios[id].check(snapshot())),events:log.results.length})
  }
}

export function runLab() {
  const sources = ['./player-lab.mjs','./player-analytics.mjs',
    '../../../../../game-dev-techniques/scripts/tutorial-runtime.mjs',
    '../../../../../ui-ux-director/scripts/player-experience.mjs']
  const build = createHash('sha256')
  for (const p of sources) build.update(readFileSync(new URL(p,import.meta.url)))
  const model = build.digest('hex')
  const cases = Object.entries(scenarios).flatMap(([id,{profile,tape}])=>
    ['control','fault'].map(variant=>({id,profile,variant,tape:tape(variant==='fault')})))
  const records = sweep(adapter,cases,{tickHz:60,ticks:10,interval:1},[30,60,90,120])
  const results = Object.entries(scenarios).map(([id,{profile,risk}])=>{
    const group = records.filter(r=>r.c.id===id)
    const stable = group.every(r=>r.firstMismatch===null && !r.metricChanges.length)
    const count = variant => group.filter(r=>r.c.variant===variant && r.metrics.meetsContract===1).length
    const controls = count('control'), escaped = count('fault')
    return {id,profile,risk,controls,escaped,stable,ok:stable && controls===4 && escaped===0}
  })
  return {level:'fixture',model,limits:'Synthetic tapes and supplied geometry only. No device, person or game measured.',
    passed:results.filter(r=>r.ok).length,total:results.length,runs:records.length,results,records}
}
if (process.argv[1] && pathToFileURL(process.argv[1]).href===import.meta.url) {
  const args = process.argv.slice(2)
  if (args.length===1 && args[0]==='--help') console.log('player-lab.mjs [--records NEW.json]')
  else try {
    if (args.length && (args.length!==2 || args[0]!=='--records')) throw Error('see --help')
    const {records,...summary} = runLab()
    if (args.length) writeFileSync(args[1],JSON.stringify(records)+'\n',{flag:'wx'})
    console.log(JSON.stringify(summary,null,2))
    if (summary.passed!==summary.total) process.exitCode=1
  } catch (error) { console.error(error.message); process.exitCode=2 }
}
