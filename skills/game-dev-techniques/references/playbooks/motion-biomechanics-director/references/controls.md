# Select a control with the power to disprove the claim

## Cases

A runner on a train can cover metres between footfall and release while the shoe is perfectly planted. Transform the contact into the current platform's local space. Measure tangential travel only over the supported interval, plus maximum normal separation. Split stance around a heel-to-toe roll so that the chosen point remains a real contact. Compare idle, pivot, acceleration and a support change. Fix support motion before adding leg stretch.

For a wing, mark the shoulder, wrist, outer primary, head and tail. Trace both sides through a loaded stroke, recovery, bank reversal, tuck, flare and rest. Test under two camera distances and with secondary motion suppressed. A physically valid gain can be hard to read if the camera compensates completely or if feathers move in phase like a board. Stabilize a gaze relative to a meaningful target. An eyes-level turn is appropriate for some flying animals, while a diving animal may deliberately track prey below.

For a looping fin or articulated swimmer, distinguish relative fluid speed from world speed. Repeat the same stroke into and with a current. Keep traveling waves continuous through steering. A cosmetic wake can be delayed and independent. If it can propel another body, define the coupling with Simulation Architect and test its dissipation.

## Interpretation

Express phase in cycles, with an explicit start landmark and wrapping convention. Count crossed events with unwrapped phase, including a boundary straddled by a slow frame. For a power profile P measured in W/kg, integrate P times elapsed seconds only while work is available. Normalize the profile by its cycle integral when varying cadence. Sample or subdivide short pulses to avoid frame-dependent impulses. Challenge repeated tapping, zero-speed division, fatigue, saturation and automatic safety corrections. A physically inspired control law is a model. Report its assumptions.

For a matched test run `python3 scripts/paired.py < traces.json`. Both arrays hold [seconds, altitude metres, airspeed metres per second, reserve J/kg]. The first row must match. Keep start, inputs, ambient field and tick schedule fixed outside the script. For a work intervention, disable the work channel after recording the common state. For a presentation control, disable only the art. The script reports final differences A minus B and maximum state divergence by quantity. Compare a whole trace because trajectories can reconverge. A scalar energy comparison assumes the same frame of reference and does not account for wind shear, drag or collision. For walking, use support-relative errors instead.

```json
{"a":[[0,10,12,20],[1,11,12,9]],"b":[[0,10,12,20],[1,10,12,20]]}
```
