# Technique contract

Use this record to turn a named technique into reviewable work. Scale it to the task: a few sentences for a small local adjustment, a structured record for a system with significant integration risk. Do not require a separate document for every feature.

## Contents

- [Define the boundary](#define-the-boundary)
- [Compare before committing](#compare-before-committing)
- [Reusable record](#reusable-record)
- [Show observable acceptance](#show-observable-acceptance)
- [Compose techniques carefully](#compose-techniques-carefully)
- [Record evidence honestly](#record-evidence-honestly)
- [Extend the catalog](#extend-the-catalog)

## Define the boundary

Specify an outcome someone can observe: a jump registers after a slightly late press, a player can recover a saved match, a blind player can identify the currently selected action, a simulation stays responsive at its required population. "Use advanced technology" is not an outcome.

Identify the owner of each state variable, when it changes, and who may observe or modify it. Express rules independently of rendering when they must survive replays, saves, ports or networking. Document the simplification deliberately chosen for the intended experience.

Choose a time and units vocabulary. Distinguish simulation seconds, presentation seconds, audio sample time, wall-clock timestamps and sequence numbers. Distinguish world, local, screen and normalized coordinates. Document conversions at boundaries rather than scattering them through code.

## Compare before committing

Compare the current implementation with at most a few plausible alternatives. Include an authored/baked/simple option when relevant. Do not mistake a long feature list for a benefit.

| Decision dimension | Useful question |
|---|---|
| Experience | Which player action or understanding improves? |
| Feasibility | Does the target engine, renderer and hardware support it? |
| Scope | Can the team finish the content and tooling it requires? |
| Runtime cost | Which resource grows with actors, pixels, states or players? |
| Production cost | Who authors, tunes, debugs and maintains it? |
| Coupling | What does it change about saves, networking, input or content? |
| Failure | What observation would cause rejection? |
| Confidence | Which claims are measured, sourced or merely assumed? |

Use qualitative judgments unless measured data or a user-supplied scoring model justifies numerical comparisons. Break ties with a small experiment that changes the decision.

## Reusable record

Adapt this template; omit irrelevant fields. The example schema is a documentation convention, not a mandatory runtime API.

```yaml
id: descriptive-lowercase-id
name: Human-readable technique
status: proposed
problem: Observable player or production problem
experience: Intended player outcome
context:
  genre_axes: []
  engine_and_version: unknown
  platform_and_hardware: unknown
  existing_implementation: unknown
fit:
  use_when: []
  avoid_when: []
  baseline: Existing or simplest adequate alternative
mechanism:
  description: Algorithm or authoring method
  inputs: []
  outputs: []
  authority: Owner of state and allowed writers
  clock_and_units: Explicit units and update schedule
  parameters: []
  invariants: []
integration:
  dependencies: []
  lifecycle: Startup, reset, pause, teardown as applicable
  persistence_and_networking: Relevant state and compatibility
  accessibility: Required alternatives and readability
  budget: Agreed limit or clearly labeled assumption
  failure_and_fallback: Defined degraded behavior
validation:
  demo: Reproducible scene, rule position or command
  baseline_comparison: Controlled comparison
  acceptance: []
  rejection_conditions: []
evidence:
  checked_environment: unknown
  commands_and_results: []
  observations: []
  limitations: []
provenance:
  sources: []
  license_scope: Verify separately for code and assets
  version_or_date_checked: unknown
```

## Show observable acceptance

| Technique | Acceptance example | Rejection example |
|---|---|---|
| Input buffering | A press within the specified window executes exactly once on the next valid transition | Holding or rebinding a button duplicates the action |
| Spring motion | The chosen response remains bounded through a frame stall and resets after teleport | Cosmetic motion changes a collision outcome unintentionally |
| Turn commands | Retrying the same accepted command returns the same outcome without repeating costs | Reconnect duplicates a card play or reveals a private hand |
| Narrative state | Every required continuation is reachable and reload preserves established facts | A choice silently loses a consequence or softlocks a required path |
| Procedural level | Required objectives are reachable under actual movement rules for the sampled seeds | Visual connectivity exists but keys or traversal rules make completion impossible |
| Accessible menu | Complete an actual settings-to-play journey using the supported alternative input | Focus escapes a modal or a critical choice lacks an accessible label |
| Offline progression | Elapsed-time integration handles the declared cap and clock anomalies consistently | A retry grants rewards twice or a device-clock jump creates unlimited value |

Choose project-specific tolerances before measurement. Do not copy numerical targets from unrelated games or invent user research. "Looks better" may be a useful subjective judgment, but name who assessed it and what comparison was made.

## Compose techniques carefully

Check the joints, not only each component:

- Motion: animation/root motion, collision, camera smoothing and network correction must agree on who controls position.
- Color: lighting, transparency, antialiasing, LUTs and palette quantization must use compatible color spaces and processing order.
- Simulation: navigation, destruction and procedural generation must update the same collision and traversability model.
- Persistence: generated content needs stable identity and generator versioning when saves refer to it.
- Audio: replay, rollback or retries must not duplicate one-shot playback or irreversible external actions.
- Interface: input remapping must update prompts, tutorials and focus navigation as well as gameplay bindings.
- Runtime AI: validate suggestions against authoritative game state before applying them; keep a bounded fallback.

Write one integration scenario that crosses the most fragile boundary. Avoid a large suite that merely restates implementation details.

## Record evidence honestly

Use distinct evidence labels: **proposed**, **implemented**, **syntax/build checked**, **behavior tested**, **target-device profiled**, and **player assessed**. Treat these as separate evidence dimensions where appropriate, not a universal linear certification ladder.

Record hardware, build mode, engine version, scenario, input/seed, resolution, sample duration and relevant settings alongside performance claims. Preserve failed observations that constrain the result. Do not reuse one engine's successful measurement as proof for another engine, target or workload.

Mark unknowns explicitly. When no environment is available, finish the design, code or reviewable artifact that is possible and list the exact unperformed checks. Never silently convert expected behavior into observed behavior.

## Extend the catalog

Add a technique only for a distinct reusable mechanism or decision. Avoid adding synonyms as separate techniques solely to increase coverage.

Place detailed use/avoid/mechanism/proof guidance in the appropriate Markdown reference. Add one routing entry to `techniques.json` with a unique stable ID, name, domain, summary, tags and reference path. Preserve existing IDs used by project records. Use source URLs and version constraints for externally derived algorithms or APIs.

The selector supports file or file-plus-heading references. After an authorized catalog update, run `python3 <skill-root>/scripts/techniques.py validate` and exercise a representative query. The validator checks local structure and links; it does not validate algorithm correctness or external licenses.
