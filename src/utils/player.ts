import type { PlayerMatch } from '../types/deadlock'
import { kda } from './format'

export interface RecentSummary {
  count: number
  wins: number
  losses: number
  winRate: number
  kda: number
  avgKills: number
  avgDeaths: number
  avgAssists: number
  avgNetWorth: number
  /** Consecutive wins ending at the newest match. */
  streak: number
  mainHero: { name: string; count: number } | null
}

/** Summary of matches given newest first. */
export function summarizeMatches(matches: readonly PlayerMatch[]): RecentSummary {
  const n = matches.length
  const sum = (f: (m: PlayerMatch) => number) => matches.reduce((a, m) => a + f(m), 0)
  const wins = matches.filter((m) => m.won).length
  let streak = 0
  for (const m of matches) {
    if (!m.won) break
    streak++
  }
  const counts = new Map<string, number>()
  for (const m of matches) counts.set(m.hero.name, (counts.get(m.hero.name) ?? 0) + 1)
  const top = [...counts.entries()].sort((a, b) => b[1] - a[1])[0]
  return {
    count: n,
    wins,
    losses: n - wins,
    winRate: n ? wins / n : 0,
    kda: kda(sum((m) => m.kills), sum((m) => m.deaths), sum((m) => m.assists)),
    avgKills: n ? sum((m) => m.kills) / n : 0,
    avgDeaths: n ? sum((m) => m.deaths) / n : 0,
    avgAssists: n ? sum((m) => m.assists) / n : 0,
    avgNetWorth: n ? sum((m) => m.netWorth) / n : 0,
    streak,
    mainHero: top ? { name: top[0], count: top[1] } : null,
  }
}
