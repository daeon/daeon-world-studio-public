export type Seed = number;

export function hashSeed(...values: number[]): Seed {
  let hash = 0x9e3779b9;

  for (const value of values) {
    const integer = Number.isFinite(value) ? Math.trunc(value) : 0;
    hash ^= integer;
    hash = Math.imul(hash, 0x85ebca6b);
    hash ^= hash >>> 13;
    hash = Math.imul(hash, 0xc2b2ae35);
    hash ^= hash >>> 16;
  }

  return hash >>> 0;
}

export function hash01(...values: number[]): number {
  return hashSeed(...values) / 0x100000000;
}

export function mulberry32(seed: Seed): () => number {
  let state = seed >>> 0;

  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let result = state;
    result = Math.imul(result ^ (result >>> 15), result | 1);
    result ^= result + Math.imul(result ^ (result >>> 7), result | 61);
    return ((result ^ (result >>> 14)) >>> 0) / 0x100000000;
  };
}

export function deriveSeed(
  sceneSeed: number,
  strokeId: number,
  instanceId: number,
): Seed {
  return hashSeed(sceneSeed, strokeId, instanceId);
}

export function randomRange(
  random: () => number,
  minimum: number,
  maximum: number,
): number {
  return minimum + (maximum - minimum) * random();
}

export function randomSigned(random: () => number): number {
  return randomRange(random, -1, 1);
}
