# Creative Direction

For a world upgrade, describe a moment the player might tell someone about tomorrow. Inspect the current game from the real play camera first. If only a description is available, call the idea a concept. Treat an explicit repair or refinement as a boundary. Keep an analysis-only request read-only.

## Choose an experience before staffing

1. Name what the player can already do, what deserves protection and the new experience they should gain. Consider an ordinary minute of play as well as a spectacular entrance.
2. Explore at least two genuinely different treatments. A larger journey through successive layers of terrain and a place whose inhabitants respond to a return give different reasons to play. Give each a specific failure that could reverse the choice.
3. Compare what the player gains. An upgrade should improve a repeated sequence. A transformation may change the journey itself. If the last pass felt too subtle, revisit composition, scale or consequence before raising effect intensity.
4. Pick a direction, then choose the smallest team and the smallest playable section that can prove it. State the strongest alternative, when it would win and what remains unknown. Keep minor observations in reserve unless they block the experience.

## Artistic Taste and Sensory Worlds

Start at walking, flying or driving speed. Identify one large shape that holds up at a glance, one distinctive surface in motion and one area of quiet. Name a sensation the display cannot directly deliver. Build it from several visible causes and give a cheaper implementation that keeps the sensation intact. An abstract world might feel brittle or weightless. Respect the project's own style.

For major graphics work use **Make a place the player can feel** in World Design’s `world-director/PLAYBOOK.md`. Consider the full graphics palette there. Give each selected layer a job. World Taste in Visual Studio can help compare references at a matched viewpoint. A beautiful concept still needs to survive steering, reverse travel, a less flattering approach, reduced motion and a warmed target device.

For example, a flooded passage could feel colder than the exposed bank. Let broad blue shade reveal the thickness of the arch, vary wetness up the stone and project moving waterlight beneath it. An alternative keeps the player high to expose the full river network. Choose the high view if the arch prevents free movement or the contrast disappears at speed. Preserve both access and controls.

## Rank opportunities

The offline helper in `scripts/skill_router/direction.py` proposes starting points from the brief. Check each assumption against actual assets, player goals and constraints. Discard incompatible proposals before comparing scores. A safety, access, correctness or protected-control failure takes priority over any score.

| Factor | Default weight | What merits a high rating |
|---|---:|---|
| Impact | 30 | Someone can describe the difference without a prompt. |
| Enjoyment | 20 | There is a reason to linger or try again voluntarily. |
| Identity | 15 | The idea helps distinguish this place from others. |
| Reach | 15 | The benefit recurs during ordinary play. |
| Potential | 10 | It opens useful possibilities for later work. |
| Feasibility | 10 | The team can deliver it within the demonstrated budget. |

Rate each factor from 1 to 5. Multiply the weighted average by 20. These estimates express priorities. They cannot establish beauty, player preference or delivered performance. Pass a dictionary of relative weights using the optional Python argument `weights`, for example `weights={"reach": 25}`. All unspecified weights keep their defaults. If the ranking changes under a small adjustment, present the uncertainty and compare both directions before committing.

## Creative Council

Use five perspectives to challenge the proposal. These are questions for the lead to consider. They do not constitute five independent reviewers or permission to start agents.

| Perspective | What could change the decision? |
|---|---|
| The Visionary | Would a different premise make the journey more memorable? |
| The Artist | Which visual relationship carries the intended feeling, and what competes with it? |
| The Engineer | What survives the cheaper renderer and the busiest turn? |
| The Player | What will I choose to do differently without an instruction or extra reward? |
| The Critic | What would expose a misleading comparison or a lost promise? |

Resolve disagreements by naming the observation that could change the recommendation. Ask an independent reviewer to compare unlabeled passages in shuffled order, including the original. Ask what they remember, what the air or surface might feel like and which route they would take. Allow ties and record dissent. If the change only works in a posed frame or with a supplied adjective, reconsider the direction. Use the [sensory checks](sensory-checks.md) and [independent evidence rules](strict-evidence.md). Keep unobserved outcomes pending.
