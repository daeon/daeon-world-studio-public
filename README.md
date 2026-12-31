# Daeon World Studio

**Build worlds with judgment.**

An eight-studio creative engineering toolkit for turning a world, game or simulation idea into a playable experience that can be tested. Survey the complete studio before narrowing expertise. For ambitious improvements, choose a distinct creative direction, combine complementary craft and show what visibly improved. Keep literal fixes focused and verify outcomes.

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

## Install and try

The public edition is free under the Daeon brand. Download the full repository using GitHub’s **Code → Download ZIP**, or clone it:

```sh
git clone https://github.com/daeon/daeon-world-studio-public.git
cd daeon-world-studio-public
```

Keep the complete package together. Open this directory in your coding assistant and ask it to use [World Architect](skills/game-director/SKILL.md), or the relevant specialist's `SKILL.md`, with the project's own files as context. For hosts that support local plugins, the package includes a [Codex plugin manifest](.codex-plugin/plugin.json) and a [Claude marketplace descriptor](.claude-plugin/marketplace.json). These are package metadata, not evidence of an official directory listing or a verified installation on either host.

To verify the optional tools before using them, run the catalogue check from the **intact repository or installed plugin root** (Python 3.10+):

```sh
python3 -B skills/game-director/scripts/catalog.py --runtime-only
```

Expected result: `2 runtime compatibility views verified`. This utility expects the eight sibling studio skills together; a single copied skill or a shared directory containing unrelated skills is not the supported layout for this check.

For problems or questions, use [GitHub Issues](https://github.com/daeon/daeon-world-studio-public/issues). Include the Studio edition, version, commit or download link, host and a minimal reproduction; omit credentials, personal data and private project contents.

## Try these

1. “Help me build a place where the weather makes a meaningful difference.”
2. “The mountain looks artificial. Which change would have the greatest visual impact?”
3. “Review this game's mobile controls and onboarding. Keep the existing working behavior.”
4. “Create a small experiment to test whether the new sound cues actually help navigation.”
5. “Audit this build and tell me what is genuinely verified.”

For open analysis or a whole project, start with [World Architect](skills/game-director/SKILL.md). For a focused problem, invoke the appropriate craft studio directly. The [decision catalog](skills/game-director/references/role-catalog.json) locates 32 specialist playbooks and 104 focused capabilities. The [Player Experience guide](skills/ui-ux-director/references/player-experience.md) and [Simulation Lab](skills/visual-critic/references/playbooks/replay-verification-director/references/lab.md) contain practical examples.

New in 6.6.0: [Cinematic Experience Studio](skills/game-director/references/cinematic-experience.md) coordinates film direction, gaze, motion, physical performance, optics, spatial information, material history and procedural graphics. [Cinematic Lab](skills/visual-critic/references/playbooks/replay-verification-director/references/cinematic-lab.md) is an offline synthetic fixture, not captured gameplay or a hardware benchmark.

New in 6.7.0: the [Adaptive Analysis Director](skills/game-director/references/adaptive-analysis.md) introduced four modes for open briefs and selects the smallest useful specialist team across four analysis modes. It revisits assumptions, evidence, and routing as findings emerge; direct specialist requests still work. The [Adaptive Lab](skills/visual-critic/references/playbooks/replay-verification-director/references/adaptive-lab.md) compares scripted alternatives offline, not live model competence.

New in 7.0.0: [Full Studio Intelligence](skills/game-director/references/full-studio.md) is the default for open work, surveying all eight studios and choosing relevant combinations while preserving explicit requests and prior working behavior. Twelve working systems include [Creative Direction](skills/game-director/references/creative-direction.md), multisensory world design, project history, knowledge synthesis, capability utilization and independent review. The expanded [Studio Lab](skills/visual-critic/references/playbooks/replay-verification-director/references/studio-lab.md) compares 18 synthetic alternatives across nine lab areas; it is not captured gameplay, physical-phone FPS or proof of model competence.

New in 7.1.0: [Consequence-aware craft](skills/game-director/references/kaiju-chaos.md) adds eight specialist capabilities for structural dynamics, cascading systems, embodied interactions, object continuity, cinematic events, witness perspectives, editorial choices and simulation fidelity. [Consequence Lab](skills/visual-critic/references/playbooks/replay-verification-director/references/consequence-lab.md) contains ten focused synthetic comparisons and one coupled festival crossing, with repeatability and planted-fault checks. These are not captured gameplay or device-performance evidence.

## How the work flows

**Intent → full survey → creative direction → relevant craft → independent check → next iteration.** One owner changes each authoritative decision. Compare matched controls; the agent must distinguish a simulated test from an actual phone, player or deployed result.

## Local tools

Python 3.10+ and Node.js 22+ are needed only for optional local utility scripts (no plugin MCP connection required). From the intact repository or installed plugin root:

```sh
python3 -B skills/game-director/scripts/catalog.py --runtime-only
python3 -B skills/game-director/scripts/full_studio.py "Upgrade a coastal flight" --utilization
python3 -B skills/visual-critic/references/playbooks/replay-verification-director/scripts/studio_lab.py
python3 -B skills/visual-critic/references/playbooks/replay-verification-director/scripts/consequence_lab.py
python3 -B skills/game-director/scripts/studio_route.py gameplay-camera cinematic-camera --explain
python3 -B skills/game-director/scripts/plan.py embodiment perception audio
node skills/visual-critic/references/playbooks/replay-verification-director/scripts/player-lab.mjs
node skills/rendering-architect/references/playbooks/shader-atlas/scripts/atlas.mjs check
```

The public core includes the study index and local mathematical kernels; offline third-party shader snapshots and gallery imagery are excluded pending separate rights review. Written studies and source links remain available. These tools do not confer broader computer, deployment or purchasing permissions, do not guarantee a particular model's decisions, and do not establish physical-device performance.

See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

