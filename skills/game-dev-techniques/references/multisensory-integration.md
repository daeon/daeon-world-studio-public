# Multisensory Integration

When a contact looks heavy and sounds weak, first establish whether there was one contact, many contacts, or a false estimate. The host writes accepted events. Simulation Architect owns the causal model. Views may drop detail without changing the next physical tick.

## Separate the incident from the measurements

A one-time incident carries world epoch, unique ID, source, tick, position in metres, frame revision, kind, magnitude with units, surface and an expiry tick. Use a sequence number when the same source can commit twice in one tick. Continuous samples carry their interval, positive load, relative velocity and slip in declared units. Record unsupported values as unknown. A guessed force derived from a camera bump is poor evidence.

For a loaded tire, compare the combined longitudinal and lateral demand with the available load-dependent grip. Saturating independently can create extra traction in a corner. For a hard landing, aggregate one supported transition with a stable airborne threshold to reject contact chatter. A dynamic solver might supply impulse in N·s. A controller may supply closing speed in m/s. Calibrate separately. Compare timestep changes before assigning a loudness curve.

| Change | Preserve | Refresh |
|---|---|---|
| Camera cut | Physical event IDs, anchored sound and existing trail | Image history and camera smoothing |
| Origin shift | Earth positions and velocities in the new basis | Local endpoints together, including previous samples |
| Time seek | State restored at the requested tick | New epoch, transient eligibility, clock and desired loops |
| Quality change | Host inputs, state and committed events | Optional shading, emissions and voice density |
| Invalid pose | Healthy actors and the last finite checkpoint | Isolate and diagnose the affected body before reuse |

## Falsify the proposed connection

Run the same input with dust absent, then with sound absent. Compare the first differing host tick, event IDs, each first available cue and the last useful input. A missing ID belongs to the producer. Matching IDs with different effects suggest admission or display costs. Preserve physically justified delays such as a distant thunder arrival. Simultaneous onset is a hypothesis.

For a fast object, sweep its shape across the proposed displacement when point samples miss thin geometry. Test stationary and moving obstacles. Use smaller substeps only where the residual error matters. Keep sleeping objects responsive to a wake event.

**Study.** Rapier’s [vehicle impulses](https://github.com/dimforge/rapier/blob/475caa3ff4646fd9a796b67d14116256f4962bc7/src/control/ray_cast_vehicle_controller.rs) and [invalid-state containment](https://github.com/dimforge/rapier/blob/475caa3ff4646fd9a796b67d14116256f4962bc7/src/pipeline/physics_pipeline/quarantine.rs). The Verification Studio field lab provides optional reference adapters for testing these boundaries.
