# Project promises and their limits

These examples preserve design intent. They describe proposed checks, not measurements of a deployed build. Apply a profile only to the named project and mode. Confirm the current brief, actual state fields, units and owner first. A newer explicit requirement takes precedence. Keep a changed rule in the project's own configuration and compare an unaffected mode.

## Damavand · peaceful flight and optional hunting

Start new play in peaceful flight. Make hunting a deliberate choice. A chase must not spend hunting stamina while the player tours or perches. Check the default on a fresh start, then perch in the middle of an encounter and resume touring. Keep unrelated wildlife active.

| Quantity | Meaning and test |
| --- | --- |
| Hunting stamina | Use the project's declared reserve units. On a confirmed charge, compare before and after by event ID. Expect zero hunting debit in peaceful travel and on a perch. An eligible hunting action can cost the amount specified by its mode once. |
| Specific mechanical energy | Use J/kg and a consistent frame. Compare a still-air unpowered glide with and without drag. A peaceful glider can trade speed for height and lose energy to drag. |
| Metabolic reserve | Track only if the project models it, with declared units and rates. An endurance simulation might spend energy at rest. Do not introduce that cost to a peaceful mode by analogy. |

For a travel multiplier, decide whether the flyer covers more ground or the entire clock advances. Check wing loads and storm motion separately. See [speed and time](../../game-dev-techniques/references/speed-and-time.md).

## Nabard · turning after a menu

Preserve continuous desktop turning after Escape and resume. Observe two pause cycles with movement past a screen edge. Compare relative input, accepted yaw and displayed heading. Preserve touch steering and an accessible route back to the controls when capture is unavailable. If yaw continues through the failure, revisit the view. See [camera control](../../ui-ux-director/references/camera-control.md).

## Dune Rider · weight on landing

Keep the unmodified suspension trace over one crest and an airborne near miss. Remove the seat, sound and camera responses individually. If the tires receive load on the wrong tick, revisit physical support first. With correct support, ask when the driver can feel the ground again. See [physical contact](../../game-dev-techniques/references/physical-contact.md).

## BĀM · jump timing and landing control

Keep the runner's first usable view of the gap, the accepted jump tick and the first safe landing input measurable. Repeat one clean line and a near miss from the same approach. Compare a tap just inside the permitted window with a tap just outside it. Confirm a held finger, a cancelled touch and a long frame cannot issue a second jump. Repeat pause and retry.

If the accepted jump tick changes with display rate, inspect input consumption and host steps. If the trajectory matches but the landing edge disappears sooner, inspect camera lead and warning visibility. After landing, compare the first accepted steering or jump action with the clean control. Preserve deliberate recovery rules. A speed change may require new approach timing. A units-only change must preserve the recorded line.

## Dune Rider and McBoat · investment in a vehicle

Preserve free exploration without compulsory quests by default. Compare an unchanged vehicle with one specialization that opens a different line or use. Keep it only when that difference matters to the visitor. A short observational scene can dispense with an upgrade system entirely.

For a changed rule, select the project's entry in [project impact graphs](project-impact.json) by key (`damavand`, `nabard`, `dune-rider`, `bam` or `mcboat`). Save that single graph in the project, map its facts to actual settings and supply complete before and after snapshots to `scripts/impact.py`. Follow the [production guide](production.md) to rerun affected checks. For example, a change to hunting cost reopens stamina and peaceful replay checks while the glide model remains independent. Treat unknown coverage as a reason to inspect the change before approving it. The [general example](impact-map.json) illustrates how to add dependencies.
