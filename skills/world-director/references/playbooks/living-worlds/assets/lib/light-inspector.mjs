// Right-handed, Y up. Angles in degrees. Direction points from surface to lamp.
export function lightPose(azimuth=35,elevation=20) {
  if (![azimuth,elevation].every(Number.isFinite)) throw TypeError('Expected finite angles')
  azimuth=((azimuth%360)+360)%360
  elevation=Math.max(1,Math.min(89,elevation))
  const a=azimuth*Math.PI/180, e=elevation*Math.PI/180
  return {azimuth,elevation,direction:[Math.sin(a)*Math.cos(e),Math.sin(e),Math.cos(a)*Math.cos(e)]}
}

// Bind a dedicated inspection target rather than a shared navigation surface.
// Use the returned set() for alternate touch buttons or accessible range controls.
export function bindLightInspector(element,onChange,{azimuth=35,elevation=20}={}) {
  if (typeof onChange!=='function') throw TypeError('Expected a light callback')
  const initial=lightPose(azimuth,elevation)
  let pose=initial, active=null, disposed=false
  const get=()=>lightPose(pose.azimuth,pose.elevation)
  function set({azimuth=pose.azimuth,elevation=pose.elevation}={}) {
    if (disposed) return
    pose=lightPose(azimuth,elevation)
    onChange(get())
  }
  function start(e) {
    if (active || e.button!==0 || e.isPrimary===false) return
    element.setPointerCapture(e.pointerId)
    active={id:e.pointerId,x:e.clientX,y:e.clientY}
    element.focus({preventScroll:true})
  }
  function move(e) {
    if (!active || active.id!==e.pointerId) return
    const {width,height}=element.getBoundingClientRect()
    const dx=e.clientX-active.x, dy=e.clientY-active.y
    active.x=e.clientX; active.y=e.clientY
    if (width>0 && height>0)
      set({azimuth:pose.azimuth+360*dx/width,elevation:pose.elevation-88*dy/height})
  }
  function end(e) {
    if (!active || active.id!==e.pointerId) return
    active=null
    if (element.hasPointerCapture(e.pointerId)) element.releasePointerCapture(e.pointerId)
  }
  function key(e) {
    if (e.target!==element || e.altKey || e.ctrlKey || e.metaKey) return
    const step=e.shiftKey?1:5
    const commands={
      ArrowLeft:{azimuth:pose.azimuth-step}, ArrowRight:{azimuth:pose.azimuth+step},
      ArrowDown:{elevation:pose.elevation-step}, ArrowUp:{elevation:pose.elevation+step}, Home:initial
    }
    if (!Object.hasOwn(commands,e.key)) return
    e.preventDefault()
    set(commands[e.key])
  }
  const listeners={pointerdown:start,pointermove:move,pointerup:end,
    pointercancel:end,lostpointercapture:end,keydown:key}
  const touch=element.style.touchAction, tab=element.getAttribute('tabindex')
  if (element.tabIndex<0) element.tabIndex=0
  element.style.touchAction='none'
  for (const [type,fn] of Object.entries(listeners)) element.addEventListener(type,fn)
  function dispose() {
    if (disposed) return
    disposed=true
    if (active) end({pointerId:active.id})
    for (const [type,fn] of Object.entries(listeners)) element.removeEventListener(type,fn)
    element.style.touchAction=touch
    if (tab===null) element.removeAttribute('tabindex')
    else element.setAttribute('tabindex',tab)
  }
  try { onChange(get()) } catch (error) { dispose(); throw error }
  return {get,set,dispose}
}
