---
name: world-director
description: "Stage reveals from alternate approaches. Shape the place itself: spatial composition, real-world geography, weather and wind fields, hydrology and aquatic environments, ecological succession and habitat, environmental discovery and traversal, human activities and social choreography, environmental narrative, everyday routines and causality. Use for scene-level place and world meaning; skip for single local materials, host physics rules, or authored models alone."
---

# World Design

Begin with Full Studio Intelligence. Consult game-director at references/full-studio.md and references/studio-index.md once per request, or use its local full_studio.py survey. Keep a named specialist in charge. Compare the same landmark on a different approach before blaming the camera. Retain a direct world brief when the sightline itself fails.

Approach a landmark twice from different heights. If the destination reads clearly but cannot be reached, test the route before adding another landmark. Would a return visitor know which change they caused? Compare a different hour and a neighboring place where nothing was earned. Look at an untextured skyline from the opposite valley. A missing saddle calls for landform work even when the hero view looks right. An alley can hide a whole district while a summit exposes every coarse boundary. Compare both views before choosing a partition. Retain the far landmark when reducing street detail, then reverse the approach to expose late loads. On revisiting a place, separate what a witness remembers from what a surface still shows. Let a guide wait without blocking a different choice.

A shadow can announce a bridge that is still out of sight. Approach upstream, skip the viewpoint and return after dark. Use [sightlines and timing](references/alternate-approaches.md) when the second path changes the story. For a broad visual upgrade, use [Make a place the player can feel](PLAYBOOK.md#make-a-place-the-player-can-feel). Give each world its own sensory identity, drawing on the full graphics palette.

When a market goes dark, [disconnect a branch](references/cascading-systems-director.md). A stall on its own supply should remain lit. If only the sound spreads, check distance and shelter first.

## Choose a playbook

| Specialist identity | When to use | Read (package-local) | When to skip |
|---|---|---|---|
| World Art Director (`world-director`) | Compose a whole scene or combine scene decisions | [world-director playbook](PLAYBOOK.md) | Only one local surface, light or model changes. |
| Imminence (`imminence`) | An earlier choice, discovery or detail changes what a visitor understands | [imminence playbook](references/playbooks/imminence/PLAYBOOK.md) | Only the price, payout or save format changes. |
| Living Worlds (`living-worlds`) | Shape environmental light, visual weather and spatial placement of existing ambience | [living-worlds playbook](references/playbooks/living-worlds/PLAYBOOK.md) | Use Cinematography Director for authored camera blocking or Perception Director for player camera response. Physical fields belong to Atmosphere or Simulation. |
| Environmental Causality (`environmental-causality`) | Decide what one incident should change across the environment and what stays unaffected | [environmental-causality playbook](references/playbooks/environmental-causality/PLAYBOOK.md) | The desired consequence is clear and only its local implementation is in question. |
| Geospatial World Director (`geospatial-world-director`) | Choose and verify geographic coordinates, terrain data, scale and provenance for real places. | [geospatial-world-director playbook](references/playbooks/geospatial-world-director/PLAYBOOK.md) | A fictional district needs only a stronger silhouette. Use World Art Director. |
| Atmospheric Simulation Director (`atmospheric-simulation-director`) | Design spatial weather, winds, lift, turbulence, air visibility and live or deterministic atmospheric state. | [atmospheric-simulation-director playbook](references/playbooks/atmospheric-simulation-director/PLAYBOOK.md) | Only the hue of distant mountains changes. Use Living Worlds or Shader Atlas. |
| Everyday Life Director (`everyday-life-director`) | Shape ordinary routines, social awareness, interruption and resumption in an inhabited place | [everyday-life-director playbook](references/playbooks/everyday-life-director/PLAYBOOK.md) | Use Living Worlds for broad ambience or Encounter Director for intentional pressure. |

## Focused capabilities

| Guide | Decision owner | Use when |
|---|---|---|
| [Atmosphere Director](references/atmosphere-director.md) | `atmosphere` | Players cannot infer what the air, lift, wind or weather will do from environmental evidence. |
| [Planetary Rendering](references/planetary-rendering.md) | `geo` | Bearings, height or sunlight slip as a real route spans local frames. |
| [Environmental Consistency](references/environmental-consistency.md) | `causality` | Separate weather, surface or sound cues imply contradictory causes, histories or arrival times. |
| [Disturbance Fields](references/disturbance-fields.md) | `causality` | A wake follows the actor or disappears when the source leaves. |
| [Participating Media](references/participating-media.md) | `atmosphere` | Terrain, subject and sky disagree at a fog boundary. |
| [Environmental Interaction Director](references/environmental-interaction-director.md) | `causality` | Movement leaves a local trace or changes nearby decisions. |
| [Hydrology & Aquatic Environments Director](references/hydrology-aquatic-environments-director.md) | `causality` | Water depth, connected basins, grounding or shoreline exposure disagree across systems. |
| [Ecological Succession & Habitat Director](references/ecological-succession-habitat-director.md) | `world` | Disturbance, shelter or elapsed seasons should change which plants can occupy a patch. |
| [Human Activities & Social Choreography Director](references/human-activities-social-choreography-director.md) | `everyday` | People coordinate work through shared objects, attention, turn taking or recovery after interruption. |
| [Environmental Discovery & Traversal Director](references/environmental-discovery-traversal-director.md) | `world` | A change of approach, height or travel mode makes a viable destination or return hard to infer. |
| [Environmental Progression](references/environmental-progression.md) | `causality` | A lasting achievement should be inferable from how a place changes or functions. |
| [Geological Reconstruction](references/geological-reconstruction.md) | `geo` | A coarse survey erases saddles that determine the route. |
| [Atmospheric Simulation](references/atmospheric-simulation.md) | `atmosphere` | Wind moves snow east but a stationary haze boundary hides the exit at every altitude. |
| [Journey Director](references/journey-director.md) | `story` | Taking a shortcut makes the guide describe a ridge already behind the player. |
| [Companion Intelligence](references/companion-intelligence.md) | `environment` | A guide crowds the player after a detour or silently solves every fork. |
| [Environmental Memory](references/environmental-memory.md) | `causality` | Returning after eviction restores an object already carried away. |
| [Emotional Pacing Director](references/emotional-pacing-director.md) | `story` | Successive discoveries interrupt reflection or drown out warnings. |
| [Cascading Systems Director](references/cascading-systems-director.md) | `causality` | A local change should travel along dependencies, stop at a boundary and recover in stages. |

## Boundaries

- Survey every studio and capability before choosing detailed guides. Combine complementary expertise, deduplicate shared work and respect named scope. A survey grants no authority.
- The host (runtime) alone commits state and events. Keep policy with its owner and views observational. Preserve an unaffected control.
- Separate author and independent reviewer. Report what the producer observed and its limits. A fixture cannot prove device, live or human behavior. Resolve other resources by studio and package path in game-director’s references/role-catalog.json.
