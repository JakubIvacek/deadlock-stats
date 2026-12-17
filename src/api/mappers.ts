/** Pure raw -> domain mapping. No I/O, no env access: shared by live and fixture mode. */
import { CORE_ITEM_PICK, MIN_ITEM_PICK, MIN_PAIR_MATCHES, MIN_TEAMMATE_MATCHES, TIER_CUTS } from '../config'
import type {
  Ability,
  AbilityRoute,
  CommunityBuild,
  Hero,
  HeroMetaRow,
  HeroPageData,
  HeroPairStat,
  ItemStat,
  MatchQueue,
  LeaderboardEntry,
  PlayerHeroStat,
  PlayerMatch,
  PlayerSearchResult,
  Teammate,
  Tier,
} from '../types/deadlock'
import type {
  RawAbilityOrder,
  RawBuildEntry,
  RawCounterStat,
  RawHeroStat,
  RawItemStat,
  RawLeaderboard,
  RawMateStat,
  RawMatch,
  RawPlayerHeroStat,
  RawSteamProfile,
  RawSynergyStat,
} from '../types/raw'
import { rankFromBadge } from '../utils/rank'
import type { Assets } from './assets'

/** Each match has 12 hero slots (6v6). */
const HERO_SLOTS_PER_MATCH = 12
const ROUTE_STEPS = 16
const PAIRS_SHOWN = 6
const LEADERBOARD_SHOWN = 10
/** Most entries the full leaderboard page lists. */
export const LEADERBOARD_MAX = 100
const TOP_TEAMMATES = 8

const ratio = (a: number, b: number) => (b > 0 ? a / b : 0)

export function tierFor(winRate: number): Tier {
  if (winRate >= TIER_CUTS.S) return 'S'
  if (winRate >= TIER_CUTS.A) return 'A'
  if (winRate >= TIER_CUTS.B) return 'B'
  if (winRate >= TIER_CUTS.C) return 'C'
  return 'D'
}

export const totalHeroMatches = (stats: readonly RawHeroStat[]) => stats.reduce((n, s) => n + s.matches, 0)

type Metrics = Omit<HeroMetaRow, 'rank' | 'tier' | 'hero'>

function metrics(s: RawHeroStat, total: number): Metrics {
  return {
    winRate: ratio(s.wins, s.matches),
    pickRate: ratio(s.matches, total / HERO_SLOTS_PER_MATCH),
    matches: s.matches,
    kda: (s.total_kills + s.total_assists) / Math.max(1, s.total_deaths),
    avgNetWorth: ratio(s.total_net_worth, s.matches),
  }
}

/** Playable heroes with >= minMatches, sorted by win rate, ranked 1..n. */
export function buildTierList(stats: readonly RawHeroStat[], assets: Assets, minMatches: number): HeroMetaRow[] {
  const total = totalHeroMatches(stats)
  return stats
    .flatMap((s) => {
      const hero = assets.heroById.get(s.hero_id)
      return hero && s.matches >= minMatches ? [{ hero, m: metrics(s, total) }] : []
    })
    .sort((a, b) => b.m.winRate - a.m.winRate)
    .map(({ hero, m }, i) => ({ hero, rank: i + 1, tier: tierFor(m.winRate), ...m }))
}

/** Meta row for one hero (rank among the qualifying heroes; heroes below the threshold still get a row). */
export function buildHeroMeta(hero: Hero, stats: readonly RawHeroStat[], assets: Assets, minMatches: number): HeroMetaRow {
  const total = totalHeroMatches(stats)
  const own = stats.find((s) => s.hero_id === hero.id)
  const m: Metrics = own
    ? metrics(own, total)
    : { winRate: 0, pickRate: 0, matches: 0, kda: 0, avgNetWorth: 0 }
  const ahead = buildTierList(stats, assets, minMatches).filter((r) => r.hero.id !== hero.id && r.winRate > m.winRate).length
  return { hero, rank: ahead + 1, tier: tierFor(m.winRate), ...m }
}

export function mapLeaderboard(raw: RawLeaderboard, assets: Assets, limit = LEADERBOARD_SHOWN): LeaderboardEntry[] {
  return [...raw.entries]
    .sort((a, b) => a.rank - b.rank)
    .slice(0, limit)
    .map((e) => ({
      rank: e.rank,
      name: e.account_name,
      topHeroes: (e.top_hero_ids ?? []).flatMap((id) => {
        const h = assets.heroById.get(id)
        return h ? [h] : []
      }),
    }))
}

// --- hero page ---

export function mapHeroAbilities(hero: Hero, assets: Assets): Ability[] {
  return (assets.heroAbilityClasses.get(hero.id) ?? []).flatMap((cls) => {
    const a = assets.abilityByClass.get(cls)
    return a ? [a] : []
  })
}

