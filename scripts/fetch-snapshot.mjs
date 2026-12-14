#!/usr/bin/env node
/**
 * Download a fresh raw snapshot from deadlock-api.com for scripts/make-fixtures.mjs.
 *
 *   node scripts/fetch-snapshot.mjs <snapshot-dir> [--player <account id>]
 *   e.g. npm run fixtures:refresh            (snapshot + regenerate src/api/fixtures)
 *
 * Queries mirror what src/api/index.ts sends (stats window from statsWindow() in src/utils/patch.ts).
 * Without --player the existing player-*.json files are kept (they are anonymized later anyway).
 * The snapshot holds real player names: design/data/ is git-ignored, keep it that way.
 * Needs Node >= 22.18 (imports the TS patch helpers directly).
 */
import { existsSync, mkdirSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { isoDateToUnix, sortPatches, statsWindow } from '../src/utils/patch.ts'
import { FIXTURE_HEROES } from './fixture-heroes.mjs'

const API = 'https://api.deadlock-api.com'
const ROUTE_FLOOR = 1000 // ROUTE_BASELINE_MIN_MATCHES in src/api/index.ts
const BUILDS_LIMIT = 10
const RECENT_BUILDS_FETCH = 50 // RECENT_BUILDS_FETCH in src/api/index.ts
const REGIONS = { eu: 'Europe', namerica: 'NAmerica', samerica: 'SAmerica', asia: 'Asia', oceania: 'Oceania' }
const PAUSE_MS = 300
const RETRIES = 3

const args = process.argv.slice(2)
const dir = args[0]
const playerIdx = args.indexOf('--player')
const playerId = playerIdx >= 0 ? Number(args[playerIdx + 1]) : null
if (!dir || (playerIdx >= 0 && !(Number.isInteger(playerId) && playerId > 0))) {
  console.error('usage: node scripts/fetch-snapshot.mjs <snapshot-dir> [--player <account id>]')
  process.exit(1)
}
mkdirSync(dir, { recursive: true })

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

async function get(path, query = {}) {
  const qs = new URLSearchParams(Object.entries(query).map(([k, v]) => [k, String(v)])).toString()
  const url = `${API}${path}${qs ? `?${qs}` : ''}`
  for (let attempt = 1; ; attempt++) {
    const res = await fetch(url, { headers: { accept: 'application/json' }, signal: AbortSignal.timeout(60_000) })
    if (res.ok) return res.json()
    const retryable = [429, 503, 504].includes(res.status)
    if (!retryable || attempt >= RETRIES) throw new Error(`${res.status} ${url}`)
    const wait = Number(res.headers.get('retry-after')) || 2 ** attempt
    console.error(`  ${res.status}, retrying in ${wait}s`)
    await sleep(wait * 1000)
  }
}

async function save(name, path, query) {
  const data = await get(path, query)
  writeFileSync(join(dir, name), JSON.stringify(data))
  console.error(`${name}`)
  await sleep(PAUSE_MS)
  return data
}

const patches = await save('patches.json', '/v2/patches')
const sorted = sortPatches(patches)
if (sorted.length === 0) throw new Error('No dated patch found')
const window = statsWindow(sorted)
const since = window.fromPatch ? { min_unix_timestamp: isoDateToUnix(window.since) } : {}
console.error(`latest update ${sorted[0].date}, stats since ${window.since}${window.fromPatch ? ' (patch)' : ' (API default 30 days)'}`)

await save('heroes.json', '/v1/assets/heroes')
await save('items.json', '/v1/assets/items')
await save('ranks.json', '/v1/assets/ranks')
await save('hero-stats.json', '/v1/analytics/hero-stats', since)
await save('hero-counter-stats.json', '/v1/analytics/hero-counter-stats', since)
await save('hero-synergy-stats.json', '/v1/analytics/hero-synergy-stats', since)

for (const [prefix, heroId] of FIXTURE_HEROES) {
  await save(`${prefix}-item-stats.json`, '/v1/analytics/item-stats', { ...since, hero_id: heroId })
  await save(`${prefix}-ability-order.json`, '/v1/analytics/ability-order-stats', { ...since, min_matches: ROUTE_FLOOR, hero_id: heroId })
  await save(`${prefix}-builds.json`, '/v1/builds', { hero_id: heroId, sort_by: 'favorites', only_latest: true, limit: BUILDS_LIMIT })
  // Same query as getHeroPage()'s "Recently updated" list (filtered and ranked in the app).
  await save(`${prefix}-builds-recent.json`, '/v1/builds', {
    hero_id: heroId,
    sort_by: 'updated_at',
    only_latest: true,
    limit: RECENT_BUILDS_FETCH,
    min_unix_timestamp: isoDateToUnix(window.since),
  })
}

for (const [file, region] of Object.entries(REGIONS)) {
  await save(`leaderboard-${file}.json`, `/v1/leaderboard/${region}`)
}

if (playerId) {
  await save('player-match-history.json', `/v1/players/${playerId}/match-history`)
  await save('player-hero-stats.json', '/v1/players/hero-stats', { account_ids: playerId })
  await save('player-rank.json', `/v1/players/${playerId}/rank`)
  await save('player-mate-stats.json', `/v1/players/${playerId}/mate-stats`, { min_matches_played: 10 })
} else if (!existsSync(join(dir, 'player-match-history.json'))) {
  console.error('No player snapshot yet: run again with --player <account id> before make-fixtures.')
  process.exit(1)
} else {
  console.error('player-*.json kept from the previous snapshot (pass --player <id> to refresh)')
}
