# Improving a build across sessions

Start with a decision that a player can notice. Name one gain and one thing that must survive. Pick the cheapest experiment that could reverse your recommendation. Stop at a supported outcome, an explicit limit, or an evidence gap. Preserve the existing studio lead, runtime writer and independent reviewer. Run the following tools from the World Architect directory with Python 3.10+. Keep trial state outside the package. When the host exposes only text resources, retrieve the named scripts and their local imports together before running them.

| Situation | Action | Evidence to keep |
| --- | --- | --- |
| One local fix | Try a reversible adjustment and its control. Consider removing an interfering effect. | One observation tied to the build, including any remaining doubt |
| Changed rule, asset or interface | Trace affected assumptions. Select the lowest-cost replay that crosses each boundary. | Changed facts, affected decisions, untouched control |
| Repeated tuning | Pin the driver and scenarios. Try one intervention, including a cheaper alternative or a degenerate strategy. | Both successes and failures, tested revision, actual path, stopping reason |
| Larger production or recovery | Reconcile the last accepted job or build. Inspect what is still missing before creating anything. | Job identity, output digest, reviewer, estimated cost and fallback |

Do not import these procedures into a design-only conversation. Use a local project directory for persistent state. Never put credentials, personal input recordings, private prompts or unrelated files in that directory. The scripts accept trusted local programs, game checkouts and data. They do not sandbox executable code. Resolve code, weight, dependency and input rights separately. An operator's note remains an assertion until verified with actual evidence.

## What needs a retest?

Record the facts behind valuable approvals in a small graph. In [the example](impact-map.json), a different speed limit reaches jump distance, camera lead, warning timing and readout. A display multiplier affects only the readout. A wetness change reaches highlights without replacing the asphalt boundaries. Use the project's units. The example gravity is a multiplier.

```sh
python3 -B scripts/impact.py references/impact-map.json references/impact-before.json references/impact-after.json
```

Each decision has an owner, an observable check and a list of dependencies on other decisions or named facts. Compare snapshots with the same units. The output orders checks upstream first. Exit 0 means no declared change, 1 indicates a retest or malformed input with an error, and 2 signals incomplete coverage or invalid CLI usage. Missing or unknown facts never imply approval. Resolve scope against the actual diff and code, then update only genuinely stale evidence. Include material and asset fingerprints as facts for downstream build checks.

## Which version earns the next trial?

1. Pin the goal, named metric, direction, margin, scenario list, protected checks, matched conditions, evidence level, repeats, per-run timeout and attempt limit. Choose the hardest plausible failure, at least one representative route and a separate held-out test. Match a player's strategy, the exact input trace or a common prefix according to the claim.
2. Stage only the build under test. For the included open fixture, supply a directory containing `config.json` (see [probe-contract.md](probe-contract.md)). Keep Git metadata, environments, dependency trees, links and secrets out. The Python runner receives the fresh build copy as its only argument, reads the conditions, evidence label and scenario names on stdin, and writes one JSON object on stdout. It must observe the actual build. An independent reviewer controls any higher-level assessment.
3. Use [the open probe contract](probe-contract.md) to build source fixtures. The starter runner pins Node and the probe fingerprint, checks a zero-input omission control, and compares the actual route hash across seeds. Record checks before looking at results. A better score does not excuse a missed action.
4. On rejection, resume from a verified export of the best build. Preserve the failed hypothesis. After two consecutive rejections, inspect the first failure and change the hypothesis before another attempt. For a changed rule that intentionally splits branches, design a fresh comparison around the shared prefix. Never hide the divergence.
5. Confirm the retained artifact with an independent replay and an unseen condition. Use [strict evidence](strict-evidence.md) for any claim about release, device, host, listening or player experience. The ranking tool validates reports and bytes. It cannot certify an observer.

```sh
python3 -B scripts/probe_runner.py --contract > /tmp/probe-contract.json
python3 -B scripts/playtest.py /tmp/probe-run init /tmp/probe-contract.json scripts/probe_runner.py /work/control
python3 -B scripts/playtest.py /tmp/probe-run try scripts/probe_runner.py /work/trial "Adjust the timing window"
python3 -B scripts/playtest.py /tmp/probe-run status
python3 -B scripts/playtest.py /tmp/probe-run restore /work/recovered
```