export function mapItems(
  raw: readonly RawItemStat[],
  heroMatches: number,
  assets: Assets,
): { items: ItemStat[]; hiddenItems: HeroPageData['hiddenItems'] } {
  const items: ItemStat[] = []
  const hidden: HeroPageData['hiddenItems'] = []
  for (const r of raw) {
    const item = assets.items.get(r.item_id)
    if (!item) continue // abilities / removed items are not shop upgrades
    const pickRate = Math.min(1, ratio(r.matches, heroMatches))
    if (pickRate < MIN_ITEM_PICK) {
      hidden.push({ name: item.name, pickRate })
      continue
    }
    items.push({
      item,
      winRate: ratio(r.wins, r.matches),
      pickRate,
      matches: r.matches,
      avgBuyMinute: r.avg_buy_time_s / 60,
      class: pickRate >= CORE_ITEM_PICK ? 'core' : 'situational',
    })
  }
  items.sort((a, b) => b.pickRate - a.pickRate)
  hidden.sort((a, b) => b.pickRate - a.pickRate)
  return { items, hiddenItems: hidden }
}

const MAX_ROUTES = 3

const isPrefix = (short: readonly number[], long: readonly number[]) =>
  short.length < long.length && short.every((id, i) => id === long[i])

/**
 * Routes of ONE length only (short routes come from short, often lost, games and are not
 * comparable): the longest length present, or the most common one if none reaches ROUTE_STEPS.
 * Prefixes of other kept routes are dropped. Returns the routes and the length compared.
 */
export function mapRoutes(
  raw: readonly RawAbilityOrder[],
  assets: Assets,
  heroMatches: number,
): { routes: AbilityRoute[]; routeLength: number; routeBaseline: HeroPageData['routeBaseline'] } {
  const all = raw.map((r) => ({ ...r, abilities: r.abilities.slice(0, ROUTE_STEPS) }))
  const rows = all.filter((r) => r.matches >= MIN_PAIR_MATCHES)
  if (rows.length === 0) return { routes: [], routeLength: 0, routeBaseline: { winRate: 0, matches: 0, share: 0 } }
  const lengths = rows.map((r) => r.abilities.length)
  const maxLen = Math.max(...lengths)
  let routeLength = maxLen
  if (maxLen < ROUTE_STEPS) {
    const counts = new Map<number, number>()
    for (const l of lengths) counts.set(l, (counts.get(l) ?? 0) + 1)
    routeLength = [...counts.entries()].sort((a, b) => b[1] - a[1] || b[0] - a[0])[0][0]
  }
  const full = rows.filter((r) => r.abilities.length === routeLength).sort((a, b) => b.matches - a.matches)
  // Baseline: pooled over every returned order of this length (not only the kept routes).
  const pool = all.filter((r) => r.abilities.length === routeLength)
  const poolMatches = pool.reduce((n, r) => n + r.matches, 0)
  const routeBaseline = {
    winRate: ratio(pool.reduce((n, r) => n + r.wins, 0), poolMatches),
    matches: poolMatches,
    share: Math.min(1, ratio(poolMatches, heroMatches)),
  }
  const kept = full.filter((r) => !full.some((o) => o !== r && isPrefix(r.abilities, o.abilities)))
  const routes = kept.slice(0, MAX_ROUTES).map((r) => ({
    steps: r.abilities.map((id) => assets.abilities.get(id) ?? { id, name: `Ability ${id}`, imageUrl: '' }),
    winRate: ratio(r.wins, r.matches),
    matches: r.matches,
  }))
  return { routes, routeLength, routeBaseline }
}

/** Matchups from this hero's perspective. Rows listed from the other side are inverted. */
export function mapMatchups(raw: readonly RawCounterStat[], heroId: number, assets: Assets): HeroPairStat[] {
  const byEnemy = new Map<number, HeroPairStat>()
  for (const r of raw) {
    if (r.matches_played < MIN_PAIR_MATCHES) continue
    const own = r.hero_id === heroId
    if (!own && r.enemy_hero_id !== heroId) continue
    const otherId = own ? r.enemy_hero_id : r.hero_id
    const other = assets.heroById.get(otherId)
    if (!other || (!own && byEnemy.has(otherId))) continue
    const wr = ratio(r.wins, r.matches_played)
    byEnemy.set(otherId, { other, winRate: own ? wr : 1 - wr, matches: r.matches_played })
  }
  return [...byEnemy.values()]
}

/**
 * Heroes with no qualifying pair data against/with this hero: the API only returns pairs with
 * >= MIN_PAIR_MATCHES, so absence means the pair fell below the threshold.
 */
export function hiddenPairNames(shown: readonly HeroPairStat[], heroId: number, assets: Assets): string[] {
  const have = new Set(shown.map((p) => p.other.id))
  return assets.heroes.filter((h) => h.id !== heroId && !have.has(h.id)).map((h) => h.name)
}

export const worstMatchups = (pairs: readonly HeroPairStat[]) =>
  [...pairs].sort((a, b) => a.winRate - b.winRate).slice(0, PAIRS_SHOWN)
export const bestMatchups = (pairs: readonly HeroPairStat[]) =>
  [...pairs].sort((a, b) => b.winRate - a.winRate).slice(0, PAIRS_SHOWN)

