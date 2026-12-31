# Cinematic Lab

A shot of the wheel gives way to an arch. The wheel and arch align, yet the player misses the gate. Test three explanations independently. Was the gate released on the host? Was the change presented? Could a first-time visitor interpret it in time? The first two can be examined with traces. Ask people about the third.

## Run a controlled comparison

Use Node 22 or later. From the replay verification playbook, run `node scripts/cinematic-lab.mjs` for a read-only check. Append a fresh writable path prefix to save the JSON summary by configuration and a self-contained HTML comparison. From the repository root the equivalent is `python3 -B tools/world_studio.py cinematic-lab take`. Open the generated take.html locally. The template in scripts needs the generated data. Nothing starts on import, records a session or contacts a server.

Choose an experiment, go to the first fault, step back one sample and compare the control. Play across the boundary. A single bad frame may vanish on a normal-speed pass. Vertical bars show excess error relative to that probe's own tolerances. Their heights cannot rank severity across experiments. The review shows one 60 Hz portrait take with interruption, reversal, warp and normal motion. The JSON covers the whole matrix.

## What is tested

The reference slate runs for three seconds on a fixed 120 Hz host clock. Sample at 30, 60 or 120 Hz. Cross portrait and landscape, standard and lower detail, full and reduced motion, interruption and completion, reversal and continuation, normal and accelerated travel. The 192 configurations produce 3,072 comparisons. Steering and travel select one of four host tapes. Each control is checked once and reused for sixteen isolated faults. Shared samples across cadences are compared in 64 groups. Missing frames, broken sample order, nonfinite measurements or a changed host invalidate the comparison.

| Experiment | Controlled observation | What would change the recommendation |
|---|---|---|
| Gaze tracking | Screen margin at an open aperture | A deliberately hidden route needs another clue, not necessarily a wider view. |
| Steering reversal | Play heading through a manual takeover | A requested target lock has its own exit contract. |
| Zoom | Two points on one ray retain registration | Camera translation is expected to separate them. |
| Warp | Transient follows angular rate and settles | Persistent optical flow may correctly describe travel. |
| Seam | Registered edge travels through the splice | A deliberate jump in time may deserve a discontinuity. |
| Contact | Deformed pad stays on a moving support | A slide needs a tangential path instead of a fixed pad. |
| Handoff | One driver and continuous position after a between-frame release | A thrown prop would need a ballistic witness. |
| Marker | A blocked contact disappears and reprojects on return | A compass may intentionally point through an obstacle. |
| Weave | Integrated stripe coverage over whole periods stays stable | For a visible thread compare the actual partial footprint. |
| Material history | Earlier exposure stops at a replacement | Reclaimed material can retain previous wear. |
| Lens | Foreground depth blocks both original and displaced samples | A visor attached to the eye can bend nearer layers. |
| Silent story | Effort precedes release and the changed state remains visible | A mystery may deliberately conceal a cause. Test comprehension separately. |
| Audio | Each scheduled event ID occurs once in its interval | Reverberation may continue without a second onset. |
| Interruption | An optional view ends at skip or completion | A committed world change may remain after the insert closes. |
| Comfort | Secondary roll obeys the selected limit | Comfort needs an observer even at zero roll. |
| Quality | Warning size survives the drop and recovery | The fixture's 12 pixels are a synthetic threshold, not a general design target. |

## Transfer a finding

[Presentation helpers](../scripts/cinematic-model.mjs) use radians, seconds, positive forward Z and final display pixels. The sample camera takes a vertical field of view. Blocker depth is axial in camera space. Rigid handoff math assumes yaw-only mounts. Use full transforms, deformation and independent world-space observations on a real rig. The stripe calculation integrates a one-dimensional box. The reveal helper expects caller-supplied alpha and path progress. Neither is a GPU implementation.

Import `present`, `sampleConfig` and `inspect` from [the lab](../scripts/cinematic-lab.mjs) to replace one observed channel on the reference tape. For instance, to test a missing onset at the first 60 Hz sample after release from this playbook directory, run the following.

```sh
node --input-type=module <<'JS'
import {sampleConfig as c,present,inspect} from './scripts/cinematic-lab.mjs'
const rows=present(c)
rows.find(f=>f.tick===276).sounds=[]
console.log(inspect(c,rows).first)
JS
```

Expect the audio discrepancy at tick 276. Do not substitute unrelated gameplay rows for this known trajectory. For a real project use the [Simulation Lab adapter](lab.md) for host replay and record independent display samples with frame, tick, view owner, measured contact or marker, and cue IDs. Match the input tape, seed, scene state, build, viewport and exposure. Account for interpolation and output latency. Reject a partial capture. Reproduce the suspected mistake independently, then remove the treatment. If the control also fails, start earlier.

For the physical-device check, capture cold entry, a sustained turn and warm return in both orientations. Record device, quality, p50/p95/p99 frame intervals and missed warnings. Compare with the effect disabled. A 60 Hz target allows about 16.67 ms for the entire frame. These synthetic schedules measure no GPU work. For human review randomize which take appears first, include an uncut option, ask for the next safe action and record corrections and discomfort separately. Keep unfamiliar readers for the silent retelling. Use the [UX Research Lab](ux-research-lab.md) for evidence limits.

## Compare observations from a build

Use `node scripts/cinematic-lab.mjs --compare plan.json take.json` for paired delivery records. Prepare the plan independently before looking at the candidate. Align the display frames to an agreed timebase and host trace. Repeated ticks are legal. A different tick, host snapshot key, tape ID, absent row or invalid sample makes the pair incomparable. For irregular delivery inspect the raw frame times separately. Keep this alignment exercise separate from any timing claim.

Example plan for a two-frame boundary follows.

```json
{
  "control": "uncut-east",
  "tape": "east-4",
  "count": 2,
  "tolerancePx": 1,
  "frames": [
    {"frame":0,"tick":118,"host":"s118","view":"insert","warning":false,"anchor":null,"onsets":[]},
    {"frame":1,"tick":120,"host":"s120","view":"play","warning":true,"anchor":[95,44],"onsets":["gate/1"]}
  ]
}
```

Supply the take as an object with `build`, the same `tape` and measured `frames` using that row format. Use stable host snapshot IDs or digests, final display pixels, null for a hidden anchor, a view owner, warning visibility and ordered unique onset IDs in the preceding sample interval. Plan only checks that matter for this take. An invented ID or a copied reference is not evidence. Keep the actual capture and input tape for independent review.

Exit 0 means the supplied rows agree within the stated tolerance. Exit 1 reports the first divergent frame in each affected channel. Exit 2 means the captures could not be compared. No visible pairs yield a null maximum error. These checks cannot verify capture origin, notice a shared omission beyond the declared interval or certify comprehension.
