# Test a playable progression branch

## Price a decision

Pick a nearby milestone. Name the stock action, guaranteed income, optional risks, competing purchase, new ability, and a place to try it. Estimate in actions first, then seconds. Include travel, retries, refitting and recovery. Use existing data when available. Label all estimates. Avoid forcing a target session length.

For a repeatable action with positive fixed net yield, the number of additional successes needed is the ceiling of the remaining shortfall divided by net yield, with zero as the minimum. Keep one-time grants separate. If net yield is zero or negative, find an independent income source. Include costs for getting home. Compare ordinary, fast, unlucky and wrong-purchase paths. Check that farming one cheap action does not crowd out exploration. A rare drop should have a bounded alternative if it is essential.

Use cumulative XP for lasting levels, a spendable balance for purchase decisions and equipped parts for actual behavior where appropriate. Define separate lifetimes for a run, a profile and an authored work. Derive stats from base plus loadout on each change. Check stacking caps, respecs, refunds, max level and selling the last required tool. Test underpowered and overpowered builds against the same route.

## Run the offline checker

Use Python 3.10+ with paths relative to this skill's root. Run the examples first or substitute a project-specific JSON file. Use a fresh model outside this skill for project work. A dash reads JSON from standard input.

```sh
python3 scripts/check_paths.py references/mcboat.json
python3 scripts/check_paths.py references/dune-rider.json
```

The samples isolate the first demonstration of an installed part. Each goal means successfully using a particular upgrade. Reaching the place in a stock vehicle is still allowed. Times and payouts are hypothetical. The McBoat model allows either first fitting and ends at its demonstration. Dune Rider also offers spare parts on a stock detour.

| JSON field | Meaning |
| --- | --- |
| start | Optional opening balances by resource, missing amounts start at zero |
| actions | List of one-time actions, each with a unique string id |
| requires, any_of | Optional prerequisites on an action. Satisfy all listed in requires and at least one listed in any_of if present |
| cost, give | Optional resource maps on an action. Pay cost before receiving give. Use nonnegative integers |
| seconds | Optional fixed nonnegative action duration, defaults to zero |
| goals | List of alternative action IDs. The first goal reached ends that path |

For a mandatory sequence, list only its final milestone as a goal and require earlier steps. For a cumulative level, use prerequisite actions or a threshold action that costs and returns the same XP. Ensure it reflects what the game actually permits.

The checker enumerates reachable sets of completed actions, reports minimum total seconds to each goal and prints a stranded route if it finds one. Each set determines its cost and rewards. Every path ends because actions fire once. Exit 0 means each goal has a route and every reachable state can reach at least one goal. Exit 1 flags an unreachable goal or a dead end. Exit 2 indicates malformed input or a limit. Maximum 64 actions, 64 resources, 50,000 states. Split large designs into milestones. Never treat an incomplete run as a pass.

**Negative control.** On a copy of the McBoat example add an action with id paint, requires ["level-2"] and cost {"salvage":2}. The checker should flag a stranded purchase even though each goal is still reachable on other paths. Add an attainable spare supply, separate cosmetic spending, or another in-world recovery. Recheck and try the same sequence in the project.

This model checks finite dependencies and affordability. It cannot evaluate physics, spatial accessibility, repeated loops, chance, automatic transitions, quality of play or actual player timing. Model only reachable legal choices. Account for missing returns, refunds, loadout switches and travel in separate scenarios or host tests.

## Preserve player investment

Follow the host's storage and authority model. Use stable IDs for grants and purchases. Key a unique discovery to the appropriate world, profile or run. Give each repeatable success its own occurrence ID. Validate ownership, prerequisites and balances, then commit spend, effect and receipt together. Replay a receipt without granting or charging twice. Keep the UI downstream of success. Preserve the previous valid save if a write fails. Respect explicit reset scope.

Try rapid double input, revisiting a reward, interruption immediately before and after commit, reload after fitting, an old save, missing optional content and storage failure. Compare balances, unlocked levels, equipped parts and the actual restored behavior. Test a bad purchase and a viable recovery. For creative projects, branch, reopen and export without overwriting the source.

## Evaluate a change

Choose a single hypothesis and a guardrail. For example, previewing a climb before fitting may increase the proportion of newly upgraded drivers who independently try a second route in that session. Track failed returns or forced repeats alongside it. Define a qualifying event, count distinct eligible players once, and exclude automated actions. If comparing retention, use cohorts with equal follow-up and the same eligibility rule. Distinguish an exact-day return from any return within a window. Only collect data within existing authorization. Prefer local tests and voluntary feedback when no instrumentation exists.