export function mapSynergies(raw: readonly RawSynergyStat[], heroId: number, assets: Assets): HeroPairStat[] {
  return raw
    .flatMap((r) => {
      if (r.matches_played < MIN_PAIR_MATCHES) return []
      const otherId = r.hero_id1 === heroId ? r.hero_id2 : r.hero_id2 === heroId ? r.hero_id1 : null
      const other = otherId === null ? undefined : assets.heroById.get(otherId)
      return other ? [{ other, winRate: ratio(r.wins, r.matches_played), matches: r.matches_played }] : []
    })
}

export const topSynergies = (pairs: readonly HeroPairStat[]) =>
  [...pairs].sort((a, b) => b.winRate - a.winRate).slice(0, PAIRS_SHOWN)

/** "#Citadel_HeroBuilds_EarlyGame" (the game's default section label) -> "Early Game". */
export function buildSectionName(name: string | undefined): string {
  const n = name?.trim() ?? ''
  const token = /^#Citadel_HeroBuilds_(\w+)$/.exec(n)
  return token ? token[1].replace(/_/g, ' ').replace(/([a-z])([A-Z])/g, '$1 $2') : n
}

export function mapBuilds(raw: readonly RawBuildEntry[], assets: Assets): CommunityBuild[] {
  return raw.map((b) => {
    const cats = b.hero_build.details?.mod_categories ?? []
    const names = cats.flatMap((c) => (c.name?.trim() ? [buildSectionName(c.name)] : []))
    const categories = cats.flatMap((c) => {
      const items = (c.mods ?? []).flatMap((m) => {
        const item = assets.items.get(m.ability_id)
        return item ? [item] : []
      })
      return items.length ? [{ name: buildSectionName(c.name), description: c.description?.trim() ?? '', items }] : []
    })
    return {
      id: b.hero_build.hero_build_id,
      name: b.hero_build.name.trim(),
      favorites: b.num_favorites ?? 0,
      weeklyFavorites: b.num_weekly_favorites ?? null,
      updatedAt: b.hero_build.last_updated_timestamp,
      version: b.hero_build.version,
      sections: [...new Set(names)],
      description: b.hero_build.description?.trim() ?? '',
      categories,
    }
  })
}

// --- players ---

const RANKED_MODE = 4
const UNRANKED_MODE = 1
const NORMAL_GAME = 1

function queueOf(m: RawMatch): MatchQueue {
  if (m.game_mode !== undefined && m.game_mode !== NORMAL_GAME) return 'other'
  if (m.match_mode === RANKED_MODE) return 'ranked'
  if (m.match_mode === UNRANKED_MODE) return 'unranked'
  return 'other'
}

export function mapMatches(raw: readonly RawMatch[], assets: Assets): PlayerMatch[] {
  return [...raw]
    .sort((a, b) => b.start_time - a.start_time)
    .flatMap((m) => {
      const hero = assets.heroById.get(m.hero_id)
      if (!hero) return []
      return [{
        matchId: m.match_id,
        startTime: m.start_time,
        heroLevel: m.hero_level,
        hero,
        kills: m.player_kills,
        deaths: m.player_deaths,
        assists: m.player_assists,
        netWorth: m.net_worth,
        lastHits: m.last_hits,
        durationS: m.match_duration_s,
        won: m.match_result === m.player_team,
        rank: rankFromBadge(m.ranked_display_badge, assets.ranks),
        queue: queueOf(m),
      }]
    })
}

export function mapPlayerHeroStats(raw: readonly RawPlayerHeroStat[], assets: Assets): PlayerHeroStat[] {
  return raw
    .flatMap((r) => {
      const hero = assets.heroById.get(r.hero_id)
      return hero
        ? [{ hero, matches: r.matches_played, wins: r.wins, kills: r.kills, deaths: r.deaths, assists: r.assists, lastPlayed: r.last_played }]
        : []
    })
    .sort((a, b) => b.matches - a.matches)
}

/** Top teammates (>= MIN_TEAMMATE_MATCHES), without names; names are joined later. */
export function pickTeammates(raw: readonly RawMateStat[], selfId: number): RawMateStat[] {
  return raw
    .filter((m) => m.mate_id !== selfId && m.matches_played >= MIN_TEAMMATE_MATCHES)
    .sort((a, b) => b.matches_played - a.matches_played)
    .slice(0, TOP_TEAMMATES)
}

export function mapTeammates(mates: readonly RawMateStat[], profiles: readonly RawSteamProfile[]): Teammate[] {
  const names = new Map(profiles.map((p) => [p.account_id, p.personaname]))
  return mates.map((m) => ({
    accountId: m.mate_id,
    name: names.get(m.mate_id) ?? null,
    matches: m.matches_played,
    wins: m.wins,
  }))
}

export const avatarOf = (p: RawSteamProfile | undefined) => p?.avatarfull ?? p?.avatarmedium ?? p?.avatar ?? null

export function mapSearchResult(p: RawSteamProfile): PlayerSearchResult {
  return { accountId: p.account_id, name: p.personaname ?? `#${p.account_id}`, avatarUrl: avatarOf(p) }
}
