# Experience and Mechanics

Treat the recommendations below as design heuristics to test against the intended audience and game. Preserve the player's intended challenge; do not copy another game's constants or assume that faster, louder, or more forgiving is always better.

## Contents

- [Select the intervention](#select-the-intervention)
- [Input and game feel](#input-and-game-feel)
- [Rules and action resolution](#rules-and-action-resolution)
- [Combat and contested actions](#combat-and-contested-actions)
- [Puzzles and discovery](#puzzles-and-discovery)
- [Progression and economies](#progression-and-economies)
- [Sequence and diagnose](#sequence-and-diagnose)
- [Primary sources](#primary-sources)

## Select the intervention

Describe the desired experience with an observable behavior: anticipate and commit, inspect and deduce, improvise with tools, express identity, negotiate, or recover and learn. Separate the challenge being designed from incidental difficulty using the interface.

| Observed problem | Candidate technique | Avoid when | Evidence to collect |
|---|---|---|---|
| Players press the intended action slightly too early | Bounded input buffering | A delayed action would surprise the player | Input time, eligibility time, execution time, cancellations |
| Players understand an action but miss a tiny boundary | Timing or spatial grace | Exact boundary judgment is the agreed challenge | Intended successes gained; unintended actions introduced |
| Players cannot explain a loss | Causal feedback and clearer information | Revealing hidden information would break the game | Player explanation compared with the rule trace |
| A single move dominates | Situational costs, counters, or objective diversity | The move is the deliberate introductory baseline | Choice share by situation and skill, not only overall win rate |
| Puzzles become guessing | Stronger deduction and reversible experimentation | Uncertainty itself is the stated experience | Unsupported guesses, hypothesis quality, hint usage |
| Advancement feels like repetition | New decisions and bounded repetition | Routine itself provides the desired comfort | New decisions per progression tier; voluntary revisits |
| Resources accumulate or collapse | Source/sink and bottleneck analysis | Scarcity or abundance is an intentional temporary beat | Resource balance and recovery paths over representative sessions |

Change the smallest rule that can plausibly explain the observed problem. Do not simultaneously alter controls, enemy strength, rewards, and level geometry; their effects become difficult to distinguish.

## Input and game feel

### Separate intent from execution

- Map device input to semantic commands such as `Move`, `Inspect`, `Select`, `Confirm`, `Undo`, or `Pass`; preserve press, release, hold, repeat, and cancel where their differences matter.
- Define which interface owns each command. Opening a menu, typing a name, or dismissing a dialog must not also spend a card or fire a weapon unless that is intentional.
- Distinguish input acknowledgment from confirmed world outcome. A selection highlight can be immediate while an action waits for turn resolution, animation commitment, or authoritative acceptance.
- Clear or revalidate pending commands when context changes: pause, respawn, scene transition, target removal, focus loss, or changed ownership. Test holding a button across each boundary.
- Validate with an input history beside the resulting action history. Ask whether the game accepted the intended command, executed it at the intended opportunity, and explained rejection.

### Buffering and grace

- **Use** a short pending-command window when players know what to do before it becomes legal; examples include landing jumps, attack recovery, rhythm transitions, or queued tactical orders.
- **Mechanism:** store command, timestamp, relevant context, and expiry; consume it once when eligible. Decide whether newer commands replace, append to, or cancel older commands.
- **Avoid** indefinite queues, buffering destructive confirmation, or replaying a command against an unrelated target after a menu closes. In planning games, visible explicit queues may be preferable to invisible timing buffers.
- **Validate** just-before, exactly-at, and just-after eligibility; repeated presses; command cancellation; and two eligibility changes in one update. Count accidental executions as well as rescued intentions.
- **Use** grace windows or forgiving collision boundaries when the visual reading of an action reasonably precedes or exceeds its strict logical boundary. Maddy Thorson's documented Celeste examples provide a concrete case, not universal tuning values [S1].
- **Mechanism:** retain a recently valid state or permit a bounded correction toward an otherwise legal outcome; make the rule directional and explicit so it does not enable crossing forbidden geometry.
- **Avoid** hidden forgiveness that changes competitive outcomes inconsistently or defeats a puzzle's core rule. Specify whether assistance applies equally, is an option, or belongs to a separate ruleset.
- **Validate** at low and high presentation rates, with simultaneous opposing inputs, on moving surfaces, and at corners. Tune in elapsed time or declared simulation units, not unexplained rendering frames.

### Movement, selection, and camera

- **Use** acceleration and deceleration curves when momentum contributes to skill or character; use direct response when deliberate placement or quick correction is the central task.
- Expose top speed, time to reach it, stopping distance, reversal behavior, air or surface control, and collision response as separately understandable choices. A heavier animation cannot repair inconsistent movement rules.
- For pointer, touch, grid, or gaze selection, define candidate ranking, ambiguity handling, drag thresholds, cancellation, and how the selected target remains identifiable while the world changes.
- Prefer explicit confirmation or preview for costly orders, irreversible construction, and ambiguous targets; avoid adding confirmations to every harmless action.
- Treat camera or viewport behavior as an information system: specify lookahead, framing, obstruction handling, zoom limits, and what may intentionally remain unseen. Apply equivalent reasoning to scrolling text and board views.
- Validate overshoot, oscillation, corner cases, target crowding, reverse travel, and transitions between manual and automatic framing. Measure misselection separately from strategic mistakes.

### Feedback with a causal order

- Establish a legible sequence: intent acknowledged, action committed, interaction resolved, consequence shown. These stages may overlap visually but must not contradict the actual outcome.
- Use animation, sound, text, shape, movement, and optional haptics to communicate the same essential event through available channels; reserve strong emphasis for events that change a decision.
- Use hit pause, squash, recoil, screen motion, or particles only when they improve recognition or desired sensation. Bound their intensity and accumulation; route accessibility choices to the dedicated accessibility reference.
- Do not let decorative effects hide an enemy tell, legal move, cursor, dialog option, or rhythm timing cue. Check the busiest plausible state, not only a solitary showcase action.
- Validate with effects reduced and one output channel unavailable. Preserve rule comprehension even when optional presentation is removed.

## Rules and action resolution

Define the state, legal actions, costs, preconditions, transitions, and terminal conditions before tuning content. Include stalemate, surrender, no legal moves, ties, and optional endless play where applicable.

| Time model | Specify | Common failure |
|---|---|---|
| Continuous real time | Eligibility, overlap precedence, interruption, cooldown clocks | Animations and actual legality disagree |
| Alternating turns | Phase order, available actions, end-turn effects, undo boundary | UI allows an action the rules reject later |
| Simultaneous orders | Commitment deadline, reveal policy, tie resolution | Order submission timing secretly determines advantage |
| Asynchronous or idle | Elapsed-time authority, caps, return summary, interrupted orders | Absence causes unexplained losses or duplicate gains |
| Physical or facilitated play | Who adjudicates, component availability, dispute rule | A required state cannot be represented or resolved |

- Prefer explicit rule precedence over scattered exceptions: replacement, prevention, cost payment, effect application, triggered effects, and cleanup need an unambiguous order when they interact.
- Explain randomness at the level relevant to a decision: possibilities, odds where meaningful, and what is already committed. Separate hidden state from random resolution.
- Use seeded scenarios to reproduce an observed rules problem; do not imply a seed guarantees determinism unless all relevant state and ordering are controlled.
- Keep display values and actual rule values consistent. Test rounding thresholds, zero resources, negative modifiers, maximum stacks, and chains where a reaction creates another reaction.
- Bound recursive triggers or define a deliberate loop/draw resolution. A card interaction or production chain must not hang because every event creates another identical event.

## Combat and contested actions

- **Use** anticipation, commitment, contact, and recovery phases when reading and responding to an opponent is central. Apply the same model to bids, tackles, counterspells, and competing construction orders.
- **Mechanism:** give each action an opportunity, cost, exposure, response, and payoff; make meaningful differences visible before commitment where the information model permits.
- **Avoid** making every opponent identical except for health or speed. Distinct roles should change positioning, prioritization, resource allocation, negotiation, or timing.
- **Validate** whether players can identify what they could have done differently using information actually available at the time; a perfect-information replay alone does not establish fairness.
- Build a small interaction matrix of actions versus situations. Look for strict dominance, unusable options, unavoidable loops, first-turn advantage, and counters that only exist after the outcome is decided.
- Tune encounter composition together with available space, information, recovery resources, and escape routes. An individually readable action can become unreadable when several units overlap it.
- Separate challenge parameters: reaction demand, information complexity, planning depth, resource scarcity, enemy competence, and punishment. A single health multiplier cannot represent all of them.
- Preserve the chosen contract for stealth and horror: uncertainty may be intentional, but detection, pursuit, escape, and failure still need coherent causal rules.
- For competitive or cooperative play, inspect behavior by role, team composition, and skill level. Aggregate win rate can conceal a miserable matchup or a teammate's inability to contribute.

## Puzzles and discovery

- **Use** a small rule vocabulary with deep combinations when deduction is the experience. Introduce the rule, allow a low-cost experiment, then combine it with a previously understood rule.
- **Mechanism:** define the solution state and legal transitions; author an intended reasoning path, then search for alternate solutions, accidental shortcuts, and states with no recovery.
- **Avoid** requiring knowledge the game has never provided unless outside knowledge is an explicit premise. Do not confuse arbitrary interface commands with a difficult deduction.
- **Validate** what players believe each experiment established. A solved puzzle can still be poorly taught if the player succeeded through brute force or a misunderstood rule.
- Offer undo, reset, or a clearly communicated irreversible mode according to the stakes. Preserve the discovery experience by making experimentation cheap where appropriate.
- Use hints in layers: restate the goal, focus attention, identify the relevant relation, suggest a next step, then provide an explicit solution if requested. Do not silently overwrite the player's state.
- For generated puzzles, distinguish solvability from uniqueness, difficulty, novelty, and explanation quality. Verify each property actually promised; use a solver appropriate to the game's full rules.
- For educational puzzles, specify the skill being practiced and test transfer to a new example. Completion, time spent, or points earned alone do not demonstrate learning.

## Progression and economies

- Separate player learning, character power, content access, social status, and expressive collection. Choose which kind of progress supports the experience before adding levels or unlocks.
- **Use** horizontal progression when new tools should create different decisions; use vertical progression when growing capability is the intended fantasy and earlier challenges can remain meaningful or deliberately become easy.
- **Avoid** numerical upgrades that erase all situational tradeoffs, mandatory repetition that blocks the intended experience, or permanent early choices whose consequences were unknowable.
- **Validate** whether a new tier adds a decision, changes a strategy, expresses identity, or merely increases a number. Track recovery from an early mistake as well as optimal advancement.
- Model each resource with its unit, sources, sinks, storage, transfer rules, and purpose. Keep currency, time, inventory space, information, reputation, and player attention distinct.
- Start with a balance ledger: `next balance = current balance + inflows - outflows`; include one-time rewards, recurring costs, refunds, conversion, and loss. Use consistent units and explicit time horizons.
- Sketch the dependency graph from basic inputs to essential actions. Check whether every depletion state has a recovery route or an intentionally communicated loss condition.
- Detect exchange cycles that generate unlimited resources, compounding multipliers, inventory overflow, and content that requires a resource after its only source has disappeared.
- Analyze distributions and player policies, not only average income: cautious, exploratory, unlucky, absent, new, and expert players may encounter very different bottlenecks.
- For idle games, define offline accrual, caps, rounding, clock changes, restart behavior, and the summary on return. Make the player's future decision visible before asking them to wait.
- For persistent multiplayer economies, distinguish production from transfers and track resource creation and destruction separately. Do not solve inflation solely by adding repetitive chores.
- Keep purchases, if in scope, understandable and voluntary; avoid deceptive scarcity, coercive streaks, obscure prices, or selling relief from deliberately frustrating design. Never optimize a design around a player's inability to stop.

## Sequence and diagnose

1. Implement one complete example of the intended decision with placeholder presentation and explicit legal states.
2. Add intent logging, outcome explanation, and a quick way to replay the same situation; tune input and information before adding content volume.
3. Add one opposing pressure or combination that tests the mechanic's limits; check the undesirable strategy before expanding the action set.
4. Add progression or resource coupling only after the base decision remains interesting across several situations.
5. Add presentation emphasis and content variety, then recheck whether they obscure timing, information, or the player choice being tested.

| Failure signature | Investigate first | Useful falsification |
|---|---|---|
| "The controls ignored me" | Context ownership, expiry, eligibility, cancellation | Reproduce with an input/action trace |
| "Nothing I do matters" | Dominant strategy, weak consequences, unclear feedback | Change one decision while holding the scenario constant |
| "It is unfair" | Missing information, inconsistent rules, punishment | Replay from the player's original information state |
| "It is boring" | Repeated solved decisions, idle time, low stakes | Remove repetition without changing core rules |
| "I am stuck" | Resource dead end, hidden prerequisite, interface ambiguity | Attempt recovery from the actual saved state |

## Primary sources

- [S1: Maddy Thorson, Celeste & Forgiveness](https://maddymakesgames.com/articles/celeste_and_forgiveness/index.html): developer-authored examples of timing and positioning forgiveness; adapt mechanisms, not constants.
- [S2: Maddy Thorson, Celeste & TowerFall Physics](https://maddymakesgames.com/articles/celeste_and_towerfall_physics/index.html): a specific platformer collision design; do not treat it as a universal physics architecture.
- [S3: Liz England, The Door Problem](https://lizengland.com/blog/the-door-problem/): a practical example of tracing a seemingly small mechanic across player rules and production responsibilities.

Verified source pages during preparation. These examples support the named mechanisms; the selection tables and recommended checks are design heuristics, not measured universal effects.
