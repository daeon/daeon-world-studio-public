# Player Experience in Simulation Lab

Try [Wind School](../scripts/wind-school.html) in English or Persian. From the plugin or repository root serve the skills folder locally with `python3 -m http.server 8000 --bind 127.0.0.1 --directory skills`. Open [the practice screen](http://127.0.0.1:8000/visual-critic/references/playbooks/replay-verification-director/scripts/wind-school.html). A gust shifts the bird one lane. Try a wrong turn, request help and then solve the opposite gust independently. Changing languages preserves physical direction. Skip and restart are immediate. This exercise keeps state only in the current tab.

Run the [offline runner](../scripts/player-lab.mjs) with Node 22+ from the complete or core plugin root.

```sh
LAB=skills/visual-critic/references/playbooks/replay-verification-director/scripts
node "$LAB/player-lab.mjs" --records first.json
node "$LAB/player-lab.mjs" --records second.json
node "$LAB/compare.mjs" first.json second.json
```

The repository shortcut is `python3 -B tools/world_studio.py player-lab`. The summary prints risks, per-pair counts, cadence agreement and a model hash. Preserve the summary beside exported records. The hash includes imported helper sources. Replay rows separately identify the harness and adapter. Compare like builds before interpreting a change. Exports refuse overwrite. Exit 1 signals a missed contract, exit 2 an execution or argument error.

Each pair feeds a control and an altered tape through [Simulation Lab](lab.md) at 30, 60, 90 and 120 presentation schedules per second against a fixed 60 Hz step. Four controls must pass and zero faults may escape per pair. A stable replay can reproduce a defective design. Require both a discriminating check and consistent playback.

| Scripted situation | Deliberate change | What to inspect outside the fixture |
|---|---|---|
| Beginner | Reuse the first approach | Does an unfamiliar ledge invite the right turn? |
| Curious explorer | Force help during stillness | Is someone lost or admiring the view? |
| One-handed grip | Swap side or shrink the hit area | Can a real thumb hold steering and reach the target? |
| Impatient retry | Celebrate before refusal or drop unfinished visits | Was a second purchase expected? |
| Experienced pilot | Add a hint during the second attempt | Can they predict a third approach? |
| Return after 30 days | Deliver a previous run’s result on restore | Is the current mapping discoverable? |
| Assistive controls | Suppress a quiet label or clip mixed Persian copy | Verify focus, speech, reading order and font shaping |
| Skips every tutorial | Lose the selected return route | Can the visitor find practice later? |

The return fixture models a saved session boundary. It makes no measurement of elapsed time or memory. Tapes exercise contracts on supplied data. They do not render frames, simulate human intent or establish phone performance. Replace one tape with a captured sequence stripped of identifiers, bind a real host adapter, and preserve a known failure. Use [UX Research Lab](ux-research-lab.md) for comprehension and [Player Analytics Director](player-analytics-director.md) for cohort limits.
