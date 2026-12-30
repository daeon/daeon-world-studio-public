# Worlds, Levels, and Narrative

Use these design heuristics to build coherent situations and consequences in spatial, symbolic, text, or physical games. Treat a world as reachable states and relationships; a room, conversation, card tableau, or menu can each provide a playable location.

## Contents

- [Choose the structure](#choose-the-structure)
- [Level and scenario composition](#level-and-scenario-composition)
- [Pacing and information](#pacing-and-information)
- [Narrative state and choices](#narrative-state-and-choices)
- [Quests and dependencies](#quests-and-dependencies)
- [Interactive fiction and dialogue](#interactive-fiction-and-dialogue)
- [Authored and generated content](#authored-and-generated-content)
- [Implementation sequence and failure probes](#implementation-sequence-and-failure-probes)
- [Primary sources](#primary-sources)

## Choose the structure

| Need | Candidate structure | Avoid or limit when | Observable validation |
|---|---|---|---|
| Precise introduction or dramatic timing | Authored sequence | Replay variety is the main promise | Players encounter prerequisites before the payoff |
| Exploration with understandable return paths | Hub, loops, shortcuts, landmarks | Navigation is intentionally abstract or minimal | Players explain their current route and next alternative |
| Decisions with lasting consequences | Branches with stateful reconvergence | Branches differ only in undisclosed wording | Earlier choices visibly alter later interpretation or options |
| Repeatable systemic variation | Constrained generation | Generator constraints cost more than the useful variation | A seed corpus satisfies invariants and produces distinct decisions |
| Open expression or emergent stories | Consistent interacting systems | The experience requires an exact authored sequence | Players form and complete goals without breaking essential rules |
| A limited content budget with replay | Authored modules plus generated arrangement | Modules have unmodeled order dependencies | Recombined modules remain coherent and traversable |

Compose these structures. A generated world can contain an authored tutorial and a stateful conversation; a linear story can support local exploration and multiple problem-solving methods.

## Level and scenario composition

### Model topology before decoration

- Represent important locations or situations as nodes and transitions as edges. Annotate entry conditions, direction, traversal cost, information revealed, resource costs, and recoverability.
- Use meters only where useful; use turns, actions, reading burden, exposure, or negotiation cost when those better describe the player's experience.
- Draw the critical route, optional routes, return loops, shortcuts, and safe stopping points. Mark one-way transitions explicitly rather than discovering them through art placement.
- **Use** a loop or unlockable shortcut when return traversal should become more knowledgeable or efficient; **avoid** loops that only repeat solved challenges without changing decisions.
- **Mechanism:** let a new connection reframe a known place or reduce a specific repeated cost; **validate** whether players recognize the connection and choose it for the intended reason.
- Treat doors, passages, menus, and conversation gates as complete mechanics: signal availability, define interaction, handle companions or multiple participants, and state what changes after crossing [S1].
- Separate geometric reachability from rule reachability. A path may be open physically but unusable because of inventory, faction, knowledge, timing, or a removed character.

### Teach through situations

- Introduce one important relationship in a low-cost context, let the player apply it independently, combine it with another understood relationship, then vary the context.
- Use this sequence as a heuristic, not a mandatory level formula. Mystery, horror, or experimental work may intentionally delay explanation; still establish a coherent way to learn.
- **Use** constrained introductory space when the goal is to make a new action discoverable; **avoid** excessive restriction when exploration or creative misuse is the core promise.
- **Mechanism:** reduce irrelevant alternatives temporarily while keeping meaningful agency; **validate** independent use in a later situation without the same prompt or layout.
- Give each encounter a design job: teach, test, combine, reveal, replenish, contrast, or allow expression. Remove or change encounters with no distinct role unless repetition itself is intended.
- Place recovery opportunities according to the cost of trying again. Consider retry travel, setup, reading, inventory loss, and social coordination, not just the duration of the failed action.

### Readability and navigation

- Use landmarks, silhouettes, naming, sound, map structure, or repeated semantic cues to establish orientation. Supply equivalent cues when a representation or sensory channel is unavailable.
- Make interactive and decorative elements distinguishable without relying on a single color or a genre convention the player may not know.
- For text or abstract spaces, provide stable names, a readable exit list, current objective context, and a way to revisit known information without consuming an unintended turn.
- Avoid drawing attention toward an inaccessible destination unless curiosity, foreshadowing, or later return is deliberate and supported.
- Validate an unfamiliar player's route, stopping points, mistaken affordances, and remembered landmarks. Heatmaps cannot by themselves explain whether wandering was pleasure or confusion.

## Pacing and information

- Track cognitive, mechanical, emotional, and social demand separately. A quiet battle-planning screen may still impose high cognitive load; an empty corridor may remain emotionally intense.
- **Use** alternating demands when sustained overload blunts the intended experience; **avoid** forcing a universal tension curve onto cozy, meditative, open-ended, or player-paced games.
- **Mechanism:** vary action density, uncertainty, resource pressure, novelty, and opportunities to reflect; **validate** what players report feeling and what they actually do at each beat.
- Budget the information required for each decision. Distinguish facts the player knows, facts their character knows, facts another actor knows, and facts no one has learned.
- Use anticipation before an important change, a recognizable consequence after it, and enough recovery time to notice it. Adjust this for turn-based play, where reading or deliberation may supply the pause.
- For dynamic pacing, define allowed inputs, maximum intervention, cooldowns, protected situations, and an explainable fallback. Do not silently invalidate player plans merely to manufacture tension.
- Evaluate pacing across the actual session length and interruption pattern. A slow reveal that works in a long sitting may be forgotten across short sessions without a useful recap.
- Let players review objectives, history, clues, and relevant terminology. Avoid making memory of an incidental line the only barrier unless memory is the explicit challenge.

## Narrative state and choices

### State first, prose second

- Maintain stable identifiers for characters, locations, facts, relationships, choices, and content nodes. Keep displayed names and translated text separate from those identifiers.
- Represent meaningful state explicitly: promised help, witnessed event, known clue, relationship change, owned item, faction standing, and completed objective are different facts.
- Define each narrative transition by preconditions, effects, next eligible content, and a fallback. Avoid hiding state changes in presentation callbacks that may be skipped or replayed.
- Decide whether state records world truth, player knowledge, character belief, or an authored interpretation. Do not let an omniscient journal disclose information the player has not earned.
- Design a concise inspectable state view for authors; show why a line or option is available and which prior choice produced the current condition.

### Branching with manageable consequences

- **Use** explicit branching when the choice should change the route or outcome; use stateful reconvergence when scenes can reunite while preserving relationships, knowledge, resources, or later opportunities.
- **Mechanism:** branch locally, store the meaningful consequence, and consult it at a later relevant decision. A shared location need not erase an earlier commitment.
- **Avoid** implying a major strategic divergence when every response has the same unacknowledged result. Expressive choices can be valuable if their role is clear.
- **Validate** whether players can describe the choice they made and later recognize a consequence. Count reachable meaningful states rather than raw line count or number of menu options.
- Give choice labels enough intent and scope to avoid accidental betrayal, spending, or commitment. Ambiguity may belong to the situation without making the command itself misleading.
- Distinguish reversible experimentation, commitments, and terminal choices. Place confirmation or a preview where the cost of misunderstanding justifies it.
- Track mutually exclusive facts and impossible combinations. If an ally can die, leave, or become hostile, specify how every required scene continues without them.
- Use explicit endings and intentional open states. Check that reconverging branches do not duplicate rewards, revive removed characters, or forget a promised consequence.

## Quests and dependencies

- Model objectives with clear states such as unavailable, available, active, satisfied, completed, failed, and abandoned; use only the states the design needs and define legal transitions.
- Separate satisfying an objective from claiming its reward if the design permits both. Specify who owns progress in cooperative or persistent worlds.
- **Use** dependency graphs when objectives rely on items, information, locations, or other objectives; **avoid** a growing chain of undocumented Boolean checks.
- **Mechanism:** encode prerequisites and alternative routes explicitly; **validate** out-of-order completion, repeated events, abandoned quests, replayed conversations, and missing quest givers.
- Let equivalent solutions satisfy the same intent when the design promises systemic freedom. Do not require a particular trigger animation after the player has already achieved the world state.
- Check consumable keys, sellable quest items, destructible evidence, faction changes, and one-way travel. Provide recovery, replacement, alternative completion, or an explicit failure that the player can understand.
- For shared objectives, decide whether credit is individual, party-wide, proximity-based, or contribution-based; make the rule visible and handle a participant joining or leaving mid-objective.
- Summarize what changed after a long absence. Keep the next actionable lead distinct from lore, completed tasks, and speculative hints.

## Interactive fiction and dialogue

- Select choice-based, parser-based, conversational, or hybrid interaction because it fits the intended expression and audience, not because one tool is familiar.
- For choice systems, separate narrative state from rendering and engine integration. ink is one documented example of narrative middleware and an authoring/test environment [S2]; it is optional.
- For parser systems, define verbs, noun aliases, scope, pronouns, disambiguation, and the consequences of misunderstood input. Use examples to teach valid expression without requiring a secret exact phrase.
- **Use** clarification when a command has multiple plausible targets; **avoid** silently committing a costly interpretation. Decide whether errors, inspection, help, and clarification consume world time.
- **Mechanism:** resolve intent against known objects and rules, then report what the world accepted; **validate** synonyms, punctuation, unexpected ordering, repeated commands, and plausible unsupported actions.
- Preserve a readable transcript with speaker identity, choice history, and crucial state changes. Support review without triggering those events again.
- Distinguish skip, fast-forward, automatic advancement, and replay. Skipping presentation must not skip required state effects, duplicate them, or accidentally choose a response.
- For generated dialogue, if requested, keep authored rules responsible for canonical facts, permitted actions, rewards, and progression. Treat generated text as untrusted presentation until validated against those constraints.
- Do not claim coherent long-term memory or dependable character behavior from a prompt alone. Probe contradictory facts, unavailable options, changed relationships, and resumed sessions.

## Authored and generated content

### Choose what is allowed to vary

- Fix the experience-critical constraints first: valid starts and exits, essential resources, progression order, information access, minimum maneuver space, and recovery paths.
- Vary dimensions that produce different decisions: topology, relationships, resource locations, competing goals, encounter combinations, or clue ordering. Cosmetic randomness alone does not establish replay depth.
- Prefer authored templates when their guarantees are easier to inspect than a general generator. Prefer procedural methods when meaningful variation exceeds the practical authoring budget.
- Combine authored modules with typed entrances, exits, requirements, rewards, and exclusions. Check cross-module assumptions explicitly before assembly.
- Use constructive rules, grammars, constraint solving, or search according to the property that must be guaranteed; the authors' PCG textbook provides a map of these approaches [S3].

### Generate, validate, and recover

- **Use** a validator separate from the generator when validity matters; **avoid** accepting output only because generation completed without an error.
- **Mechanism:** generate a candidate, inspect invariants, reject or repair with a bounded budget, then use a known-valid fallback. Log the seed and generation/version parameters.
- **Validate** both common outputs and adversarial combinations: minimum size, maximum density, sparse resources, conflicting prerequisites, rare modules, and repeated content.
- For lock-and-key systems, reason over inventory and progression state as well as spatial connectivity. A connected map can still consume its only key on the wrong optional gate.
- For puzzles, run a solver covering the full rule set where feasible; for narrative, inspect reachability and contradictory states; for worlds, check traversability under the actual movement constraints.
- Check diversity separately from validity. Compare decision-relevant features across a seed corpus rather than celebrating the number of possible seeds.
- Separate random streams or recorded decisions where useful so a decorative change does not unintentionally reshape progression. Preserve enough generation metadata to reproduce a reported result.
- Set a finite generation time or attempt budget. Do not hang at launch while repeatedly searching for content whose constraints are impossible.

## Implementation sequence and failure probes

1. Build a small authored scenario containing entry, one meaningful choice, a consequence, and a valid exit or continuing state.
2. Represent its topology and state transitions explicitly; prove that alternate orders and interruption do not destroy the path forward.
3. Add information cues, navigation, recap, and failure explanation before increasing narrative length or map size.
4. Add a second route or content combination; inspect the conflicts it creates with the first and generalize only the repeated structure.
5. Add generation or dynamic pacing around the established constraints; retain a known-valid authored scenario as a comparison and fallback.

| Failure probe | What it exposes |
|---|---|
| Reach the reward before accepting the quest | Hidden ordering assumptions |
| Consume, trade, destroy, or lose the key item | Resource-dependent soft locks |
| Remove a major character before their scene | Missing narrative alternatives |
| Reload or revisit immediately after a choice | Duplicate effects and lost commitments |
| Follow every optional branch before the main path | Pacing, dependency, and resource exhaustion |
| Play without one landmark or sensory cue | Fragile navigation and information delivery |
| Generate with deliberately conflicting constraints | Unbounded retries and missing fallback |

## Primary sources

- [S1: Liz England, The Door Problem](https://lizengland.com/blog/the-door-problem/): developer-authored questions about rules, readability, traversal, and production dependencies.
- [S2: ink official documentation hub](https://www.inklestudios.com/ink/): authoring, testing, branching narrative, and optional runtime integration; follow its writer's manual for tool-specific syntax.
- [S3: Shaker, Togelius, and Nelson, Procedural Content Generation in Games](https://www.pcgbook.com/): author-hosted textbook chapters on generation approaches, quests, mixed-initiative authoring, and evaluation.

Verified source pages during preparation. Treat the design sequences and probes above as adaptable heuristics; these sources do not imply one universal narrative or level structure.
