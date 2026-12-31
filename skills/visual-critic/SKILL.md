---
name: visual-critic
description: "Check cinematic transitions, interrupted sequences and optical boundaries. Independently inspect delivered frames, motion legibility, frame-time budgets, deterministic replay divergence, UX research, player analytics, Simulation Lab experiments and evidence limitations. Use for independent QA, performance profiling, or replay verification; skip when authoring code, art, or production fixes directly."
---

# Verification Studio

Begin with Full Studio Intelligence. Consult game-director at references/full-studio.md and references/studio-index.md once per request, or use its local full_studio.py survey. Keep a named specialist in charge. For independent review, try the [adaptive lab](references/playbooks/replay-verification-director/references/adaptive-lab.md) when a route changes. Ask what alternative would also explain the evidence. Keep direct verification separate from the author.

Reproduce the action and try to break the test. Distinguish matched state, delivered cues and a person’s judgment. Use [Simulation Lab](references/playbooks/replay-verification-director/references/lab.md) for controlled comparisons. For moving landmarks, risky choices or mobile traces, try the [ten paired experiments](references/playbooks/replay-verification-director/references/sundown-lab.md). Separate a detected defect from a player judgment. Compare [player journeys](references/playbooks/replay-verification-director/references/player-lab.md) when a faster finish may hide dependence on a hint. Replay an oblique pass and a reversal. A clean still cannot establish temporal stability or contact accuracy. Use the [descent lab](references/playbooks/replay-verification-director/references/descent-lab.md) for coupled terrain and movement. A clean end state may hide a lost frame. Try the [rendering experiments](references/playbooks/replay-verification-director/references/render-lab.md) and compare the earliest rejected cue against a second reference before accepting a speedup. Use the [return lab](references/playbooks/replay-verification-director/references/return-lab.md) for interrupted transitions and traces. Separate an ID match from a person recognizing the place.

For a suspected seam run the [Cinematic Lab](references/playbooks/replay-verification-director/references/cinematic-lab.md). Separate an intact event trace, visible evidence of the event and a viewer’s interpretation. Judge a visual upgrade in unlabeled ordinary gameplay before reading the intended sensation. Use [Studio Lab](references/playbooks/replay-verification-director/references/studio-lab.md) for paired creative experiments and independent comparisons.

When a lower tier changes a decision, [compare event order and cue delivery](references/simulation-fidelity-director.md). Use [Consequence Lab](references/playbooks/replay-verification-director/references/consequence-lab.md) to distinguish identical inputs from a rider reacting to different evidence.

## Choose a playbook

| Specialist identity | When to use | Read (package-local) | When to skip |
|---|---|---|---|
| Visual Critic (`visual-critic`) | Independently inspect delivered frames, transitions and legibility, then retest defects | [visual-critic playbook](PLAYBOOK.md) | For reference gathering alone choose World Taste. Repairs belong to the maker. |
| Performance Director (`performance-director`) | Diagnose pacing, set memory and time budgets or adapt detail under load | [performance-director playbook](references/playbooks/performance-director/PLAYBOOK.md) | An agreed GPU implementation needs no new profiling or quality policy. |
| Replay & Verification Director (`replay-verification-director`) | Design playback, takeover or a repeatable regression and locate where histories diverge | [replay-verification-director playbook](references/playbooks/replay-verification-director/PLAYBOOK.md) | A static visual verdict or a saved input mapping alone suffices. |

## Focused capabilities

| Guide | Decision owner | Use when |
|---|---|---|
| [Adaptive Quality](references/adaptive-quality.md) | `performance` | Decide when measured pressure warrants a cheaper presentation and when to restore it. |
| [Autonomous Playtesting](references/autonomous-playtesting.md) | `replay` | Reproduce a reported failure through inputs, observations and adverse controls on the same route. |
| [Traversal Validation](references/traversal-validation.md) | `replay` | A plausible route traps bodies, drops a buffered action or permits an unintended crossing. |
| [UX Research Lab](references/playbooks/replay-verification-director/references/ux-research-lab.md) | `replay` | The team needs a fair test of understanding or preference. |
| [Player Analytics Director](references/playbooks/replay-verification-director/references/player-analytics-director.md) | `replay` | Eligibility, skips or missing outcomes could change the interpretation. |
| [Adaptive Performance Controller](references/adaptive-performance-controller.md) | `performance` | Lower resolution makes the ridge blurrier while late frames persist. |
| [Adaptive Rendering Governor](references/adaptive-rendering-governor.md) | `performance` | A timing trace needs a concrete hold, rollback or promotion rule after attribution. |
| [Rendering Diagnostics](references/rendering-diagnostics.md) | `critique` | Several rendering passes could explain the same visible failure. |
| [Rendering Qualification](references/rendering-qualification.md) | `replay` | A faster candidate passes one visual reference and fails another. |
| [Blind-spot Detection](references/blind-spot-detection.md) | `critique` | A convincing result may exclude an approach, population, channel or failure path. |
| [Dialectical Analysis](references/dialectical-analysis.md) | `critique` | Two plausible accounts predict different outcomes under a controlled change. |
| [Experiment Selection](references/experiment-selection.md) | `replay` | A comparison must distinguish competing mechanisms at an appropriate evidence level. |
| [Routing Evaluation](references/routing-evaluation.md) | `replay` | We need to judge whether a different choice of expertise improved the outcome. |
| [Simulation Fidelity Director](references/simulation-fidelity-director.md) | `performance` | Quality changes or competing effects threaten event order, decision cues or recovery on slower devices. |

## Boundaries

- Survey every studio and capability before choosing detailed guides. Combine complementary expertise, deduplicate shared work and respect named scope. A survey grants no authority.
- The host (runtime) alone commits state and events. Keep policy with its owner and views observational. Preserve an unaffected control.
- Separate author and independent reviewer. Report what the producer observed and its limits. A fixture cannot prove device, live or human behavior. Resolve other resources by studio and package path in game-director’s references/role-catalog.json.
