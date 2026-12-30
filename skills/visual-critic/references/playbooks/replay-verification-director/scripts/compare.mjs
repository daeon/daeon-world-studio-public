// Exit 0 means matching hosts and metrics, 1 means changed, 2 means incomparable.
import {readFileSync} from 'node:fs'
import {compare, metricChanges, validateReplay} from './simulation-lab.mjs'

function index(file) {
  const rows = JSON.parse(readFileSync(file, 'utf8'))
  if (!Array.isArray(rows) || !rows.length) throw Error('no replay cases')
  const index = new Map(), runs = new Set()
  for (const row of rows) {
    validateReplay(row)
    if (runs.has(row.run_id)) throw Error('duplicate run ID')
    runs.add(row.run_id)
    const key = row.input_sha256
    if (index.has(key)) throw Error('duplicate replay case ' + key)
    index.set(key, row)
  }
  return index
}
try {
  const args = process.argv.slice(2)
  if (args.length !== 2) throw Error('expected two replay files')
  const [base, current] = args.map(index)
  if (base.size !== current.size) throw Error('different case counts')
  const changes = []
  for (const [key, row] of current) {
    const prior = base.get(key)
    if (!prior) throw Error('unmatched case ' + key)
    const first = compare(prior, row)
    const metrics = metricChanges(prior, row)
    if (first !== null || metrics.length) changes.push({key, c:row.c, hz:row.hz, firstHostCheckpoint:first, metrics})
  }
  for (const entry of changes.slice(0, 10)) console.log(JSON.stringify(entry))
  console.log(changes.length, 'of', base.size, 'changed')
  if (changes.length) process.exitCode = 1
} catch (error) {
  console.error('Invalid replay:', error.message)
  process.exitCode = 2
}
