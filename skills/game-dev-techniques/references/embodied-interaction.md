# Embodied interaction and feedback

Adapted from Felix Yang's MIT Vitrine [interaction and game feel](https://github.com/felixpy/vitrine/blob/main/skills/vitrine-director/references/interaction-and-game-feel.md) and [soundscape contact model](https://github.com/felixpy/vitrine/blob/main/skills/vitrine-soundscape/SKILL.md). Native engine equivalents are preferred when sufficient. MIT notice: https://github.com/felixpy/vitrine/blob/main/LICENSE.

## Design the role
Choose role by promise, not genre. A witness (ambient/contemplation) should enjoy a resting world; a hand (tactile toy/instrument) manipulates one to three expressive affordances without forced failure; an operator/explorer requires legible telemetry and continuous movement; a focused player needs readable stakes and quick restart. These can overlap; do not force modes, tasks or fixed sessions.

## Input arbitration and affordance
Track pointer ID, initial hit, position/time and maximum travel. Treat a pointer released inside allowed movement/time region as click; crossing drag threshold suppresses click on release. Example initial probe 6–8 CSS px, 200 ms; tune for density, device, touch/speed and assistive preferences. Use invisible hit proxies only where target intent is unambiguous; 10–30% expansion is a starting point, check adjacent overlap. Keep logical hit target stable, keyboard alternatives and visible focus. Handle cancellation, multitouch, focus loss, pointer capture and resize without stuck gestures. Cold launch, fast repeat and disconnection must be checked.

## Camera handoff
Establish eye point, sightlines, field of view, rendered position, aim and projection; scale to actual seat, animal or structure. Switching manual and autopilot/cinematic view should preserve current displayed pose, projection and controller history or deliberately cut. Test both directions during movement; hidden integrator/pivot state may jump on the next frame. Ensure camera doesn't clip through hull or ground; reduce motion without loss of input/telemetry.

First-order smoothing with rate k (s⁻¹): x += (target-x)*(1-exp(-k*dt)), k=ln(2)/halfLife. Critically damped spring exact step for stationary target: d=x-target, e=exp(-omega*dt), b=v+omega*d, x'=target+(d+b*dt)*e; v'=(v-b*omega*dt)*e. This preserves continuous velocity but may overshoot with initial momentum; moving target requires bounded step or proper integration, not claiming exact solution. Expose unit and settling target. Test abrupt target changes, pause/resume and long frames. Keep presentation state isolated from authoritative movement.

## Physical feedback and latency
One resolved event supplies id, simTime, worldPosition, material, effective impulse, relative slip/load, emitter; include only verified fields. Impact, friction and release are distinct. Share event with visual/audio consumers; Interaction & Simulation owns source, no bidirectional effect writes. A single precise effect may suffice; no compulsory camera shake. For continuous simulation don't pause physical time to fake hitstop merely for drama. Measure input acknowledgement, simulation onset, rendered response and sound separately. Use timestamped input, known simulation step, relevant frame timing and device clocks. Cold and warm action, p95 slow tail and input loss are distinct.

## Compare
Replay same seed/inputs and same camera. Compare clear path vs blocked receiver, zero motion, rapid release, repeat and pause/resume. If a surface moves beneath stationary contact, foot travel is relative to support. Check delayed decay and unaffected region; stable redraw emits no impact. Use actual device portrait/thumb reach, sound-off, reduced motion and accessible alternative; measure live performance separately from deterministic capture. 
Examples: dune buggy released throttle or jammed at wall; distinguish slipping tire sound vs no new forward motion. Boat steering rotates console indicator without snapping viewport; manual/autopilot handoff maintains pose. Eagle tilt up should produce physical lift and wing motion, not an unrestricted upward translation. Validate glide and change in altitude at equivalent input/conditions.

## Who knows the ferry is late?

Schedules make a market feel inhabited at little cost. Add individual knowledge when a visitor can observe how news travels. A porter sees an empty berth and warns a merchant. The merchant holds a cart. Another merchant around the corner keeps unloading until word reaches them. A single fact with a source and a time can explain all three decisions. Simulate a conversation in detail only when its timing or participants can change the outcome.

Replay the delay with the porter unable to reach the merchant. Check who changes plans before the next public announcement. If everyone reacts at once, look for a direct read of global ferry state. If the result changes when the camera turns away, check whether the host tied message delivery to visible animation.
