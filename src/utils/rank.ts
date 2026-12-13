import type { Rank } from '../types/deadlock'
import type { RawRank } from '../types/raw'

/** "Ascendant" + subrank 5 -> "Ascendant 5". Never exposes a raw badge number. */
export function rankLabel(rank: Rank): string {
  if (rank.subrank > 0 && !/\d$/.test(rank.name)) return `${rank.name} ${rank.subrank}`
  return rank.name
}

// --- data layer (src/api): badge decoding ---

/** badge = tier * 10 + subrank (e.g. 105 -> tier 10, subrank 5). */
export function decodeBadge(badge: number): { tier: number; subrank: number } {
  return { tier: Math.floor(badge / 10), subrank: badge % 10 }
}

/** Decode a ranked_display_badge through the ranks asset. null for absent / non-positive badges. */
export function rankFromBadge(badge: number | null | undefined, ranks: readonly RawRank[]): Rank | null {
  if (badge == null || !Number.isFinite(badge) || badge <= 0) return null
  const { tier, subrank } = decodeBadge(badge)
  const raw = ranks.find((r) => r.tier === tier)
  const images = raw?.images
  const imageUrl = images?.[`small_subrank${subrank}_webp`] ?? images?.small_webp ?? images?.large_webp ?? null
  return { tier, subrank, name: raw?.name ?? `Tier ${tier}`, imageUrl }
}
