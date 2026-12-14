#!/usr/bin/env node
/**
 * Build compact offline fixtures from a snapshot of raw deadlock-api responses.
 *
 *   node scripts/make-fixtures.mjs <snapshot-dir> <out-dir>
 *   e.g. node scripts/make-fixtures.mjs design/data src/api/fixtures
 *
 * Output stays RAW-shaped (trimmed), so src/api's real mappers run on it.
 * Player names are never written: the player is "[PLAYER NAME]", teammates have no profile,
 * leaderboard names are "Player N", and account ids are replaced by fake ones.
 * Needs Node >= 22.18 (imports the TS trim helpers directly).
 */
import { mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { trimHeroes, trimItems, trimRanks } from '../src/api/trim.ts'
import { FIXTURE_HEROES as HEROES } from './fixture-heroes.mjs'

const [dataDir, outDir] = process.argv.slice(2)
if (!dataDir || !outDir) {
  console.error('usage: node scripts/make-fixtures.mjs <snapshot-dir> <out-dir>')
  process.exit(1)
}

const LEADERBOARD_FILES = { Europe: 'eu', NAmerica: 'namerica', SAmerica: 'samerica', Asia: 'asia', Oceania: 'oceania' }
const LEADERBOARD_SHOWN = 100
const PAIR_FLOOR = 5000 // keep some rows under MIN_PAIR_MATCHES so the mapper filter is exercised
const ROUTE_FLOOR = 1000
const FAKE_PLAYER_ID = 1000001
const FAKE_MATE_BASE = 900000000
const MATCHES = 50
const MATES = 30

const read = (name) => JSON.parse(readFileSync(join(dataDir, name), 'utf8'))
const pick = (obj, keys) => Object.fromEntries(keys.map((k) => [k, obj[k]]))
mkdirSync(outDir, { recursive: true })
const write = (name, data) => writeFileSync(join(outDir, name), JSON.stringify(data))

write('heroes.json', trimHeroes(read('heroes.json')))
write('items.json', trimItems(read('items.json')))
write('ranks.json', trimRanks(read('ranks.json')))
write('patches.json', read('patches.json').map((p) => pick(p, ['title', 'pub_date', 'link', 'source'])))

const heroStatKeys = ['hero_id', 'wins', 'losses', 'matches', 'total_kills', 'total_deaths', 'total_assists', 'total_net_worth']
write('hero-stats.json', read('hero-stats.json').map((r) => pick(r, heroStatKeys)))

const perHero = (suffix, fn) =>
  Object.fromEntries(HEROES.map(([prefix, id]) => [id, fn(read(`${prefix}-${suffix}.json`))]))

write('item-stats.json', perHero('item-stats', (rows) =>
  rows.map((r) => pick(r, ['item_id', 'wins', 'losses', 'matches', 'avg_buy_time_s']))))
write('ability-order.json', perHero('ability-order', (rows) => rows
  .filter((r) => r.matches >= ROUTE_FLOOR)
  .map((r) => ({ abilities: r.abilities.slice(0, 16), wins: r.wins, losses: r.losses, matches: r.matches }))))
write('counters.json', read('hero-counter-stats.json')
  .filter((r) => r.matches_played >= PAIR_FLOOR)
  .map((r) => pick(r, ['hero_id', 'enemy_hero_id', 'wins', 'matches_played'])))
write('synergies.json', read('hero-synergy-stats.json')
  .filter((r) => r.matches_played >= PAIR_FLOOR)
  .map((r) => pick(r, ['hero_id1', 'hero_id2', 'wins', 'matches_played'])))

const trimBuilds = (rows) => rows.map((b) => ({
  hero_build: {
    ...pick(b.hero_build, ['hero_id', 'hero_build_id', 'last_updated_timestamp', 'name', 'description', 'version']),
    details: {
      mod_categories: (b.hero_build.details?.mod_categories ?? []).map((c) => ({
        name: c.name,
        description: c.description,
        mods: (c.mods ?? []).map((m) => ({ ability_id: m.ability_id })),
      })),
    },
  },
  num_favorites: b.num_favorites,
  num_weekly_favorites: b.num_weekly_favorites,
}))
write('builds.json', perHero('builds', trimBuilds))
write('builds-recent.json', perHero('builds-recent', trimBuilds))

write('leaderboard.json', Object.fromEntries(Object.entries(LEADERBOARD_FILES).map(([region, file]) => [
  region,
  {
    entries: read(`leaderboard-${file}.json`).entries.slice(0, LEADERBOARD_SHOWN).map((e) => ({
      account_name: `Player ${e.rank}`,
      rank: e.rank,
      top_hero_ids: e.top_hero_ids,
    })),
  },
])))

const matchKeys = ['match_id', 'hero_id', 'hero_level', 'start_time', 'player_team', 'player_kills', 'player_deaths',
  'player_assists', 'net_worth', 'last_hits', 'match_duration_s', 'match_result', 'ranked_display_badge']
const rank = read('player-rank.json')
write('player.json', {
  matchHistory: read('player-match-history.json').slice(0, MATCHES).map((m) => pick(m, matchKeys)),
  heroStats: read('player-hero-stats.json').map((r) =>
    pick(r, ['hero_id', 'matches_played', 'wins', 'kills', 'deaths', 'assists', 'last_played'])),
  rank: { badge: rank.badge },
  mates: read('player-mate-stats.json')
    .sort((a, b) => b.matches_played - a.matches_played)
    .slice(0, MATES)
    .map((m, i) => ({ mate_id: FAKE_MATE_BASE + i + 1, wins: m.wins, matches_played: m.matches_played })),
  steam: { account_id: FAKE_PLAYER_ID, personaname: '[PLAYER NAME]', avatarfull: null },
  ingest: { active: true, friend_active: true, prioritized: false },
})

let total = 0
for (const f of ['heroes', 'items', 'ranks', 'patches', 'hero-stats', 'item-stats', 'ability-order', 'counters',
  'synergies', 'builds', 'builds-recent', 'leaderboard', 'player']) {
  const size = statSync(join(outDir, `${f}.json`)).size
  total += size
  console.error(`${f}.json ${(size / 1024).toFixed(1)} KB`)
}
console.error(`total ${(total / 1024).toFixed(1)} KB`)
