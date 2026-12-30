# Choosing evidence

What observation would make you reverse the decision? For a blocked vehicle, wheel spin can explain engine strain while the scenery remains still. Look for dust, footsteps or distance rewards that fire even when the car cannot travel. If a change fixes the blocked case, check ordinary driving too.

Match the test to the claim. A sketch can demonstrate a compositional idea. A recording may reveal a timing error. A still image cannot establish that a control responds under load. An emulator cannot establish device speed. For a claim about enjoyment or retention, identify what a person actually did and over what interval.

When a comparison matters, hold the relevant route, seed, camera and conditions steady. Change the suspected cause. Try an angle or input outside the tuning set. Independent critique can reveal assumptions. Label self-review honestly when working alone. If successive corrections fail, revisit the explanation before spending more of the shared review budget.

Prioritize defects by the harm to the intended experience. Keep an unresolved result open, even at the review limit. One sentence can cover a small change. For multiple contributions, connect each requested outcome to its owner or owners, what changed, the actual check and any missing proof. Keep a single record across contributors. An integrated assessment counts as a round. A diagnostic command by itself does not.

## Optional records

In a checked plan, `outcomes` maps claims from the brief to the decisions each requires. Each decision has one accountable owner. In `review`, supply an integer `rounds` and `observations` keyed by decision. Each observation has a status of `pass`, `fail` or `pending`. Include the evidence level and an actual observation, artifact or reproducible command for a pass or failure. Add a note for failed or pending work and a regression control for a correction. If several claims depend on a decision, its weakest unresolved claim controls its status.

A legacy plan without an outcomes map can describe the submitted decisions only. To check an independent brief, use `python3 scripts/check.py plan.json --outcomes brief.json --require-supported`. This compares declared outcomes, reported reads and review records. Exit 0 indicates support within the supplied scope, 1 an incomplete or unsuccessful review and 2 an invalid record. Without the flag the exit code checks structure. See [integration](integration.md) for examples. Keep any claim about real execution tied to actual evidence.
