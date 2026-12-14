import type { PlayerHeroStat, PlayerProfile } from '../types/deadlock'
import { kda } from './format'
import { summarizeMatches } from './player'

export const COMPARE_RECENT = 20

export type MetricKey = 'rank' | 'matches' | 'winRate' | 'kda' | 'recentWinRate' | 'recentKda' | 'souls' | 'streak'

/** Numeric value per metric, or null when the profile has no data for it. */
export type Metrics = Record<MetricKey, number | null>

export const METRIC_KEYS: readonly MetricKey[] = ['rank', 'matches', 'winRate', 'kda', 'recentWinRate', 'recentKda', 'souls', 'streak']

const sum = (stats: readonly PlayerHeroStat[], f: (s: PlayerHeroStat) => number) => stats.reduce((a, s) => a + f(s), 0)

export function profileMetrics(p: PlayerProfile): Metrics {
  const hs = p.heroStats
  const total = sum(hs, (s) => s.matches)
  const recent = summarizeMatches(p.matches.slice(0, COMPARE_RECENT))
  return {
    rank: p.rank ? p.rank.tier * 10 + p.rank.subrank : null,
    matches: total > 0 ? total : null,
    winRate: total > 0 ? sum(hs, (s) => s.wins) / total : null,
    kda: total > 0 ? kda(sum(hs, (s) => s.kills), sum(hs, (s) => s.deaths), sum(hs, (s) => s.assists)) : null,
    recentWinRate: recent.count ? recent.winRate : null,
    recentKda: recent.count ? recent.kda : null,
    souls: recent.count ? recent.avgNetWorth : null,
    streak: recent.count ? recent.streak : null,
  }
}

/** Index of the better side (higher is better for every metric), or null on a tie or missing data. */
export function betterSide(a: number | null, b: number | null): 0 | 1 | null {
  if (a === null || b === null || a === b) return null
  return a > b ? 0 : 1
}

export interface SharedHero {
  hero: PlayerHeroStat['hero']
  a: PlayerHeroStat
  b: PlayerHeroStat
}

/** Heroes both players have stats for, ordered by combined matches. */
export function sharedHeroes(a: PlayerProfile, b: PlayerProfile): SharedHero[] {
  const bById = new Map(b.heroStats.map((s) => [s.hero.id, s]))
  return a.heroStats
    .flatMap((sa) => {
      const sb = bById.get(sa.hero.id)
      return sb ? [{ hero: sa.hero, a: sa, b: sb }] : []
    })
    .sort((x, y) => y.a.matches + y.b.matches - (x.a.matches + x.b.matches))
}
