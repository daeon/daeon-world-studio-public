// Host-owned Web Audio. No context creation, destination connection, timers or downloads.
function check(ok, reason) { if (!ok) throw new RangeError(reason); }
function mixer(ctx, bus) {
  check(bus && bus.context === ctx && bus !== ctx.destination, 'supply the host category bus');
}
function tag(id) {
  check(typeof id === 'string' && id.trim(), 'require a stable string ID');
  let hash = 2166136261;
  for (let i = 0; i < id.length; i++) hash = Math.imul(hash ^ id.charCodeAt(i), 16777619);
  return hash >>> 0;
}

// A short dry, unpitched mechanical tick. Every variant shares its initial transient.
export function tickBank({ id, sampleRate, seed, peak, count, durationMs, attackMs }) {
  tag(id);
  check(Number.isInteger(sampleRate) && sampleRate >= 8000 && sampleRate <= 96000, 'sampleRate');
  check(Number.isInteger(count) && count > 0 && count <= 32, 'count');
  check(Number.isInteger(seed) && seed >= 0 && seed <= 0xffffffff, 'uint32 seed');
  check(Number.isFinite(peak) && peak > 0 && peak <= 1, 'peak');
  check(Number.isFinite(durationMs) && durationMs >= 8 && durationMs <= 250 &&
    Number.isFinite(attackMs) && attackMs >= 1 && attackMs <= durationMs / 3, 'envelope');
  const size = Math.round(sampleRate * durationMs / 1000);
  const attack = Math.round(sampleRate * attackMs / 1000);
  return Array.from({length: count}, (_, index) => {
    const pcm = new Float32Array(size);
    let state = (tag(id) ^ seed) >>> 0;
    for (let i = 0; i < size; i++) {
      if (i === attack) state ^= Math.imul(index + 1, 0x9e3779b1);
      state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
      const shape = i < attack ? i / attack : ((size - 1 - i) / (size - 1 - attack)) ** 4;
      pcm[i] = Math.round((state / 2147483648 - 1) * peak * shape * 32767) / 32768;
    }
    return pcm;
  });
}

export function effectPlayer(ctx, bus, buffers, maxVoices = 6) {
  mixer(ctx, bus);
  check(Array.isArray(buffers) && buffers.length && buffers.every(b => b?.length > 0), 'empty bank');
  check(Number.isInteger(maxVoices) && maxVoices > 0, 'maxVoices');
  const active = new Set();
  let enabled = true;
  function release(source) { active.delete(source); source.disconnect(); }
  function reset() {
    for (const s of active) { s.onended = null; s.stop(); release(s); }
  }
  return {
    play(eventId, at = ctx.currentTime) {
      if (!enabled || ctx.state !== 'running' || active.size >= maxVoices) return null;
      check(Number.isFinite(at) && at >= 0, 'effect start time');
      const index = tag(eventId) % buffers.length;
      const source = ctx.createBufferSource();
      source.buffer = buffers[index];
      source.connect(bus);
      source.onended = () => release(source);
      source.start(Math.max(ctx.currentTime, at));
      active.add(source);
      return index;
    },
    enable(value) { enabled = Boolean(value); if (!enabled) reset(); },
    reset
  };
}

// Markers refer to frames in a measured decode. An exit marks the start of a fade.
export function inspectCue(meta, buffer) {
  const {id, sampleRate, frames, loopStart, loopEnd, exits, bpm, beatsPerBar, key} = meta;
  tag(id);
  check(Number.isInteger(sampleRate) && sampleRate > 0 && Number.isSafeInteger(frames) && frames > 0, 'source size');
  check(Number.isFinite(bpm) && bpm > 0 && Number.isInteger(beatsPerBar) && beatsPerBar > 0 &&
    typeof key === 'string' && key.trim(), 'supply tempo, beatsPerBar and key (or unpitched)');
  check(Number.isSafeInteger(loopStart) && Number.isSafeInteger(loopEnd) && loopStart >= 0 &&
    loopEnd <= frames && loopEnd - loopStart > 1, 'loop bounds');
  check(Array.isArray(exits) && exits.length && exits.every((x, i) => Number.isSafeInteger(x) &&
    x >= loopStart && x < loopEnd && (!i || x > exits[i-1])), 'exits must increase inside loop');
  const ratio = buffer.sampleRate / sampleRate;
  check(Number.isFinite(ratio) && ratio > 0 && Number.isInteger(buffer.length) &&
    Math.abs(buffer.length - frames * ratio) <= 1 && Number.isInteger(buffer.numberOfChannels) &&
    buffer.numberOfChannels > 0, 'decode duration differs from measured cue');
  const scaled = x => Math.round(x * ratio);
  const start = scaled(loopStart), end = Math.min(scaled(loopEnd), buffer.length);
  const stops = exits.map(scaled);
  check(end - start > 1 && stops.every((s, i) => s < end && (!i || s > stops[i - 1])), 'collapsed decoded markers');
  let seamJump = 0, peak = 0;
  const exitLevels = stops.map(() => 0);
  for (let c = 0; c < buffer.numberOfChannels; c++) {
    const pcm = buffer.getChannelData(c);
    check(pcm.length === buffer.length, 'bad channel length');
    for (let i = start; i < end; i++) peak = Math.max(peak, Math.abs(pcm[i]));
    check(Number.isFinite(peak), 'non-finite audio in loop');
    seamJump = Math.max(seamJump, Math.abs(pcm[start] - pcm[end-1]));
    stops.forEach((x, i) => { exitLevels[i] = Math.max(exitLevels[i], Math.abs(pcm[x])); });
  }
  const bars = (end - start) / buffer.sampleRate * bpm / (60 * beatsPerBar);
  const warnings = [];
  if (seamJump > 0.03) warnings.push('inspect loop discontinuity');
  if (peak >= 1) warnings.push('inspect full-scale samples');
  if (peak === 0) warnings.push('silent loop');
  if (Math.abs(bars - Math.round(bars)) > 0.002) warnings.push('check intended partial bar or tempo drift');
  return {id, rate: buffer.sampleRate, start, end, exits: stops, peak, seamJump, exitLevels, bars,
    warnings, listening: 'pending'};
}

