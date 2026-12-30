# Genres and Platforms

Select techniques by the actual interaction contract, then use genre conventions as hypotheses. The tables below are design heuristics, not mandatory genre formulas or claims about every player.

## Contents

- [Describe scope with independent axes](#describe-scope-with-independent-axes)
- [Compose by genre](#compose-by-genre)
- [Adapt to platform and context](#adapt-to-platform-and-context)
- [Cross-cutting technique selection](#cross-cutting-technique-selection)
- [Implementation priorities](#implementation-priorities)
- [Primary sources](#primary-sources)

## Describe scope with independent axes

Record the relevant value on every axis before selecting an architecture or mechanic. Hybrid games may change values between modes; identify those transition boundaries.

| Axis | Possible values | Design consequence | First question to resolve |
|---|---|---|---|
| Time | Continuous, paused planning, alternating turns, simultaneous turns, asynchronous, idle | Command timing, interruption, resolution, and feedback cadence | When may the world change without a player action? |
| Control | Direct avatar, cursor/tool, unit orders, hand/deck, parser, choices, physical gesture, facilitator | Intent expression, precision, ambiguity, and ownership | What does the player command, and what do they merely influence? |
| Information | Open, hidden, partial, delayed, asymmetric, discoverable | Preview, uncertainty, explanation, replay, and fairness | Which facts may each participant know at decision time? |
| Representation | Text, cards, board/grid, 2D, 2.5D, 3D, audio, spatial XR, physical/hybrid | Navigation, interaction targets, content format, and equivalent cues | Which representation carries each essential rule? |
| Session scale | Seconds, short round, sitting, campaign, persistent world | Restart cost, saving, recap, scheduling, and commitment | Where can the player stop without losing intended progress? |
| Participation | Solo, local shared, cooperative, competitive, spectator, massively multiplayer | Attribution, ownership, social load, trust, and disruption | Whose actions can change another player's state? |
| Stakes | Reversible, retryable, run loss, persistent loss, expressive/no failure | Undo, confirmation, recovery, and consequence clarity | What is lost after a mistake, and was that cost legible? |
| Authorship | Fixed, modular, procedural, player-created, mixed | Validation, content dependencies, moderation, and replay | Which properties must every playable artifact preserve? |

Do not infer rendering dimensionality from a genre label: a strategy game may be text, a racing game may be turn-based, and a role-playing game may be played entirely through dialogue.
Do not infer a win state: a sandbox may reward creation, an educational experience may assess transfer, and a social world may support ongoing relationships without completion.
Do not infer a default able-bodied control model: establish required capabilities, alternatives, and actual participant contexts before committing to the core interaction.

## Compose by genre

Use each row to select a small combination from the mechanics, worlds, runtime, content, and accessibility references. Require the observable proof before expanding content volume.

| Family | Useful technique composition | Avoid or constrain | Observable proof |
|---|---|---|---|
| Action and platform | Intent buffering, controllable commitment, readable movement, fast relevant retries | Forgiveness that crosses forbidden boundaries; camera hiding the landing | Players reproduce an intended action and explain near misses |
| Shooter | Target legibility, aiming response, weapon roles, cover and exposure, damage feedback | Particle clutter, unclear hit outcomes, a universally best weapon | Aiming error, tactical error, and rule error can be distinguished |
| Stealth | Perception rules, suspicion states, information gathering, escape and re-entry | Unsignaled omniscience; detection causing an unexplained global alarm | Players predict why they were seen and identify a recovery option |
| Horror | Controlled uncertainty, constrained resources, anticipation, coherent pursuit | Constant maximum intensity; removing all meaningful agency | Uncertainty creates the intended feeling without confusing basic controls |
| RPG | Role expression, explicit quest state, ability interactions, readable growth | Mandatory grind; unknowable build traps; story and world state disagreeing | Different builds or choices alter viable plans and acknowledged outcomes |
| Roguelike and roguelite | Legible run rules, constrained variation, build tradeoffs, useful loss review | Random unavoidable failure presented as skill; permanent growth masking weak runs | Losses teach an available decision; multiple seeds remain viable |
| Real-time strategy | Order clarity, attention allocation, unit roles, production bottlenecks | Interface micromanagement with no interesting choice; unreadable simultaneous fronts | Players can attribute a loss to economy, positioning, or timing |
| Tactics | Action previews, rule precedence, terrain or positional costs, bounded uncertainty | Misleading previews; obligatory openings; hidden end-turn effects | Preview and resolution agree; more than one situational plan is useful |
| 4X and grand strategy | Strategic alternatives, empire feedback, diplomacy, catch-up or graceful defeat | Early advantages compounding into long predetermined sessions | Midgame decisions still change plausible outcomes |
| Simulation | Explicit model scope, inspectable causes, consistent units, sensitivity checks | Claiming realism outside the model; opaque cascades | Players can trace an outcome through the modeled causes |
| Builder and management | Placement previews, dependency graphs, bottleneck visibility, undo | Demolition traps; decorative capacity disconnected from production rules | Players find and repair a bottleneck without guessing |
| Survival | Resource recovery loops, readable threats, shelter and preparation, useful exploration | A resource death spiral with no communicated escape | A weak but nonterminal state has a viable recovery route |
| Sandbox and creative | Composable tools, stable rules, reversible edits, discovery examples | A nominally open system that only rewards one authored solution | Players complete self-chosen goals and recover from experimentation |
| Puzzle | Small rule vocabulary, hypothesis testing, undo/reset, layered hints | Arbitrary command guessing; mistaking solvability for good deduction | Players explain a transferable rule after solving |
| Card and board | Legal-action visibility, phase order, hidden information boundaries, clear resolution | Ambiguous ties, illegal component states, unbounded effect chains | A complete turn can be resolved without designer arbitration |
| Deckbuilder | Contextual card value, deck consistency, opportunity cost, bounded synergies | Dominant acquisition; runaway loops; rewards that dilute every viable deck | Different deck plans succeed in appropriate situations |
| Rhythm | Declared timing windows, device calibration, synchronized cues, practice segments | Judging on rendering cadence; hiding the pulse under effects | Timing judgments remain consistent for the tested device path |
| Racing | Steering and braking response, readable track cues, recovery, meaningful racing lines | Cosmetic speed masking poor control; forced collisions deciding every race | Players improve a repeatable section through a specific adjustment |
| Sports | Spatial roles, team intent, possession rules, tactical alternatives | Animation ownership fighting player intent; opaque fouls or turnovers | Players understand control handoffs and the reason possession changes |
| Visual novel | Readable choices, stateful reconvergence, transcript, skip/auto controls | Misleading choice labels; replay duplicating rewards or state effects | Chosen intent and later consequence remain recognizable |
| Text adventure and IF | Discoverable verbs or choices, disambiguation, stable world vocabulary, transcript | Secret syntax; error messages consuming costly time unexpectedly | Plausible commands get a useful interpretation or clear correction |
| Idle and incremental | Transparent accrual, meaningful upgrade choices, offline summaries, bounded waiting | Coercive return schedules; endless clicks without new decisions | Returning players understand changes and have an informed next choice |
| Educational | Explicit learning objective, scaffolding, feedback, transfer assessment | Equating engagement or score with learning; unsupported factual content | Players apply the target skill to a new example |
| Social and party | Rapid comprehension, low waiting cost, shared legibility, contribution and exit paths | Long elimination; unclear teams; humiliation as the default consequence | New participants contribute in one short round without coaching |
| Cozy and contemplative | Player pacing, low-cost experimentation, expressive goals, forgiving recovery | Imposed urgency or hidden maintenance penalties contradicting the promise | Players pursue their own priorities and understand how to resume |
| MMO and persistent social world | Durable identity/progress, cooperative roles, explicit ownership, recoverable sessions | A solo prototype used as evidence of persistence or population scale | Reconnect, late join, shared rewards, and economy changes remain coherent |
| VR and embodied play | Reachable targets, alternative locomotion, reference stability, clear interaction modes | Assuming standing, two hands, or unlimited turning and reach | Core actions work in supported postures and comfort configurations |
| AR and location-based play | Tracking-loss recovery, safe-space assumptions, flexible placement, interruption handling | Mandatory movement into unsuitable spaces; progress tied to one fragile anchor | Play resumes after relocalization or permission changes without state loss |
| Accessibility-dependent experiences | Capability-specific input/output, equivalent information, configurable timing, co-design | Simulating access by briefly disabling a sense or input in an otherwise unchanged game | Intended participants complete the actual core loop using their configurations |

For tabletop and hybrid forms, include setup, component inventory, rule reference, adjudication, cleanup, and lost-piece recovery in the playable loop. A technically consistent digital ruleset does not prove that a physical version is administrable.
For experimental or unfamiliar genres, write the axis profile first and assemble techniques from neighboring rows; do not force the experience into an existing genre label.

## Adapt to platform and context

Treat these as design concerns to verify on the actual target. Consult current official platform documentation for API behavior, packaging, permissions, and publication requirements; this reference does not replace them.

| Context | Use / mechanism | Avoid | Validate on target |
|---|---|---|---|
| Keyboard and pointer desktop | Action mapping, focus ownership, visible cursor or capture state, scalable information density | Assuming hover, a particular keyboard layout, or continuous pointer capture | Remapping, focus changes, multiple displays, nondefault scaling |
| Controller and couch | Predictable focus navigation, readable distance typography, stable prompt mapping | Pointer-only menus or tiny text | Every essential flow with the intended controller at viewing distance |
| Touch phone/tablet | Generous targets, occlusion-aware placement, cancelable gestures, short interruption recovery | Hover-only clues; mandatory simultaneous precise gestures | One-handed and two-handed use, orientation, notification interruptions |
| Handheld PC or console | Compact readable UI, explicit controller ownership, resumable sessions | Assuming desktop text size or constant external power | Suspend/resume, small screen, mixed input, thermal steady state |
| Browser | Clear start/focus states, user-understandable permission failure, resilient save behavior | Assuming input capture, audio, storage, or background execution will always succeed | Focus loss, tab changes, reload, denied permissions, available device mappings |
| Low-end or variable hardware | Preserve essential simulation and information before optional visual detail | Lower quality settings changing competitive or puzzle-critical information | Busy representative scenes at the supported lower bound |
| Shared local screen | Distinct ownership cues, readable shared space, join/leave rules | One user's menu trapping others or private information leaking | Controller reassignment, disconnected player, uneven skill and participation |
| Online or cloud-delivered play | Clear pending/confirmed states, reconnect behavior, appropriate latency tolerance | Designing frame-critical commitments without a measured delivery budget | Delay, jitter, interruption, and a second client with a different experience |
| VR | Supported posture, reach adjustment, locomotion choice, reliable recenter and pause | Requiring the same physical motion from every participant | Supported devices, seated/standing modes, tracking loss, all essential menus |
| AR/MR | Placement preview, environment-independent alternatives, anchor-loss recovery | Treating sensed geometry or location as perfectly reliable | Poor lighting, changed surroundings, unavailable permissions, interrupted sessions |
| Audio-first / screen reader | Semantic structure, navigable focus, concise state summaries, controllable speech | Important changes conveyed only by position or overlapping sound | Actual assistive configuration, rapid updates, interruption and rereading |
| Physical installations | Clear entry/exit, supervised reset where needed, recoverable public interaction | Assuming uninterrupted power, expert facilitation, or a single body size | Novice use, abandoned session, missing component, emergency stop where applicable |

The W3C Gamepad specification describes device mappings and connection behavior [S1]; do not infer that every browser or controller implements every draft feature. Inspect actual capability and test the supported combination.
W3C's XR Accessibility User Requirements document discusses multimodal alternatives and customization [S2]; it is a Working Group Note, not a certification checklist or a guarantee of comfort.

## Cross-cutting technique selection

### Match timing to the actual decision

- **Use** buffering for brief predictable eligibility changes; use visible order queues for deliberate plans; use pause or turn structure when deliberation is the point.
- **Avoid** applying invisible timing assistance to a ruleset whose promise is exact timing without defining how it affects scoring and competition.
- **Validate** the same intended action under the supported timing and input configurations; record accidental commitments as failures even if completion rate improves.

### Match uncertainty to the information contract

- **Use** previews for known deterministic outcomes, probability displays for relevant random outcomes, and qualitative clues when exact values would violate the intended discovery.
- **Avoid** showing precise estimates that ignore hidden variables or random effects. Identify what a preview guarantees and what remains uncertain.
- **Validate** whether a reasonable player can distinguish bad luck, missing information, a risky choice, and a rule inconsistency.

### Match failure to session cost

- **Use** frequent local retries for practicing execution, checkpoint or chapter recovery for extended stories, and deliberate run loss when learning across attempts is the premise.
- **Avoid** making a small interface mistake erase a long commitment without clear intent and suitable protection.
- **Validate** recovery from an actual poor state, not only from a fresh game. Include travel, setup, social regrouping, and rereading in the failure cost.

### Match progression to the game's promise

- **Use** power growth for a growth fantasy, new tools for strategic variety, expressive unlocks for identity, or mastery goals for skill development.
- **Avoid** importing currency, levels, daily obligations, or persistent unlocks just because a neighboring genre uses them.
- **Validate** the base loop without progression rewards; establish which enjoyment comes from the activity and which depends on the reward structure.

### Match access to the core challenge

- **Use** alternative ways to express the same intent and perceive equivalent decision-relevant information. Redesign a mechanic when a control substitution cannot preserve meaningful participation.
- **Avoid** treating accessibility as a late options screen or assuming one setting works for every impairment, device, and context.
- **Validate** with the intended participants and their actual configurations; use the dedicated accessibility reference for deeper implementation and evaluation guidance.

## Implementation priorities

1. State the axis profile and one player promise in plain language; identify mode transitions that change the contract.
2. Choose one demanding representative scenario for that profile: contested turn, dense combat, long text choice, depleted economy, interrupted session, or constrained input.
3. Implement the minimum complete loop for that scenario on the target input and output path before adding genre breadth.
4. Add the highest-risk companion technique: recovery for survival, rule precedence for cards, state continuity for narrative, or timing calibration for rhythm.
5. Expand content only after the scenario's observable proof is met; do not claim unsupported platforms, scales, or access configurations as validated.

Revisit the axis profile when adding multiplayer, procedural generation, a mobile port, persistent progression, or XR. These changes can alter the player's contract even when the visible content remains familiar.

## Primary sources

- [S1: W3C Gamepad](https://www.w3.org/TR/gamepad/): primary specification for browser gamepad representation, mappings, and events; check document status and tested implementation support.
- [S2: W3C XR Accessibility User Requirements](https://www.w3.org/TR/xaur/): user needs for XR alternatives, customization, and multimodal interaction; a Working Group Note.
- [S3: ink official documentation hub](https://www.inklestudios.com/ink/): a primary example of text-oriented narrative tooling that can work with multiple presentation and engine contexts.

Verified source pages during preparation. Genre and platform tables are compositional design heuristics; verify current technical requirements in the selected platform's official documentation.
