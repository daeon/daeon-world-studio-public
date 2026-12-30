# Daeon World Studio

**Build worlds with judgment.**

An eight-studio creative engineering toolkit for turning a world, game or simulation idea into a playable experience that can be tested. Don't prompt for more detail everywhere. Identify the weakest decision, choose the appropriate craft, change one thing, and prove what improved.

## One studio, eight disciplines

| Studio | What it does |
|---|---|
| World Architect | Shape the brief, emotional intent, production trade-offs and specialist routing. |
| World Design | Design places that feel alive through atmosphere, landscape, ecology, narrative and progression. |
| Interaction & Simulation | Build authoritative game rules, physics, behaviors and host events. |
| Asset Studio | Choose forms, construct geometry, animate and bake useful assets. |
| Visual Studio | Design shaders, materials, lighting, compositing and rendering budgets. |
| Sound Studio | Make sound communicate space, cause, emotion and consequence. |
| Player Experience Studio | Create controls, mobile UX, diegetic interfaces, accessibility and adaptive tutorials. |
| Verification Studio | Compare real observations, test regressions and separate claims from evidence. |

## Try these

1. “Help me build a place where the weather makes a meaningful difference.”
2. “The mountain looks artificial. Which change would have the greatest visual impact?”
3. “Review this game's mobile controls and onboarding. Keep the existing working behavior.”
4. “Create a small experiment to test whether the new sound cues actually help navigation.”
5. “Audit this build and tell me what is genuinely verified.”

For a whole project, start with [World Architect](skills/game-director/SKILL.md). For a focused problem, invoke the appropriate craft studio directly. The [decision catalog](skills/game-director/references/role-catalog.json) locates 32 specialist playbooks and 78 focused capabilities. The [Player Experience guide](skills/ui-ux-director/references/player-experience.md) and [Simulation Lab](skills/visual-critic/references/playbooks/replay-verification-director/references/lab.md) contain practical examples.

## How the work flows

**Intent → diagnosis → specialist → bounded change → independent check → next iteration.** One owner changes each authoritative decision. Compare matched controls; the agent must distinguish a simulated test from an actual phone, player or deployed result.

## Local tools

Python 3.10+ and Node.js 22+ are needed only for optional local utility scripts (no plugin MCP connection required). From the installed package:

```sh
python3 -B skills/game-director/scripts/catalog.py --runtime-only
python3 -B skills/game-director/scripts/studio_route.py gameplay-camera cinematic-camera --explain
python3 -B skills/game-director/scripts/plan.py embodiment perception audio
node skills/visual-critic/references/playbooks/replay-verification-director/scripts/player-lab.mjs
node skills/rendering-architect/references/playbooks/shader-atlas/scripts/atlas.mjs check
```

The public core includes the study index and local mathematical kernels; offline third-party shader snapshots and gallery imagery are excluded pending separate rights review. Written studies and source links remain available. These tools do not confer broader computer, deployment or purchasing permissions, do not guarantee a particular model's decisions, and do not establish physical-device performance.

See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
