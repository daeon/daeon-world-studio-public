// Node 18+, no dependencies. Analyze measured PCM or export unpitched effects.
import {readFileSync, writeFileSync, mkdirSync} from 'node:fs';
import {join} from 'node:path';
import {inspectCue, tickBank} from './sound.mjs';

function encode(pcm, rate) {
  const b = Buffer.alloc(44 + 2 * pcm.length);
  b.write('RIFF'); b.writeUInt32LE(b.length - 8, 4); b.write('WAVEfmt ', 8);
  b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22);
  b.writeUInt32LE(rate, 24); b.writeUInt32LE(rate * 2, 28);
  b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34);
  b.write('data', 36); b.writeUInt32LE(b.length - 44, 40);
  pcm.forEach((x, i) => b.writeInt16LE(Math.round(x * 32768), 44 + 2 * i));
  return b;
}

function decode(b) {
  if (b.toString('ascii', 0, 4) !== 'RIFF' || b.toString('ascii', 8, 12) !== 'WAVE' ||
      b.readUInt32LE(4) + 8 !== b.length) throw Error('invalid RIFF/WAVE');
  let fmt, data;
  for (let p = 12; p + 8 <= b.length;) {
    const name = b.toString('ascii', p, p + 4), n = b.readUInt32LE(p + 4);
    if (p + 8 + n > b.length) throw Error('truncated chunk');
    if (name === 'fmt ') fmt = b.subarray(p + 8, p + 8 + n);
    if (name === 'data') data = b.subarray(p + 8, p + 8 + n);
    p += 8 + n + (n & 1);
  }
  if (!data || !fmt || fmt.length < 16 || fmt.readUInt16LE() !== 1 || fmt.readUInt16LE(14) !== 16)
    throw Error('use a 16-bit integer PCM WAVE file');
  const count = fmt.readUInt16LE(2), size = count * 2;
  if (!count || count > 32 || fmt.readUInt16LE(12) !== size || data.length % size)
    throw Error('invalid PCM layout');
  const length = data.length / size;
  return {sampleRate: fmt.readUInt32LE(4), numberOfChannels: count, length,
    getChannelData: c => Float32Array.from({length}, (_, i) => data.readInt16LE(i * size + c * 2) / 32768)};
}

const [cmd, config, target] = process.argv.slice(2);
const usage = 'node scripts/audio.mjs bank recipe.json NEW_FOLDER | inspect cue.json decoded.wav';
try {
  if (!target || !['bank', 'inspect'].includes(cmd)) throw Error(usage);
  const spec = JSON.parse(readFileSync(config, 'utf8'));
  if (cmd === 'bank') {
    const bank = tickBank(spec);
    mkdirSync(target);
    const files = bank.map((pcm, i) => {
      const file = 'tick-' + i + '.wav';
      writeFileSync(join(target, file), encode(pcm, spec.sampleRate), {flag: 'wx'});
      return file;
    });
    const manifest = {recipe: spec, version: 1, files, listening: 'pending'};
    writeFileSync(join(target, 'bank.json'), JSON.stringify(manifest, null, 2), {flag: 'wx'});
    console.log(JSON.stringify(manifest));
  } else {
    console.log(JSON.stringify(inspectCue(spec, decode(readFileSync(target))), null, 2));
  }
} catch (err) { console.error(err.message); process.exitCode = 1; }
