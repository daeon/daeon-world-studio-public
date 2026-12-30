# Generic probe contract and open fixture

Use [probe_runner.py](../scripts/probe_runner.py) and [probe_fixture.mjs](../scripts/probe_fixture.mjs) as the starter template for wiring any local game or simulation build into [playtest.py](../scripts/playtest.py).

Every probe must declare:

1. **Pinned inputs and harness:** hash the runner/fixture source and runtime version inside `conditions` so mid-experiment drift fails loudly.
2. **Positive controls:** verify the intended behavior across multiple seeds or routes and preserve a `match` route signature so silent branch divergence is rejected.
3. **Negative control:** include a zero-input or failure-omission case (`noFreePassOnOmission`) proving the game still fails and recovers honestly when the player does nothing.
4. **Honest evidence scope:** report exact `level` (`fixture`, `trace`, `emulator`, `device`, `live`, `human`) and explicit `limits`. A fixture never establishes rendered frame quality, physical-device responsiveness, or human enjoyment.

## Quick start (zero external repos required)

From `skills/game-director`:

```sh
node scripts/probe_fixture.mjs --demo
python3 -B scripts/probe_runner.py --contract > /tmp/probe-contract.json
mkdir -p /tmp/control && echo '{"windowMs":420,"speedScale":1.0,"boost":0.18}' > /tmp/control/config.json
python3 -B scripts/playtest.py /tmp/probe-ledger init /tmp/probe-contract.json scripts/probe_runner.py /tmp/control
```

Adapt `probe_fixture.mjs` to invoke your own Three.js, Godot, PlayCanvas, Unity, or Unreal deterministic test driver while preserving the same JSON contract. Historical private-project trial adapters live outside the installed plugin in the repository's `eval-fixtures/private-projects/` suite.

## Evidence provenance

The reference runner supports only `fixture`. Requesting device, emulator, human, live, artifact or trace evidence from it yields an invalid comparison before ranking. Each scenario retains the producer's `level`, `limits`, run ID, raw source and harness digests and the digest of the serialized report. The conditions pin the staged harness fingerprint separately. Keep original reports if later audit or acceptance requires their bytes.

A custom driver declares the observed scope on each scenario and preserves the original nonempty limits. The report and every observation must agree with the requested scope. Only legacy unit and fixture drivers can omit both row fields. Run identity and provenance declarations do not authenticate the observer. Use separate independent receipts for release claims.

A `keep` decision ranks an artifact under the trial conditions. It leaves independent acceptance unverified. Use `status` to inspect historical ledgers. Pre-6.0 ledgers have unknown provenance and need a fresh baseline before comparing new work. Check the observed levels on each attempt, including older drivers that leave their level unknown.