For a prepared queue, use `batch scripts/probe_runner.py queue.json` after the ledger path. Each JSON array entry has a build path and reason. It pauses on review, invalid evidence or rethink. Use `try ... --rethink "new hypothesis"` for a deliberate change of direction. Each candidate, including a failed one, consumes an attempt. The driver checks each scenario on each repeat and requires fresh run IDs, a nonempty observation, the declared finite metric, the exact boolean check set and a stable match signature. Reject any failing check, route mismatch or opposite movement of a scenario median. Retain only a gain exceeding the declared margin in at least one scenario. The last accepted build stays available as a content-addressed snapshot. Restore always writes a new destination. If a process dies, inspect status and confirm it stopped before `interrupt TICKET`. Never interrupt an active worker to duplicate its work.

The [starter runner](../scripts/probe_runner.py) shows the full protocol. For another project use its native build and test commands, respecting the pinned engine version. Record a new manifest when code, driver dependencies, device or test policy changes. The ledger checks the runner file itself. Pin its transitive dependencies in conditions. Never infer unbiased generalization from a suite used for tuning.

## Recover assets and share the same tools

Use [the job record](asset-job.json) for outputs that may be regenerated or lost across sessions. Keep a stable project key. Record the exact tool and model versions, all input files and dependencies, arguments, settings, source rights, estimated cost with unit, fallback and acceptance test. Input paths in the specification are relative to the shell's current directory. Reserve creates an identity from production settings and input fingerprints. Two workers requesting the same job receive the same ID. Do not repeat submission on an existing reservation. If the desired source changes, reserve a new fingerprint. A conflict on terms requires reconciliation.

```sh
python3 -B scripts/asset_jobs.py /tmp/jobs reserve references/asset-job.json
# Use the id returned by reserve as JOB
python3 -B scripts/asset_jobs.py /tmp/jobs run "$JOB" -- node '{input:renderer}' bank '{input:recipe}' '{out}'
python3 -B scripts/asset_jobs.py /tmp/jobs status "$JOB"
python3 -B scripts/asset_jobs.py /tmp/jobs export "$JOB" /tmp/streak-candidate
```

The local runner accepts explicit zero-cost commands, stages copies including declared sibling modules, records a log and snapshots the result. Use an executable on PATH or an absolute path. Placeholders occupy whole arguments. Review the exact invocation against the reserved recipe. Use the same interface for [material families](../../rendering-architect/references/material-family.md), [shape and rig candidates](../../3d-asset-director/references/candidates.md) and [sound](../../game-audio/references/audio-tools.md). Retrieve the owning studio's references through that package when resources are scoped. Run the matching readiness probe before any expensive trial.

For external providers the ledger records existing authorized work. It never purchases or submits requests itself. Use `submit JOB PROVIDER_ID NOTE` to bind an external record. Keep the reservation even if an ID has yet to arrive. On timeout mark `uncertain JOB NOTE` and resume with a status lookup at the original provider. Only mark `failed JOB NOTE` once the outcome is known. After retrieval use `collect JOB PATH NOTE`. For a retry after a verified failure include the prior ID and a deliberate retry number in settings. Never retry an unresolved request under a new key.

A collected output starts as a candidate. Keep the initial asset playable. Review scale, silhouette, channels, hearing, timing or contact in the target as appropriate. Record `accept JOB NOTE` or `reject JOB NOTE` with a reference to actual review evidence. The ledger never installs, replaces, publishes or certifies an asset automatically. Keep distributed workers on the same authoritative ledger or reconcile before dispatch. Store SQLite on a local filesystem and preserve the snapshots alongside it.

## Sources and scope

The [design-change workflow](https://github.com/Donchitos/Claude-Code-Game-Studios/blob/main/.claude/skills/propagate-design-change/SKILL.md), [Game Loop journal](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/main/skills/workflows/game-loop/scripts/game_loop.py) and [Genex job lifecycle](https://github.com/genex-games/genex-desktop/blob/dev/docs/PLUGIN_GUIDE.md) informed these original implementations. Their models, cloud accounts and plugins are optional. See [the v5.0 release notes](v5.0-release.md).

For a zero-cost material job use the [repair recipe](material-job.json) from the same directory. Use a new ledger or the same one with the returned material ID as JOB.

```sh
python3 -B scripts/asset_jobs.py /tmp/jobs reserve references/material-job.json
python3 -B scripts/asset_jobs.py /tmp/jobs run "$JOB" -- python3 -B '{input:baker}' bake '{out}' --seed 91 --weather 35 --sizes 512 256 128
```

Treat the native Material Maker graph and the Python surface family as distinct source assets. Check the profile on .ptex export. A missing external tool warrants a separate local trial with its own provenance.

## Verifying runtime catalog integrity

Run `python3 -B scripts/catalog.py` to verify the runtime role catalog and compatibility views. Authoring-time corpus updates (`case-corpus.json`), blinded routing evaluations, and full release regression suites live in the source repository outside runtime plugin exports.
