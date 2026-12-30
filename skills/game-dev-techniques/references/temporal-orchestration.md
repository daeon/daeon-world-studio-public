# Temporal Orchestration

Speed, replay or a pause changes unrelated world processes. Frame pacing alone belongs to Performance Director.

## First comparison

Use [speed and time](speed-and-time.md) to distinguish travel, simulation rate, playback and readout. Replay identical ticked inputs at 30, 60 and 120 Hz display cadence while keeping the host step fixed.

## Choose the representation

Map wall time to simulation ticks, presentation interpolation and audio scheduling explicitly. Keep weather and walkers on world time unless the whole world advances. Clear interpolation and pending playback on discontinuities.

## Evidence for keeping the change

Compare checkpoint hashes for equivalent inputs and absolute event times for different travel speeds. Include seek, duplicate draws and resume. Reject a matching endpoint with an earlier mismatch.

Simulation Lab pairs this decision with **The Time Machine**. A synthetic pass checks the instrument. Repeat the comparison on the target build before accepting the effect.
