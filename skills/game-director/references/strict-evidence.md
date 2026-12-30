# Structural plans and independent evidence

A routing or checker pass proves structure, not that the world works. Compile a director-only request as **triage**, choose the concrete decisions before making delivery promises. If workstreams genuinely do not exchange fields or handoffs, declare their exact connected components, for example:

```json
{"workflows":{"Economy":["progression"],"Sound":["audio"]}}
```

The checker rejects undeclared disconnected assignments and any cross-workstream data dependency in a declared forest. Declared workflows suppress automatic art assignment; include World Art Director explicitly if a shared scene composition is an actual decision. Each role still has a single registered owner, and each decision needs its own acceptance check.

## Strict receipts

`check.py plan.json` checks structural validity and labels nonpending observations without receipts **unverified**. Its legacy outcome `supported` describes reported checks only. Independent acceptance requires strict mode, a complete brief and verified observations.

Use `python3 scripts/check.py plan.json --require-supported --outcomes brief.json --receipts observations.json --evidence-root evidence/` for an externally observed review, or pass `--release` for release-grade independent acceptance. The plan must declare explicit acceptance outcomes and `required_evidence`, which maps every assigned decision to its intended evidence level. For example, `{"runtime":"device","interface":"human"}` asks for a physical device run and separately observed human use; neither a fixture nor an emulated phone meets these requirements. The independently supplied brief is a map of outcome names to decision-key lists. Missing assignments, incomplete observations, missing capability receipts, unlinked runs, or unknown guide traces leave strict support pending.

### Release binding

Use the same `plan_id` and `candidate_sha256` (64 lowercase hexadecimal characters) on the plan, the receipt document, **every observation, guide and capability row** and the corresponding guide and capability read events in the trace. Each release observation needs a nonempty `run_id`, including unit, fixture and artifact observations. A separate run for a read requires an explicit `run_links` entry mapping the observation run ID to a list of linked read run IDs. The checker verifies the actual playbook and capability digests as well as the trace artifact digest. A capability event carries `event` set to `capability_read`, its `capability` ID, `capability_sha256`, `run_id` and both bindings.

Release checks reject incomplete rows or a trace recorded against a different candidate, even if the envelope matches. Preserve older receipts for local comparisons. Obtain fresh release observations when their original bindings are unknown. The checker can verify local bytes and declared identities only. A trusted independent producer remains responsible for identifying the actual tested build.

### Local strict checks

Levels: `unit` and `fixture` (offline tests), `artifact` (inspected artifact), `trace` (recorded run), `emulator` (emulated device), `device` (physical device), `live` (identified deployment), `human` (observed human use). Evidence scopes are deliberately not interchangeable. Record check wording and the appropriate receipt; a fixture is never evidence of native plugin invocation, a deployed site, real phone interaction, or subjective player enjoyment.

Obtain a receipt from a separate reviewer or instrument, outside the plan author's claims. A minimal local receipt document for `--require-supported` (replace placeholder digests with actual SHA-256 hashes):

```json
{
  "observations": {
    "runtime": {
      "observer": "independent-reviewer",
      "check": "Complete the turn on the physical phone",
      "status": "pass",
      "level": "device",
      "evidence": "Observed a full turn without input loss",
      "artifact": "phone-run.txt",
      "sha256": "<64 hex characters>",
      "device": "Physical Android phone",
      "device_kind": "physical",
      "run_id": "controlled-run-42"
    }
  },
  "guides": {
    "game-dev-techniques": {
      "observer": "execution-trace-collector",
      "guide": "game-dev-techniques",
      "guide_sha256": "<SHA-256 of the actual guide revision>",
      "artifact": "execution.json",
      "sha256": "<SHA-256 of execution.json>",
      "run_id": "controlled-run-42"
    }
  }
}
```

A guide trace must be structured JSON (an array or an object with an `events` array) containing a matching event:

```json
{"events":[{"event":"guide_read","guide":"game-dev-techniques","guide_sha256":"<actual guide SHA-256>","run_id":"controlled-run-42"}]}
```

An actual runtime may use different trace formats; translate only positively observed events into this format, preserving run identity and source artifacts. Do not fabricate read events. When native trace access is absent, guide use remains unknown even when a model reports reading guides. `reported_reads`, `observed_reads`, `unknown_reads` and `unreported_reads` make this distinction visible. A guide receipt is tied to the exact local guide revision.

Physical device or emulator receipts need device identity and corresponding `device_kind` (`physical` or `emulated`); traces, live, device, emulator and human receipts need a run ID; live receipts additionally identify `deployment`, human receipts describe `method`. Paths must be local to the designated evidence directory and SHA-256 must match, including after symlink resolution. The validator does not access a deployment, instrument a phone, authenticate a reviewer, verify that an operator is human or attest any claim itself. It checks receipt provenance declarations, exact check/claim bindings, and artifact integrity; the caller must obtain independent trustworthy observations first. Never treat a self-generated receipt as independent evidence.

A view is observational evidence, not physical authority. A reviewer or interface can read view fields, but cannot derive a state/event or game-rule policy from them. Include optional `depends_on` lists of upstream field IDs to expose this boundary; the checker rejects declared presentation-derived authoritative inputs. Absence of such declarations is not proof of independence. Keep production edits separate from replay test artifacts: Replay may declare `verification_writes` for isolated test/fixture/verification/benchmark paths, not production. Preserve the oracle under review; the path check alone does not establish that an edited fixture is a new test rather than an existing oracle. Visual Critic has no edits.

## Reading a result

Use `release_accepted` for the verdict. The historical field `release_grade` reports only whether release checks were requested. A supported observation in `claims` can still have a missing playbook read, missing capability or uncovered outcome. Check the overall verdict before relying on the individual observations. For several independent evidence levels on the same decision, use [outcome planning](planning.md).