function levelAt({from, to, start, end}, now) {
  const fraction = Math.max(0, Math.min(1, (now - start) / (end - start)));
  return from + (to - from) * fraction;
}

// Call tick() on host updates. Fades run on the audio clock even when frames stall.
// Stop sources only after gain reaches zero so a new request can reverse a pending exit.
export function scorePlayer(ctx, bus, cues, fade = 0.04) {
  mixer(ctx, bus);
  check(Number.isFinite(fade) && fade >= 0.005 && fade <= 2, 'fade seconds');
  const catalog = new Map(), active = new Map();
  for (const {meta, buffer} of cues) {
    const r = inspectCue(meta, buffer);
    check(!catalog.has(r.id), 'duplicate cue ID');
    check(r.end - r.exits[r.exits.length - 1] >= fade * r.rate, 'exit fade crosses loop boundary');
    catalog.set(r.id, {buffer, offset: r.start / r.rate, length: (r.end - r.start) / r.rate,
      exits: r.exits.map(x => (x - r.start) / r.rate), report: r});
  }
  let desired = null, disposed = false;
  function remove(id, lane) {
    lane.source.stop(); lane.source.disconnect(); lane.gain.disconnect();
    active.delete(id);
  }
  function tick() {
    for (const [id, lane] of active) {
      if (!lane.to && lane.end <= ctx.currentTime) remove(id, lane);
    }
  }
  function request(id, immediate = false) {
    check(!disposed && (id === null || catalog.has(id)), 'unknown or disposed cue');
    tick();
    if (desired === id && !immediate) return;
    desired = id;
    const now = ctx.currentTime;
    let when = now;
    // Supersede an unstarted cue, including a return to silence before the exit.
    for (const [key, lane] of active) {
      if (lane.began > now) remove(key, lane);
    }
    for (const lane of active.values()) {
      const held = levelAt(lane, now);
      if (immediate || held < 1 || lane.id === id) continue;
      const {length, exits} = catalog.get(lane.id);
      const phase = (now - lane.began) % length;
      const exit = exits.find(t => t >= phase) ?? length + exits[0];
      when = (now - phase) + exit;
    }
    if (id !== null && !active.has(id)) {
      const cue = catalog.get(id);
      const source = ctx.createBufferSource(), gain = ctx.createGain();
      gain.gain.value = 0;
      source.buffer = cue.buffer;
      source.loop = true;
      source.loopStart = cue.offset;
      source.loopEnd = cue.offset + cue.length;
      source.connect(gain); gain.connect(bus);
      source.start(when, cue.offset);
      active.set(id, {id, source, gain, began: when, from: 0, to: 0, start: when, end: when + fade});
    }
    for (const lane of active.values()) {
      const from = levelAt(lane, now), to = Number(lane.id === id);
      const p = lane.gain.gain;
      if (p.cancelAndHoldAtTime) p.cancelAndHoldAtTime(now);
      else p.cancelScheduledValues(now);
      p.setValueAtTime(from, now);
      if (when > now) p.setValueAtTime(from, when);
      p.linearRampToValueAtTime(to, when + fade);
      Object.assign(lane, {from, to, start: when, end: when + fade});
    }
    return when;
  }
  return {
    request, tick,
    reports: [...catalog.values()].map(c => c.report),
    interrupt() { return request(null, true); },
    dispose() { disposed = true; for (const [id, lane] of active) remove(id, lane); }
  };
}
