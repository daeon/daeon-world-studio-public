# Ask one question at a time

When the keys are unknown, begin with [Adaptive Analysis Director](adaptive-analysis.md). A selected craft becomes a plan only after you know the decision. Analysis-only selectors remain in triage until a concrete decision is named.

Start with a prediction the player can make and an observation that could change your mind. If a buggy feels weightless, check the support tick against the wheels before designing a stronger impact cue. A wrong support tick sends the work back to the host. With the trace held fixed, Embodiment can judge the cue across the seat, sound and camera. An independent observer must still check whether a driver can tell the difference.

The opt-in schema 2 planner runs alongside the stable [decision router](../scripts/route.py). Run these commands from the game-director package.

```sh
python3 -B scripts/plan.py embodiment perception audio --project dune-rider
python3 -B scripts/plan.py runtime audio 'Camera Director' --project nabard
python3 -B scripts/plan.py --brief brief.json
```

A flat list has no declared dependencies. The planner retains known tasks, shows alternatives for unclear names and splits independent questions when no specialist can settle the whole list. Pick gameplay-camera for continuous control or cinematic-camera for a directed shot. If both share the view, describe the handoff and preserve accepted input. Use a brief to keep coupled tasks together. A blocked question holds its own dependents.

## A brief with a reversal condition

```json
{
  "schema": 2,
  "outcomes": [{
    "id": "wheel-contact",
    "question": "Can the driver tell when the wheels regain support?",
    "keys": ["embodiment", "perception", "audio"],
    "preserve": ["host.contactTrace", "airborne.nearMiss"],
    "reopen_if": "Support differs before feedback is applied",
    "escalate_to": "runtime",
    "checks": [
      {"claim": "Support timing is unchanged", "requires": "trace"},
      {"claim": "Contact is easier to feel", "requires": "human"}
    ]
  }]
}
```

Add another outcome with a unique id and a list of prerequisite ids in `depends`. Name an `outcome_owner` only when the brief makes the choice clear. The owner must hold an assigned decision. A coordinator resolves tradeoffs across studios. The previous lead remains visible for comparison. A rule is a proposed interpretation. Reject the contact rule if support is still disputed or the bake rule if the mesh is changing.

## Boundaries and checks

The output is advice. It grants no edits or approval. A planned task can still lack evidence. Keep state and committed events with runtime, the critic read-only and replay edits inside isolated verification artifacts. Run [strict verification](strict-evidence.md) separately for each claim, with its own plan ID, candidate binding, check and evidence level. Keep the same protected control across trials. A matched trace cannot establish what a driver felt. Keep any unsupported claim open.

For a named game see [project promises](project-profiles.md). Pass `--project damavand --before before.json --after after.json` with the two fact maps from your project, using the keys in [the graph](project-impact.json). Reopen checks reached from changed facts. Verify the graph covers the change before trusting an unchanged branch. Missing values or unrecognized changes leave coverage unknown.

## Verify each claim on one build

Supply the same independent brief and mode, the delivery plans, the observer's receipts and the actual evidence directory. Both files use the outcome ID as the first key and exact claim text as the second. Under each claim, put a complete [delivery plan or matching receipt document](strict-evidence.md), respectively. In the delivery plan set `outcomes` to that claim mapped to the ordered decision list from the planner. Use the exact claim text as the outcome owner's check and the specified level as its required evidence. Keep the supporting decisions and capability IDs. Bind each plan to a different plan ID and the same candidate digest.

```sh
python3 -B scripts/plan.py --brief brief.json --reports reports.json --receipts receipts.json --evidence-root evidence
```

An empty object in each file shows pending claims. The command exits 1 until all checks and their prerequisite outcomes have independent support. An invalid or mismatched document exits 2. A matching receipt verifies the declared link to an artifact. The reviewer still has to inspect its contents and the preserved controls.
