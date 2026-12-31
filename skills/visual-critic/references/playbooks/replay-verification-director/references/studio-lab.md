# Studio Lab

When a scene changes an action or what a witness can know, extend the comparison with [Consequence Lab](consequence-lab.md). The festival crossing isolates a missed warning under pressure.

Start with the moment the player should remember. For a rooftop arrival, should a tall wind tower dominate the city, or should low roofs open a view across it? Test both at the same approach speed. A larger visible angle can help a reveal but cannot decide which skyline feels right.

Run the standalone comparison from this playbook directory with Python 3.10 or later. No downloads, services or game files are needed.

```sh
python3 -B scripts/studio_lab.py --list
python3 -B scripts/studio_lab.py visual world
python3 -B scripts/studio_lab.py
```

The full JSON report contains 18 paired comparisons. Each lab repeats its baseline, compares two alternatives to it, injects a known failure and checks that the failure is detectable. A passing check means the synthetic model behaved as expected. It cannot select a creative winner, predict device speed or establish a human response.

| Lab | Experiment and measurement | Failure control |
|---|---|---|
| visual | Raise a tower or lower the roof in front of it. Track exposed vertical angle at 21 viewpoints on a 20 m approach. | A wall hides the entire subject. |
| world | Compare a market bypass and a district loop. Remove every link in turn and count sites still reachable from the start. | The start is isolated before any closure. |
| motion | Compare stronger braking and delayed braking at 120 Hz. Measure overshoot past a 4 m ledge during half a second. | A delayed response crosses the ledge. |
| gameplay | Compare a faster jump and shorter recovery with a safe 30 s trip. Add expected recovery time at assumed miss rates of 10% and 50%. | The shortcut dominates both scenarios. |
| acoustic | Compare more wall attenuation and a quieter background. Estimate the direct and obstructed margins over the background in dB. | A bell leaks through a wall at full level. |
| perception | Compare an early interrupted shadow and a continuous ridge cue. Measure uninterrupted travel before a turn at 20 m/s. | Complete occlusion removes the warning. |
| performance | Compare less frequent streaming bursts and a cheaper distant layer. Count frames above 16.67 ms in a synthetic 240-frame tape. | Every frame is late. |
| experimental | Shift and widen a sand curtain independently and together. Count clear columns across the landmark. The interaction is the combined result minus each single result plus the baseline. | Total whiteout hides the landmark. |
| judgment | Simulate a split vote, preference for a proposal and preference for the original. Count ties and exclusions separately. | Unmatched routes invalidate the votes. |

## From a comparison to a decision

In the performance fixture, caching leaves four late frames while the cheaper layer leaves zero. This suggests a useful follow-up. Capture both on the target phone after warm-up, then check whether the cheaper skyline still gives the promised reveal on the return route. If it loses the landmark, keep the silhouette and simplify the detail behind it. These are invented costs. Never label them as measured frame rates.

For a game adapter, keep the production build, path, control input, lens and quality preset fixed except for the stated intervention. Record the changed parameter, initial conditions and raw samples. Retain the original and the losing proposal. See [Simulation Lab](lab.md) for replay comparisons. Compare an unseen route at a lower setting. A result confined to a showcase shot should trigger another design pass.

## Optional independent comparison

Use one matched pair per file. Hide authors and labels, vary presentation order, ask each independent observer to describe the difference before stating a preference and restore consistent A and B labels afterward. Preserve the comments and raw evidence outside the scoreboard. Use a fresh file for another pair. This synthetic example shows the format.

```json
[
  {"reviewer":"observer-1","blind":true,"independent":true,"same_route":true,"protected":true,"choice":"tie"},
  {"reviewer":"observer-2","blind":true,"independent":true,"same_route":true,"protected":true,"choice":"B"}
]
```

```sh
python3 -B scripts/studio_lab.py judgment --reviews reviews.json
```

Mark protected true only when the agreed control survived. The reported_ballots section stays separate from fixtures. A false flag excludes that ballot and causes exit 1, as does any failed synthetic check. Duplicate reviewers, invalid fields and unknown labs cause exit 2. Clean comparisons exit 0. The reader cannot authenticate declarations or establish independence. A tie is valid. No vote authorizes a release.
