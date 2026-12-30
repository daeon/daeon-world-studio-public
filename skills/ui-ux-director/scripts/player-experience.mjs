// Pure checks for supplied layout measurements and UI policy. CSS pixels.
// A caller supplies the actual reaches and reading requirements for this task.
const finite = (...xs) => xs.every(Number.isFinite)
const valid = r => r && finite(r.x,r.y,r.w,r.h) && r.w>0 && r.h>0
function overlap(a,b) {
  return a.x < b.x+b.w && b.x < a.x+a.w && a.y < b.y+b.h && b.y < a.y+a.h
}
export function auditLayout({safe,targets,reach,blocked=[],minimum}) {
  if (!valid(safe) || !Array.isArray(targets) || !targets.length ||
      !blocked.every(valid) || !finite(minimum) || minimum<=0 ||
      !finite(reach?.x,reach?.y,reach?.radius) || reach.radius<=0)
    throw Error('supply safe area, reach and task minimum')
  const issues = [], ids = new Set()
  for (const [i,t] of targets.entries()) {
    if (!valid(t) || typeof t.id!=='string' || !t.id.trim() || ids.has(t.id)) throw Error('bad target')
    ids.add(t.id)
    const issue = rule => issues.push({target:t.id,rule})
    if (t.x<safe.x || t.y<safe.y || t.x+t.w>safe.x+safe.w || t.y+t.h>safe.y+safe.h) issue('inset')
    if (Math.min(t.w,t.h)<minimum) issue('size')
    if (Math.hypot(t.x+t.w/2-reach.x,t.y+t.h/2-reach.y)>reach.radius) issue('reach')
    if (blocked.some(b=>overlap(t,b))) issue('occlusion')
    if (targets.slice(0,i).some(b=>overlap(t,b))) issue('overlap')
    if (t.textWidth!==undefined) {
      if (!finite(t.textWidth) || t.textWidth<0) throw Error('bad text width')
      if (t.textWidth>t.w) issue('clipping')
    }
  }
  return issues
}

// Preserve logical navigation and technical identifiers. Never mirror steering.
export function prompt(locale, action, binding, speed) {
  if (typeof binding!=='string' || !binding.trim() || !finite(speed) || speed<=0)
    throw Error('binding and speed required')
  const labels = {fa:{bank:'گردش',land:'فرود'},en:{bank:'Bank',land:'Land'}}
  const lang = new Intl.Locale(locale).language
  if (!Object.hasOwn(labels,lang) || !Object.hasOwn(labels[lang],action)) throw Error('missing translation')
  const isolate = text => '\u2068'+text+'\u2069'
  return {lang,dir:lang==='fa'?'rtl':'ltr',
    text:labels[lang][action]+' · '+isolate(binding)+' · '+isolate(new Intl.NumberFormat(locale).format(speed)+'×')}
}

// Presentation may acknowledge intent. Only a resolved outcome confirms it.
export function feedback(state, {motion=true,sound=true,haptics=false}={}) {
  if (!['pending','accepted','resolved','rejected'].includes(state)) throw Error('unknown phase')
  const success = state==='resolved'
  return {label:state,success,animate:success && motion,play:success && sound,pulse:success && haptics}
}

// Compare two possible exits from a menu with a stack of semantic anchors.
export function returnFocus(stack, visible, fallback) {
  if (!visible.includes(fallback)) throw Error('no safe return')
  return stack.slice().reverse().find(id=>visible.includes(id)) ?? fallback
}
