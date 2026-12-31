# Consequence Lab

Two devices can simulate the same crossing while only one rider sees the cue to turn. Compare the event, its presentation and the remaining choice.

## Run a comparison

Run from the repository root with Python 3.10 or later. The standard library is enough.

```sh
python3 -B tools/world_studio.py consequence-lab --list
python3 -B tools/world_studio.py consequence-lab structure priorities fidelity
python3 -B tools/world_studio.py consequence-lab
```

From the installed Replay & Verification playbook directory use `python3 -B scripts/consequence_lab.py` with the same arguments. Omit case names to run all ten focused comparisons and the festival crossing.

Find the first difference between `baseline` and `variant` before reading the `decision`. Inspect `fault` and `checks`. If `fault_detected` is false, the probe missed its planted defect.

## Choose the smallest useful case

| Case | What to look for | When to reconsider |
|---|---|---|
| `structure` | Move one missing hook. The same load either holds or warns before a local release. The flag stays up. | Restore the hook during the warning. If no intervention changes a choice, try one authored bend. |
| `cascade` | Isolate a relay. The mill receives delayed signals through another path. The independent well stays on and the isolated line stays off. | A single timed fade may suffice when no alternate supply matters. |
| `biomechanics` | Compare effort after a climb at two draw rates. Updating only during draws changes recovery despite identical heights. | Try level travel. Keep a simpler pose if observers cannot read the prior effort. |
| `presence` | A wider ripple reaches a buoy. Only the landing pad activates. | Disable ripples and recheck contact. If the wave should move something physically, give that response a host rule. |
| `lifecycle` | A deckhand catches a rope. A stale return request must fail even when the final owner matches. | Inspect each handoff. Pool interchangeable props once no outstanding action can address them. |
| `sequencing` | Reverse receiver order. One hailstone breaks shelter, the next sees the opening and a fragment arrives later. | If a whole volley should share cover, sample once per volley. |
| `cinematic` | Shorten history, then remove an approach sample. A complete low pass survives trimming. A gap invalidates the clip. | Skip playback and compare the resume state. Decline a cut that obscures the cause. |
| `witness` | Exclude blocked and cropped views before comparing angle diversity. Preserve eligible manual picks. | For direct comparisons, lock the angle. Reject a pair that requires a hidden subject. |
| `priorities` | Compete for two slots during a burst. Warning and contact should survive unrelated debris. | Remove the reservation if another reliable cue preserves both decisions in motion. |
| `fidelity` | Coalesce draws during sustained synthetic pressure. The rail crossing still belongs to tick 6 even if shown at tick 7. | A missed input or shifted crossing invalidates the cheaper mode. Check real costs separately. |

## Read the festival crossing

Run `python3 -B tools/world_studio.py consequence-lab crossing` from the repository root.

The full view shows a canopy warning at tick 6, the lighter view at tick 7. Both let the scripted rider turn at tick 8 and finish via the arcade at 15. When lanterns crowd out the warning, the rider reaches the mill at 14 and waits until 16. Loose silk interrupts the water clock identically in all three runs.

Replay the same turn input with the warning hidden. Arrival should match. Then repair the canopy after the warning but before release. The mill now wins. A warning can signal a genuine risk without dictating a route.

These fixtures use invented timings, visibility rules and costs. Follow [Simulation Lab](lab.md) to compare real host traces with fixed inputs. Measure delays on the target device and ask unprompted players what they could predict before a second fork.
