// Browser-only numeric test with DC levels and a mechanical click. Never play the DC buffers.
import {effectPlayer, scorePlayer, tickBank} from './sound.mjs';

export async function offlineProbe() {
  const rate = 48000, ctx = new OfflineAudioContext(1, rate * 2, rate);
  const master = ctx.createGain(), effects = ctx.createGain(), music = ctx.createGain();
  effects.connect(master);
  music.connect(master);
  master.connect(ctx.destination);
  const samples = tickBank({id:'bam.streak', sampleRate:rate, seed:472, peak:0.17,
    count:4, durationMs:42, attackMs:2});
  const fx = effectPlayer(ctx, effects, samples.map(pcm => {
    const b = ctx.createBuffer(1, pcm.length, rate);
    b.copyToChannel(pcm, 0);
    return b;
  }));
  function fixture(id, value) {
    const buffer = ctx.createBuffer(1, rate, rate);
    buffer.getChannelData(0).fill(value);
    return {meta:{id, frames:rate, sampleRate:rate, loopStart:0, loopEnd:rate,
      exits:[12000,36000], bpm:240, beatsPerBar:4, key:'unpitched'}, buffer};
  }
  const player = scorePlayer(ctx, music, [fixture('a',0.1), fixture('b',0.2)], 0.1);
  player.request('a');
  const selection = [];
  ctx.onstatechange = () => {
    if (ctx.state === 'running' && !selection.length) {
      for (const t of [1.25,1.5,1.75]) selection.push(fx.play('same',t));
    }
  };
  async function at(t, action) {
    await ctx.suspend(t);
    action();
    await ctx.resume();
  }
  const steps = [at(.14, () => player.request('b')), at(.18, () => player.request('a')),
    at(.32, () => player.request('b')), at(.8, () => player.request('a')),
    at(1, () => player.interrupt()), at(1.15, () => player.tick())];
  master.gain.setValueAtTime(0, 1.5);
  master.gain.setValueAtTime(1, 1.7);
  const wave = (await ctx.startRendering()).getChannelData(0);
  await Promise.all(steps);
  const grab = t => wave.slice(t * rate, t * rate + 2200);
  let peakStep = 0;
  for (let i = 1; i < 1.14 * rate; i++) peakStep = Math.max(peakStep, Math.abs(wave[i] - wave[i-1]));
  const first = grab(1.25), repeat = grab(1.75);
  const result = {selection, peakStep, steady:wave[14400], mid:wave[38400], silent:wave[54000],
    peak:Math.max(...first), mute:Math.max(...grab(1.5).map(Math.abs)),
    equal:first.every((s,i) => s === repeat[i])};
  if (selection.length !== 3 || new Set(selection).size !== 1 || !result.equal ||
      result.peak <= 0.01 || result.mute !== 0 || result.silent !== 0 ||
      Math.abs(result.steady - 0.1) > 0.001 || Math.abs(result.mid - 0.15) > 0.01 ||
      peakStep > 0.001) throw Error(JSON.stringify(result));
  return result;
}
