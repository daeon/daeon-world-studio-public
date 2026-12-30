#!/usr/bin/env node
/**
 * Generic, self-contained Node 22+ timing/control probe fixture for Daeon World Studio.
 * Demonstrates the positive and negative control contract without any private game repo.
 *
 * Usage: node probe_fixture.mjs /path/to/build-dir [--delay-ms 150]
 * Expects build-dir/config.json with {"windowMs": number, "speedScale": number, "boost": number}
 * (falls back to a deterministic default config when invoked with --demo).
 *
 * Exit 0 = all checks pass, 1 = checks fail, 2 = unavailable/invalid input.
 */
import { createHash, randomUUID } from 'node:crypto'
import { existsSync, readFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const args = process.argv.slice(2)
const run_id = randomUUID()
const sha = bytes => createHash('sha256').update(bytes).digest('hex')
const harness_sha256 = sha(readFileSync(fileURLToPath(import.meta.url)))
const round = x => Math.round(x * 1000) / 1000

function loadConfig(dir) {
  const cfgPath = join(dir, 'config.json')
  if (!existsSync(cfgPath)) throw Error('Missing config.json in staged build directory')
  const raw = readFileSync(cfgPath)
  const cfg = JSON.parse(raw.toString('utf8'))
  for (const key of ['windowMs', 'speedScale', 'boost']) {
    if (typeof cfg[key] !== 'number' || !Number.isFinite(cfg[key]) || cfg[key] <= 0) {
      throw Error(`Invalid numeric field: ${key}`)
    }
  }
  return { cfg, source_sha256: sha(raw) }
}

function simulateRoute(cfg, seed, delayMs) {
  let state = (seed * 2654435761) >>> 0
  const nextRand = () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0
    return state / 4294967296
  }
  let speed = 10 * cfg.speedScale
  const checkpoints = 12
  let cleared = 0
  let missed = 0
  let recovered = 0
  let minWindowMs = Infinity
  const branchTrace = []

  for (let i = 0; i < checkpoints; i++) {
    const jitter = 0.85 + 0.3 * nextRand()
    const effectiveWindowMs = Math.max(120, (cfg.windowMs / (1 + i * 0.04 * cfg.boost)) * jitter)
    minWindowMs = Math.min(minWindowMs, effectiveWindowMs)
    const branch = jitter > 1.0 ? 'ridge' : 'valley'
    branchTrace.push(`${i}:${branch}`)
    if (delayMs <= effectiveWindowMs) {
      cleared++
      speed += 1.2 * cfg.boost
    } else {
      missed++
      recovered++
      speed = Math.max(10 * cfg.speedScale, speed * 0.85)
    }
  }
  return {
    seed,
    cleared,
    missed,
    recovered,
    peakSpeed: round(speed),
    minWindowMs: round(minWindowMs),
    routeHash: sha(JSON.stringify(branchTrace)),
  }
}

try {
  let dir = null
  let delayMs = 150
  let demo = false
  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--demo') demo = true
    else if (args[i] === '--delay-ms') {
      delayMs = Number(args[++i])
      if (!Number.isFinite(delayMs) || delayMs < 0) throw Error('Invalid --delay-ms')
    } else if (!dir) {
      dir = resolve(args[i])
    } else {
      throw Error('Unexpected argument: ' + args[i])
    }
  }

  const loaded = demo
    ? { cfg: { windowMs: 420, speedScale: 1.0, boost: 0.18 }, source_sha256: sha('demo') }
    : loadConfig(dir)

  const seeds = [27, 89, 7433]
  const trials = seeds.map(seed => simulateRoute(loaded.cfg, seed, delayMs))
  const omission = simulateRoute(loaded.cfg, seeds[0], Infinity)

  const minWindowMs = Math.min(...trials.map(t => t.minWindowMs))
  const checks = {
    distinctRoutes: new Set(trials.map(t => t.routeHash)).size === seeds.length,
    allCleared: trials.every(t => t.cleared === 12 && t.missed === 0),
    speedProgression: trials.every(t => t.peakSpeed > 10 * loaded.cfg.speedScale),
    noFreePassOnOmission: omission.cleared === 0 && omission.missed === 12 && omission.recovered === 12,
  }
  const pass = Object.values(checks).every(Boolean)
  const output = {
    fixture: 'generic-traversal-probe',
    level: 'fixture',
    status: pass ? 'pass' : 'fail',
    run_id,
    source_sha256: loaded.source_sha256,
    harness_sha256,
    node: process.version,
    metrics: {
      delayMs,
      minWindowMs,
      cleared: trials.reduce((acc, t) => acc + t.cleared, 0),
      possible: seeds.length * 12,
      noInputClears: omission.cleared,
    },
    trials,
    omission,
    checks,
    limits: [
      'Synthetic open fixture for playtest contract verification. Not rendered frames, hardware input, or human judgment.',
    ],
  }
  console.log(JSON.stringify(output))
  process.exitCode = pass ? 0 : 1
} catch (error) {
  console.log(JSON.stringify({
    fixture: 'generic-traversal-probe',
    level: 'fixture',
    status: 'unavailable',
    run_id,
    harness_sha256,
    error: String(error.message).slice(0, 500),
  }))
  process.exitCode = 2
}
