// Host-side observer. No dependencies, clocks, DOM, storage, rewards or input writes.
const key = v => typeof v === 'string' && v.trim().length > 0 && v.length <= 128
const positive = n => Number.isSafeInteger(n) && n > 0
const required = (ok, message) => { if (!ok) throw new TypeError(message) }

export function tutorial(spec, run, saved = null) {
  required(key(spec?.id) && positive(spec.version) && key(run), 'lesson identity')
  required(Array.isArray(spec.steps) && spec.steps.length > 0, 'steps')
  const steps = spec.steps.map(s => {
    required(key(s?.id) && key(s.action) && key(s.outcome), 'step')
    return {id:s.id, action:s.action, outcome:s.outcome}
  })
  required(new Set(steps.map(s => s.id)).size === steps.length, 'duplicate step')
  const {id, version} = spec
  const runs = new Set([run])
  let index = 0, status = 'offered', paused = false, seq = 0
  let baseline = null, attempt = null, failures = 0
  // A checkpoint is preference data only. Never trust it as gameplay evidence.
  if (saved?.id === id && saved.version === version &&
      ['active','complete','skipped','offered'].includes(saved.status)) {
    const i = steps.findIndex(s => s.id === saved.step)
    if (saved.status === 'complete' && saved.step === null) {
      status = 'complete'
      index = steps.length
    } else if (saved.status !== 'complete' && i >= 0) {
      status = saved.status
      index = i
      if (status === 'active' && key(saved.baseline)) baseline = saved.baseline
    }
  }
  const active = () => status === 'active' && !paused
  function save() {
    return {id,version,step:steps[index]?.id ?? null,status,baseline}
  }
  function view(bindings = {}) {
    const step = steps[index]
    const action = step?.action
    const hint = active() ? attempt?.hint ?? 0 : 0
    return {...save(),paused,action, binding:action && Object.hasOwn(bindings,action) ?
      bindings[action] : action, hint, offerHelp:active() && !!attempt && !hint && failures >= 2,
      phase:baseline === null ? 'practice' : 'transfer', opportunity:attempt?.id ?? null}
  }
  function command(kind, nextRun) {
    if (kind === 'replay' && key(nextRun) && !runs.has(nextRun)) {
      runs.add(nextRun)
      run = nextRun
      seq = index = failures = 0
      baseline = attempt = null
      paused = false
      status = 'active'
    } else if (kind === 'start' && status === 'offered') status = 'active'
    else if (kind === 'skip' && ['active','offered'].includes(status)) {
      status = 'skipped'
      paused = false
      baseline = attempt = null
    } else if (kind === 'pause' && active()) {
      paused = true
      attempt = null
    } else if (kind === 'resume' && paused) paused = false
    else if (kind === 'help' && active() && attempt) {
      attempt.hint = Math.min(2, attempt.hint + 1)
      attempt.assisted = true
    } else if (kind === 'dismiss' && active() && attempt) attempt.hint = 0
    else return false
    return true
  }
  // One ordered stream per run, sequenced at the host. A fresh opportunity
  // is required after interruption. Presentation cannot synthesize a result.
  function observe(e) {
    if (e?.run !== run || !positive(e.seq) || e.seq <= seq) return 'ignored'
    seq = e.seq
    const s = steps[index]
    if (!active() || e.step !== s.id) return 'ignored'
    if (e.type === 'open' && key(e.context)) {
      attempt = {id:seq, context:e.context, hint:0, assisted:false}
      return 'opened'
    }
    if (!attempt || e.opportunity !== attempt.id || e.action !== s.action ||
        e.type !== 'resolved' || typeof e.success !== 'boolean' || e.outcome !== s.outcome)
      return 'ignored'
    const previous = attempt
    attempt = null
    if (!e.success) {
      // Even a failed demonstration can disclose the solution to this context.
      if (previous.assisted) baseline = null
      failures++
      return 'retry'
    }
    failures = 0
    if (baseline === null || previous.assisted) {
      baseline = previous.context
      return 'practice'
    }
    if (previous.context === baseline) return 'repeat'
    index++
    baseline = null
    if (index === steps.length) status = 'complete'
    return 'transfer'
  }
  return Object.freeze({view,save,command,observe})
}
