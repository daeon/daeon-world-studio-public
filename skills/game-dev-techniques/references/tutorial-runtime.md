# Tutorial Runtime

Is the player learning a reusable relationship, or just seeing a one-time tip? A reversible preview may need only Help. When later decisions depend on understanding, [the runtime](../scripts/tutorial-runtime.mjs) observes resolved host events and returns lesson preferences. It has no game writes, reward calls, timers or storage dependencies.

## A host integration

Import from the package’s scripts directory. Use one instance per lesson and a fresh run token per restore or replay. The host supplies one ordered sequence of increasing positive integers per run. The step id identifies the objective. Context is a stable category such as approach direction. A fresh timestamp or random ID would manufacture false transfer.

```js
import {tutorial} from './scripts/tutorial-runtime.mjs'
const spec = {id:'ridge',version:1,steps:[
  {id:'turn',action:'bank',outcome:'cleared'}
]}
const t = tutorial(spec,'flight-17')
t.command('start') // explicit opt-in
const event = {run:'flight-17',step:'turn'}
t.observe({...event,type:'open',seq:1,context:'east'})
t.command('help')
const display = t.view({bank:'LT+R2'})
// From the authoritative pass check, after physics settles
t.observe({...event,type:'resolved',seq:2,opportunity:1,
  action:'bank',outcome:'cleared',success:true}) // practice
t.observe({...event,type:'open',seq:3,context:'west'})
t.observe({...event,type:'resolved',seq:4,opportunity:3,
  action:'bank',outcome:'cleared',success:true}) // transfer
const checkpoint = JSON.stringify(t.save())
const returned = tutorial(spec,'flight-18',JSON.parse(checkpoint))
returned.command('replay','flight-19')
```

An open supersedes the previous attempt. Its sequence number becomes the opportunity token. A resolved failure uses the same outcome predicate with success false. Never forward raw taps as results. Reorder asynchronous messages upstream. Sequence gaps are allowed, lower or duplicate numbers are ignored. Pause invalidates a held attempt. The host cancels input on blur and opens a fresh opportunity after resume. Skip works before starting and during pause. Replay clears this lesson’s working progress. Retain a separate prior-completion preference if a practice replay should leave that history intact.

Pass live bindings to view on every render. Repeated help requests raise hint from 0 to 1 to 2. Dismiss hides guidance without erasing the assistance flag. Route any answer-giving demonstration through help. After two misses offerHelp suggests a voluntary invitation on the next opportunity. Change that policy for a high-cost action. An assistive input or translation does not count as a tactical answer.

Persist only save() in the host's per-profile preference store after a meaningful transition. On load catch read and JSON errors, fall back to optional Help and let free play continue. An incompatible version offers practice again. Change version when a predicate or context changes. The checkpoint carries neither pending actions nor rewards. Never unlock an item from it. A transfer count shows a changed-context success, not proof of comprehension. Ask the player what would change on a third approach.
