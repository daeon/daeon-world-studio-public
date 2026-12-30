# Engines and tools

Map a technique into the existing project before proposing a new engine, framework or provider. Tool names below are navigation aids, not a claim that any tool is installed, connected, licensed or compatible with the project's version.

## Contents

- [Inspect before adapting](#inspect-before-adapting)
- [Engine and framework map](#engine-and-framework-map)
- [Implementation boundaries](#implementation-boundaries)
- [Tool and agent workflow](#tool-and-agent-workflow)
- [Source verification](#source-verification)
- [Primary documentation](#primary-documentation)

## Inspect before adapting

Find the engine/version, language/runtime, renderer, platform/export configuration and dependency locks. Read local API definitions or examples when available. Inspect how the project already represents input, scenes, resources, state, assets, saves and tests.

Distinguish source assets from generated imports and build output. Edit the canonical source or reproducible generator. Do not hand-edit unstable generated IDs or serialized scene data without understanding the format and editor expectations.

Identify the supported execution surface: headless tests, editor, browser, packaged build or physical target. Use the best available surface and report the resulting evidence level. A missing editor may still permit a rules simulation or static check, but not an observed rendering claim.

## Engine and framework map

| Project family | Map the technique into | Resolve first | Useful proof |
|---|---|---|---|
| Godot | Existing nodes/scenes, resources, signals, scripts and renderer facilities | Installed version, renderer, physics timing and export target | Small scene or headless rules probe, then relevant exported build |
| Unity | Existing objects/components, assets, animation/UI systems and selected render pipeline | Editor/package versions, pipeline, platform and input architecture | Play-mode behavior plus target build/profile |
| Unreal | Existing actors/components, Blueprint/C++ boundaries, materials, animation and engine tools | Engine/plugins, project module boundaries and target platform | Representative level, packaged build and profiler capture |
| Web/Canvas/WebGL/WebGPU | Existing game loop, scene graph or renderer, DOM/canvas interface and browser storage | Library versions, supported browser capabilities, context and input constraints | Real browser interactions, loading, focus and target-device performance |
| Narrative/visual-novel engine | Story state, passages/labels, choice logic, screen language, rollback/save features | Story format/runtime, persistent variables and supported accessibility path | Playable branch traversal, save/load and text/layout checks |
| Custom C/C++/Rust/Go or similar | Existing simulation/render/audio/input boundaries and platform layer | Ownership, threading, clocks, build configuration and available libraries | Focused harness plus end-to-end playable build |
| Lightweight 2D framework | Existing update/draw/input lifecycle and content format | Main-loop timing, platform APIs and asset delivery | Minimal real interaction at intended resolution/input |
| Data-oriented or ECS framework | Existing entity/component scheduling, resource ownership and systems | Access ordering, serialization, deterministic constraints and profiling evidence | Measured workload with preserved behavior |
| Mobile-native or embedded game | Existing lifecycle, rendering surface, device input and storage | Suspend/resume, permissions, memory, thermal and device constraints | On-device interruption and extended-play checks |
| XR/AR project | Existing interaction framework, tracking spaces and rendering path | Headset/device runtime, tracking loss, physical scale, input and comfort constraints | Actual device use; desktop preview is limited evidence |
| Tabletop/paper prototype | Rules, components, state notation, information visibility and test scripts | Human bookkeeping, physical affordances and setup/reset cost | Observed play, illegal-action ambiguity and rule comprehension |

Apply the same selection workflow to unlisted engines or hybrids. Names such as Phaser, Three.js, Babylon.js, Bevy, Defold, GameMaker, Construct, LÖVE, SDL, Pygame, Twine, Ren'Py and Ink identify different kinds of tools; verify their actual role and current APIs rather than assuming interchangeable full-engine capabilities.

## Implementation boundaries

Keep the technique's intent independent of an API name. "Use a persistent interaction field" might become a render texture, a CPU grid, sparse chunks or an event history depending on gameplay queries, persistence and platform support. "Use a spring" might animate a UI property without participating in the physics engine.

| Requirement | Boundary to define |
|---|---|
| Input forgiveness | Which action timestamps are buffered and when a state consumes them |
| Procedural motion | Who owns the transform; how collisions and teleports interact |
| Simulation | Which clock and data own authoritative updates |
| Rendering | Which pass/space applies the effect and which settings disable it |
| Audio | Which game event triggers playback and which clock schedules it |
| Persistence | Which stable data is stored and how versions migrate |
| Multiplayer | Which side decides the outcome and what each client may know |
| Content generation | When output is produced, validated, cached and identified |
| Accessibility | Which semantic information and alternate input paths remain available |

Do not mechanically translate a TypeScript demo into GDScript, C# or C++ without checking update timing, memory behavior, color space, texture formats, coordinate conventions and target APIs. Reproduce the mechanism first; verify the engine-specific adaptation separately.

For an existing engine facility, prefer a minimal configuration experiment before writing a replacement. For a new library or plugin, inspect maintenance, compatibility, dependency/license implications and a clean removal path. Avoid changing a renderer or engine version as an incidental side effect.

## Tool and agent workflow

Use already available project tools and native APIs or CLIs. Use MCP/editor integrations when they expose a required operation reliably; absence of MCP does not prevent filesystem/code work. Verify actual tool schemas before invoking them. Do not fabricate an endpoint, tool name, import setting or installation success.

Separate independent agent work by artifacts and contracts: a renderer module, a rules evaluator, a set of assets, a narration batch or a test fixture. Assign one owner for shared scenes, import metadata and integration. Review the assembled behavior; separate successful subtask reports do not prove the whole game works.

For generated media, preserve editable source/prompt/settings and produce formats the game imports predictably. Validate dimensions, alpha, orientation, channels, loop seams, sample rate and loudness as relevant. Cache reusable outputs and keep source/provider provenance with the asset.

For paid services, check current capability, authorization and budget before usage. Prefer a small representative batch before scaling generation. Do not put production credentials in game clients or send private source/assets to a service without applicable authorization. Treat generative output as candidate content requiring technical and creative validation.

For runtime generative features, define bounded request/output schemas, latency and cost limits, validation, caching, cancellation and offline/service-outage behavior. Keep game-state changes behind explicit rules and authority checks. An NPC's generated text must not become an unchecked executable command or a reliable source of hidden game information.

## Source verification

Use project-local evidence first for installed versions and actual usage. Use official engine/library/provider documentation or original research/author material for unfamiliar or version-sensitive techniques. Distinguish a supported API from a research prototype or a community port.

Record the exact relevant version or commit for copied/adapted code and imported assets. A web page describing an algorithm is not itself a reuse license. Verify licenses for each component and distinguish code, art, fonts, audio and generated outputs.

Do not freeze prices, credit costs, supported platforms or current version numbers into a reusable recipe. Store where to verify them. If documentation is unavailable, preserve a clear assumption and use a local experiment where possible rather than silently inventing support.

Use current primary sources for platform/store requirements. Avoid claims of legal or certification compliance from general technical guidance. Continue unrelated local work when a source or integration is blocked.

## Primary documentation

- [Godot documentation](https://docs.godotengine.org/en/stable/) — choose the version matching the project.
- [Unity manual](https://docs.unity3d.com/Manual/index.html) — choose the installed editor and package versions.
- [Unreal Engine documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine) — choose the project's engine version.
- [MDN WebGL best practices](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices) — browser graphics behavior and constraints.
- [Ink](https://www.inklestudios.com/ink/) — narrative language and official integration links.
- [Ren'Py documentation](https://www.renpy.org/doc/html/) — visual-novel scripting, UI and runtime guidance.
- [Sprite Fusion Game Dev Atlas](https://www.spritefusion.com/game-dev-atlas) — original inspiration for technique discovery, demonstrations and use cases; its pixel-art emphasis does not limit this skill.

Documentation entry points checked 2026-11-27. Follow the relevant version-specific pages when implementing; this map is not a compatibility certification.
