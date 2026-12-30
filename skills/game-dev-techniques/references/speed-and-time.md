# Which clock should change?

**Question.** Does a speed option change travel per world second, world seconds per real second, replay presentation or just the displayed unit?

**First observation.** Compare the same short command sequence with the option off and on. Sample host ticks, displacement, one unrelated walker, one weather sample at a fixed location and the displayed number. Start with constant air and level terrain. Match the comparison axis to the promise.

| Promise | Expected observation | Decision and owner |
| --- | --- | --- |
| Faster travel | At equal world time the actor travels farther. Unrelated activity at fixed anchors stays on time. Earlier contact at the same landmark may be real. | Runtime changes locomotion. Simulation checks the meaning of the shared clock. |
| Faster world | More world ticks pass per wall second. Independent processes agree again at the same world tick under the same ticked inputs. | Simulation defines the clock contract with [Temporal Orchestration](temporal-orchestration.md). Runtime consumes inputs and applies steps. |
| Faster playback | A recorded tick still resolves to the recorded state and events. The viewer reaches it sooner. | Replay compares recorded state and seek history. Runtime remains the only state writer. |
| New units or label | Host commands, ticks, movement and events match. Only the readout changes. | Interface owns the display and units. |

**Protected control.** Retain an unboosted run. Repeat pause and resume and compare the first divergence across two display rates. Confirm a faster viewer does not duplicate a landing, spend an extra charge or alter a saved state.

**Counterexample.** A walker may pass sooner because the viewer reached the walker sooner. Compare at fixed world coordinates. If the clocks match but a moving landmark is smeared, inspect visual history. If the acceleration changes the last safe steering input, reopen camera lead and warning timing.

For retests, use `game-director` at `references/production.md` and its impact graph. A change to `topKmh` reaches jump reach, turn lead, warning and readout in that example. A change to `readoutScale` reaches only the readout. Add missing dependencies to the project's graph before relying on that result.
