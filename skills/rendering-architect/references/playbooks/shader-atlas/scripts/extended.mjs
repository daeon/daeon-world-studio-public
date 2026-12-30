import { createHash } from 'node:crypto'
import { existsSync, mkdirSync, readdirSync, readFileSync as read, writeFileSync as write } from 'node:fs'
import { resolve } from 'node:path'
import { gunzipSync } from 'node:zlib'

const assetsDir = new URL('../assets/', import.meta.url)
const readAsset = k => read(new URL(k, assetsDir), 'utf8')
const sha256 = bytes => createHash('sha256').update(bytes).digest('hex')

const rawArgs = process.argv.slice(2)
let packRoot = process.env.SHADER_ATLAS_PACK || null
const positional = []
for (let i = 0; i < rawArgs.length; i++) {
  if (rawArgs[i] === '--pack') {
    packRoot = rawArgs[++i]
    if (!packRoot) {
      console.error('Missing directory argument after --pack')
      process.exit(2)
    }
  } else {
    positional.push(rawArgs[i])
  }
}

function locateSourceChunks() {
  const localChunks = readdirSync(assetsDir).filter(k => /^source-\d+\.txt$/.test(k)).sort()
  if (localChunks.length) {
    return {
      sourceDir: assetsDir,
      chunks: localChunks.map(name => ({ name, bytes: read(new URL(name, assetsDir)) })),
    }
  }
  const pinnedPath = new URL('companion-pack.json', assetsDir)
  const pinned = existsSync(pinnedPath) ? JSON.parse(read(pinnedPath, 'utf8')) : null
  if (!packRoot) {
    const version = pinned?.version || '5.0.0'
    console.error(
      `Shader Atlas full 1,000-study GLSL snapshot is not installed in this core profile (v${version}).\n` +
      `Core search, picks, 50 local kernels and emit remain available offline via: node scripts/atlas.mjs check\n` +
      `Full upstream sources are not bundled in the public core. A separately obtained and rights-cleared matching pack may be supplied via --pack or SHADER_ATLAS_PACK.`
    )
    process.exit(2)
  }
  const base = resolve(packRoot)
  const candidateDirs = [
    resolve(base, 'skills/rendering-architect/references/playbooks/shader-atlas/assets'),
    base,
  ]
  const foundDir = candidateDirs.find(d => existsSync(d) && readdirSync(d).some(k => /^source-\d+\.txt$/.test(k)))
  if (!foundDir) {
    console.error(`Companion pack at ${base} does not contain Shader Atlas source-*.txt chunks.`)
    process.exit(2)
  }
  const names = readdirSync(foundDir).filter(k => /^source-\d+\.txt$/.test(k)).sort()
  const chunks = names.map(name => ({ name, bytes: read(resolve(foundDir, name)) }))
  if (pinned?.shader_atlas_sources) {
    const expectedNames = Object.keys(pinned.shader_atlas_sources).sort()
    if (JSON.stringify(names) !== JSON.stringify(expectedNames)) {
      console.error(`Companion pack chunk mismatch: expected ${expectedNames.join(', ')}, found ${names.join(', ')}`)
      process.exit(2)
    }
    for (const chunk of chunks) {
      const expectedSha = pinned.shader_atlas_sources[chunk.name].sha256
      const actualSha = sha256(chunk.bytes)
      if (actualSha !== expectedSha) {
        console.error(`Companion pack SHA-256 mismatch for ${chunk.name}: expected ${expectedSha}, got ${actualSha}`)
        process.exit(2)
      }
    }
  }
  return { sourceDir: foundDir, chunks }
}

const { chunks } = locateSourceChunks()
const zip = chunks.map(c => c.bytes.toString('utf8')).join('')
const { files, revision } = JSON.parse(gunzipSync(Buffer.from(zip, 'base64')))
const rows = JSON.parse(readAsset('index.json'))
if (
  rows.length !== 1000 ||
  rows.some(r => !files[r[2]]?.startsWith('#version')) ||
  Object.keys(files).filter(k => k.endsWith('.glsl')).length !== 1123
) {
  throw Error('Incomplete bundle')
}

const [action, arg] = positional
if (action === 'gallery') {
  write(
    arg,
    readAsset('extended.html')
      .replace('/*ROWS*/', () => JSON.stringify(rows).replaceAll('<', '\\u003c'))
      .replace('PACKED', zip),
    { flag: 'wx' }
  )
} else if (action === 'source') {
  const k = arg.endsWith('.glsl') ? arg : arg + '.glsl'
  if (!files[k]) throw Error('Unknown ID')
  process.stdout.write(files[k])
} else if (action === 'extract') {
  mkdirSync(arg)
  for (const [p, src] of Object.entries(files)) {
    if (p.startsWith('/') || p.includes('..') || p.includes('\\')) throw Error('Invalid path')
    mkdirSync(arg + '/' + p.split('/').slice(0, -1).join('/'), { recursive: true })
    write(arg + '/' + p, src, { flag: 'wx' })
  }
  write(arg + '/revision.txt', revision)
} else if (action === 'check') {
  console.log('1000 studies · 1123 GLSL files · ' + revision)
} else {
  throw Error('check | gallery new.html | source ID | extract NEW_DIRECTORY [--pack DIR]')
}
