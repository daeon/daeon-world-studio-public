# Networking and persistence

Choose authority, time, failure recovery, and ownership before choosing a transport or service. Keep the game's scope explicit: local multiplayer, asynchronous turns, a small co-op session, and a persistent shared world have different requirements.

## Contents

- [Scope and early risk probes](#scope-and-early-risk-probes)
- [Authority and authentication](#authority-and-authentication)
- [Simulation synchronization techniques](#simulation-synchronization-techniques)
- [Budgets and session lifecycle](#budgets-and-session-lifecycle)
- [Persistence design](#persistence-design)
- [Service failure and security](#service-failure-and-security)
- [Proof to retain](#proof-to-retain)
- [Primary sources](#primary-sources)

## Scope and early risk probes

| Scope | Sensible starting architecture | Main cost / failure | First hard probe |
|---|---|---|---|
| Local couch / hotseat | One simulation, distinct player/device identities, local save policy | Input assignment, disconnects, shared versus private UI; online machinery adds no value by itself | Join, leave, reconnect, and reassign controllers mid-action |
| Async turns / correspondence | Durable validated commands with turn/version checks | Duplicate submissions, stale turns, abandonment, hidden-information leaks | Submit the same move twice and race two devices |
| Real-time co-op | Host-authoritative or dedicated simulation, replicated state, selected prediction | Host departure, latency, cooperative physics, host trust | Host leaves during a shared interaction and a pending save |
| Competitive action | Trusted authoritative outcomes with local responsiveness and bounded historical validation | Fairness, cheating, correction visibility, bandwidth and server CPU | High-latency duel with loss, jitter, and simultaneous attacks |
| Fighting / precise small simulation | Evaluate rollback or lockstep from replay cost and determinism needs | Snapshot cost, repeated simulation, audiovisual side effects | Worst expected rollback depth during the most expensive action |
| Large RTS / strategy | Evaluate deterministic commands or authoritative state by simulation cost and unit count | Slowest peer, desync, late join, hidden information, command bursts | Large army battle across intended platforms with replay hashes |
| MMO / persistent shared world | Partitioned authority, durable transactions, interest management, explicit handoff | Hotspots, distributed ownership, operations, cross-region latency | Crowded boundary/handoff plus duplicated transaction and service loss |

Do not equate player count with interaction count. A packed arena can be more demanding than a large sparse world.

Before full integration, build two actual processes and inject asymmetric delay, jitter, loss, duplication, reordering, disconnect, and reconnect. A same-machine happy path does not demonstrate network suitability.

Define acceptable input response, correction size, remote-state age, reconnect behavior, and data-loss window. Choose test conditions from the target audience; label any provisional values.

## Authority and authentication

Authentication proves an identity; authorization decides allowed actions; simulation authority decides accepted world outcomes. Implement all three separately.

| Concern | Mechanism and best use | Avoid / cost | Observable proof |
|---|---|---|---|
| Identity / session | Validate a provider token or authenticated session on the trusted service; bind connection to player | Client claims and transport encryption alone do not grant authorization | Expired, replayed, and wrong-audience credentials fail as specified |
| Action authorization | Check ownership, phase, inventory, cooldown, range, and required permissions against authoritative state | Trusting client damage, currency, timestamps, or object ownership enables invalid outcomes | Forged/stale commands cannot alter unrelated players or resources |
| Listen-server authority | A participating host decides world state; fit trusted small sessions | Host advantage and host cheating remain; host migration is extra work | Host departure has a documented recover/terminate path |
| Dedicated authority | A trusted server validates and simulates outcomes; fit competitive or persistent worlds | Hosting, deployment, regional capacity, monitoring, and recovery cost | Server rejects impossible actions while legitimate clients stay responsive |

Use maintained platform/transport authentication and cryptography. Follow the current provider's token validation contract; do not invent a protocol or embed server secrets in clients [N1].

Replicate only information each recipient is entitled to know. Hiding an object visually does not prevent inspection if its secret state is transmitted.

## Simulation synchronization techniques

| Technique | Mechanism and best use | Avoid / cost | Observable proof |
|---|---|---|---|
| Authoritative snapshots | Send selected server state with tick/version; fit many real-time worlds | Frequent full snapshots waste bandwidth; stale data needs ordering | Clients reject older state and converge after loss |
| Client prediction | Immediately simulate locally owned inputs; fit responsive movement/actions [N2] | Prediction requires compatible rules and enough state; interactions create error | Local response remains immediate and corrections stay within target bounds |
| Reconciliation | Restore acknowledged authoritative state, discard acknowledged inputs, replay the rest [N2] | Replaying incomplete state or effects duplicates outcomes | Recorded input/ack/state trace explains each correction |
| Remote interpolation | Render buffered snapshots on a delayed timeline; fit other actors [N3] | Added presentation latency; buffer underruns and variable packet spacing | Remote motion stays smooth at tested jitter without excessive age |
| Extrapolation | Predict beyond newest known state for a bounded time | Collisions and abrupt actions are unpredictable; long gaps create large errors | Timeout degrades predictably and correction size is measured |
| Rollback | Snapshot state, predict missing inputs, restore and resimulate when late input arrives [N4] | CPU grows with replay depth; memory, determinism, and side effects constrain scope | Full-state restoration reproduces results without duplicate sound/reward events |
| Deterministic lockstep | Exchange tick-indexed commands and advance on agreed input sets [N5] | Input delay, slow participants, desync recovery, and hidden-information trust | Cross-target hashes match; missing input has bounded wait/recovery behavior |
| Lag compensation | Validate an action against bounded historical collision state [N6] | Shooter/victim fairness tradeoff; history memory and timestamp abuse | Server trace shows validated rewind interval and historical hit shape |
| Relevancy / interest management | Send state by spatial region, visibility, ownership, team, or subscription | Entry/exit churn and stale dependencies complicate state | Dense hotspot bandwidth stays bounded; entering interest receives full baseline |
| Delta encoding / quantization | Send changes relative to known baselines and reduce precision | Lost baselines need recovery; quantization can alter collision/prediction | Reconstructed state error stays within explicit tolerances |
| Reliability classes | Separate durable commands from replaceable state updates | Reliable ordered streams can delay later messages; browser/platform transports differ | Loss does not stall unrelated essential traffic |

Do not combine these as interchangeable labels. Prediction advances local intent; interpolation displays remote history; reconciliation repairs local state; rollback replays past simulation; lag compensation changes the historical view used to validate an action.

For reconciliation, preserve a sequence of complete local inputs and an authoritative acknowledgment:

```text
on_snapshot(snapshot, last_processed_input):
    reject_if_stale(snapshot.tick)
    authoritative_state = snapshot.state
    remove_inputs_up_to(last_processed_input)
    predicted_state = restore(authoritative_state)
    for input in remaining_inputs_in_order:
        predicted_state = simulate(predicted_state, input)
    update_presentation_correction(predicted_state)
```

Apply correction smoothing to presentation only when rules allow it. Collision truth, teleport, death, and possession changes may need an immediate authoritative change.

- Identify transient effects by stable event IDs; suppress, reconcile, or defer repeats when replaying simulation.
- Include RNG, timers, spawned entities, ownership, and relevant solver state in the rollback contract. A position-only snapshot is rarely sufficient.
- Separate simulation tick rate, input send rate, snapshot rate, and rendering rate. Increasing one does not automatically improve the others.
- Bound accepted input age, future ticks, command frequency, movement magnitude, and rewind windows on the authority.
- Define late join and desync recovery: baseline snapshot plus subsequent ordered changes, protocol compatibility check, or explicit session refusal.

## Budgets and session lifecycle

Estimate traffic before implementing large-scale replication; then measure serialized traffic including headers, retransmits, encryption, and join bursts.

```text
approximate_payload_per_client = relevant_entities * bytes_per_update * updates_per_second
server_egress = sum(per_client_payload) + protocol_overhead + recovery_traffic
rollback_cpu ≈ current_tick_cost + resimulated_ticks * replay_tick_cost
history_memory ≈ retained_ticks * authoritative_snapshot_size
```

Illustration only: 100 relevant entities × 32 bytes × 20 updates/s = 64,000 payload bytes/s per client, before overhead. Twenty equivalent recipients imply about 1.28 MB/s server payload egress. Actual delta sparsity and relevancy can change this substantially.

Reduce irrelevant entities and update unnecessary fields before reducing precision that affects gameplay. Budget the crowded worst region, not merely the average population.

- Give connections explicit states: authenticating, joining, active, suspended, reconnecting, leaving, closed. Bound each transition's resources and time.
- Define reconnect identity, timeout, ownership lease, and duplicate-session behavior. A new socket is not automatically a new player.
- Decide whether a disconnected player pauses, becomes AI-controlled, remains vulnerable, or forfeits; surface the choice consistently.
- Treat host migration as a separate state-transfer/authority-election feature, or end the session with preserved progress. Do not imply it comes free with peer networking.
- For world shards, define one owner for each mutable object and a durable handoff protocol; retrying a handoff must not duplicate ownership or items.
- Version protocols and reject incompatible clients clearly. Rolling upgrades may need compatibility windows and migration procedures.

## Persistence design

Separate durable player truth from reproducible caches, cosmetic settings, downloaded content, and transient session state. Choose a save point representing a coherent simulation state.

| Technique | Mechanism and best use | Avoid / cost | Observable proof |
|---|---|---|---|
| Versioned save envelope | Store schema/build/content versions, durable IDs, payload length and integrity metadata | Version alone does not define migration or compatibility | Each supported historical fixture loads or fails without destroying the original |
| Atomic file replacement | Write a complete temporary file, validate, then use platform-supported replacement; retain a recovery copy | Atomic rename and power-loss durability vary by filesystem/platform; flushing rules matter | Kill the process at each write phase and recover a complete old or new save |
| Transactional database | Commit related changes atomically; fit structured local/server persistence [N7] | Transaction size, contention, disk durability settings, and schema maintenance | Crash injection never exposes a half-applied inventory/economy change |
| Stable IDs / references | Serialize durable object/content IDs and reconstruct references after load | Runtime pointers, array indices, and mutable names are unstable | Reordered content and spawn order preserve intended references |
| Incremental migration | Transform known schema versions step by step; validate before replacing the original | Destructive or skipped migrations can lose information | Golden old saves migrate reproducibly and preserve invariants |
| Snapshot + journal | Store a compact state plus ordered accepted operations; fit recovery and audit needs | Replay time, log growth, schema evolution, and duplicate application | Snapshot/journal boundary recovers without omission or double application |
| Optimistic concurrency | Save against an expected revision; reject or merge concurrent updates | Blind last-write-wins loses progress | Two-device write race preserves both candidates or applies a valid merge |
| Cloud conflict policy | Track lineage/revision/device metadata and present meaningful choices when needed [N8] | Clock timestamps alone cannot establish causal order; generic merges break games | Divergent offline branches are preserved and resolved intentionally |
| Offline progress | Integrate elapsed progress with bounded analytic/event-based rules | Client clocks are editable; naïve per-second replay is expensive | Negative/huge elapsed time and repeated claims obey the stated policy |
| Idempotent transactions | Bind operation key to authenticated actor, request intent, and recorded outcome [N9] | Key reuse with different payload and expired dedupe windows need handling | Retrying after response loss grants/spends exactly once |

Example envelope; add fields only when their semantics are defined:

```json
{
  "schema_version": 4,
  "content_version": "catalog-12",
  "save_id": "stable-save-id",
  "revision": 27,
  "parent_revision": 26,
  "simulation_tick": 91020,
  "generator": {"version": 3, "seed": "stable-seed"},
  "payload": {"entities": [], "progress": {}}
}
```

Use checksums to detect accidental corruption; they do not prove a client save is authentic. A secret shipped in the client cannot establish server-level trust.

For purchases, rewards, trades, or shared resources, commit validation, debit/credit, operation identity, and outcome consistently. If a remote payment/provider participates, design explicit reconciliation rather than assuming a local transaction makes the whole workflow atomic.

Capture a coherent snapshot on the owning thread or under an appropriate synchronization scheme, then serialize/write off the hot path. Report completion only after the required durability boundary succeeds.

Retain backup/recovery paths until the new save passes structural and semantic validation. On unsupported future schemas, preserve the file and explain the incompatibility instead of overwriting it.

## Service failure and security

- Give every service call a deadline and bounded retry policy. Use jittered backoff for transient failures and idempotency for retried mutations [N9, N10].
- Keep local gameplay available when the product supports it; distinguish temporary unsynced progress from confirmed cloud progress.
- Queue a bounded set of durable pending operations only when replay is safe; never promise a purchase or ranked result before authority confirms it.
- Handle authentication expiry, permission loss, rate limits, maintenance, full storage, corrupted files, and unavailable cloud saves as explicit states.
- Offer actionable recovery: retry, continue offline, select a preserved save, reconnect, or return to a safe screen. Avoid endless spinners and repeated destructive overwrites.
- Parse untrusted packets/saves with size, depth, type, range, and resource bounds. Reject non-finite numeric values and invalid references before simulation.
- Keep secrets and privileged mutations on trusted services; minimize exposed player data and avoid logging credentials.
- Rate-limit abusive operations and cap per-connection work before expensive deserialization, pathfinding, or object creation.
- Use server-side invariants and telemetry to detect impossible state; client anti-cheat is not a substitute for authority.

## Proof to retain

| Failure injection | Required evidence |
|---|---|
| Loss, reorder, jitter, duplication | State convergence, input latency, correction magnitude, remote-state age, and actual traffic |
| Max rollback / crowded relevancy | Replay CPU, snapshot memory, bandwidth, and visible/audible side-effect behavior |
| Timeout after successful mutation | Retry returns the recorded outcome without another grant, charge, or move |
| Save interrupted at every phase | Complete prior/new save survives; corrupt candidate is quarantined |
| Old schema / missing content | Deterministic migration or clear safe refusal preserving original data |
| Two offline devices / clock jump | Conflict behavior preserves progress candidates and reward invariants |
| Host/server/service departure | Defined session outcome, bounded recovery, and honest progress status |
| Forged identity / input / save | Unauthorized state changes are rejected with bounded server cost |

Deliver the authority diagram or table, protocol/save versions, budget measurements, failure traces, and concrete recovery behavior. Reuse the simulation reference for deterministic state design.

## Primary sources

- **N1:** Valve, [User Authentication and Ownership](https://partner.steamgames.com/doc/features/auth); use the corresponding official contract for the selected platform.
- **N2:** Gabriel Gambetta, [Client-Side Prediction and Server Reconciliation](https://gabrielgambetta.com/client-side-prediction-server-reconciliation.html).
- **N3:** Glenn Fiedler, [Snapshot Interpolation](https://gafferongames.com/post/snapshot_interpolation/).
- **N4:** Tony Cannon / maintainers, [GGPO rollback SDK](https://github.com/pond3r/ggpo).
- **N5:** Glenn Fiedler, [Deterministic Lockstep](https://gafferongames.com/post/deterministic_lockstep/).
- **N6:** Valve, [Source SDK lag compensation implementation](https://github.com/ValveSoftware/source-sdk-2013/blob/master/src/game/server/player_lagcompensation.cpp); its historical constants are examples, not defaults for other games.
- **N7:** SQLite authors, [Atomic Commit in SQLite](https://www.sqlite.org/atomiccommit.html) and [transaction guarantees](https://www.sqlite.org/transactional.html).
- **N8:** Valve, [Steam Cloud documentation](https://partner.steamgames.com/doc/features/cloud); provider sync does not define game-specific merge semantics.
- **N9:** AWS Builders' Library, [Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/).
- **N10:** AWS Builders' Library, [Timeouts, retries, and backoff with jitter](https://d1.awsstatic.com/builderslibrary/pdfs/timeouts-retries-and-backoff-with-jitter.pdf).
