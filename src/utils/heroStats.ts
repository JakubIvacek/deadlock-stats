import type { HeroMetaRow, Hero, HeroPairStat } from '../types/deadlock'
import { TIER_CUTS } from '../config'

/** All candidates whose value ties (at 2-decimal percent) with the leader; ties are shown, not hidden. */
export function leaders<T extends { matches: number }>(rows: readonly T[], value: (r: T) => number, high = true): T[] {
  if (!rows.length) return []
  const sorted = [...rows].sort((a, b) => (high ? value(b) - value(a) : value(a) - value(b)) || b.matches - a.matches)
  const lead = Math.round(value(sorted[0]) * 10000)
  return sorted.filter((r) => Math.round(value(r) * 10000) === lead)
}

export function pairHeroes(rows: readonly HeroPairStat[]): Hero[] {
  return rows.map((r) => r.other)
}

export function median(values: number[]): number {
  if (!values.length) return 0
  const s = [...values].sort((a, b) => a - b)
  const mid = Math.floor(s.length / 2)
  return s.length % 2 ? s[mid] : (s[mid - 1] + s[mid]) / 2
}

export interface HomeSummary {
  winLeaders: HeroMetaRow[]
  pickLeaders: HeroMetaRow[]
  sleeper: HeroMetaRow | null
  longOdds: HeroMetaRow | null
  medianWin: number
  strongCount: number
  weakCount: number
  maxPick: number
}

const SLEEPER_POOL = 10

export function summarizeHeroes(heroes: readonly HeroMetaRow[]): HomeSummary {
  const byWin = [...heroes].sort((a, b) => b.winRate - a.winRate || b.matches - a.matches)
  const byPick = [...heroes].sort((a, b) => b.pickRate - a.pickRate || b.matches - a.matches)
  const rare = [...heroes].sort((a, b) => a.pickRate - b.pickRate).slice(0, SLEEPER_POOL)
  return {
    winLeaders: byWin.slice(0, 5),
    pickLeaders: byPick.slice(0, 5),
    sleeper: leaders(rare, (h) => h.winRate)[0] ?? null,
    longOdds: leaders(heroes, (h) => h.winRate, false)[0] ?? null,
    medianWin: median(heroes.map((h) => h.winRate)),
    strongCount: heroes.filter((h) => h.winRate >= TIER_CUTS.A).length,
    weakCount: heroes.filter((h) => h.winRate < TIER_CUTS.C).length,
    maxPick: Math.max(0, ...heroes.map((h) => h.pickRate)),
  }
}
