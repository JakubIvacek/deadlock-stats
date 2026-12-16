/** Single source of truth for data-honesty thresholds (shown on the pages that use them). */
export const API_BASE = 'https://api.deadlock-api.com'
/**
 * Meta routes (patches, analytics, builds, leaderboards, assets) go through our cached
 * proxy (api/dl.ts on Vercel, the Vite proxy in dev). Set VITE_META_BASE to API_BASE to bypass it.
 */
export const META_BASE: string = import.meta.env.VITE_META_BASE ?? '/api/dl'
/** Must stay in sync with the allowlist in api/dl.ts. */
export const META_ROUTE = /^\/v(1\/(patches|builds|assets\/|leaderboard\/|analytics\/|matches\/\d+\/metadata$)|2\/patches)/

/** Heroes need this many matches this patch to appear in callouts / tier list. */
export const MIN_HERO_MATCHES = 100_000
/** Matchups, synergies and ability routes need this many matches. */
export const MIN_PAIR_MATCHES = 10_000
/** Items below this pick rate are hidden (listed by name only). */
export const MIN_ITEM_PICK = 0.05
/** Items at or above this pick rate are "core"; between MIN and CORE = "situational". */
export const CORE_ITEM_PICK = 0.2
/** Teammates need this many shared matches to be listed. */
export const MIN_TEAMMATE_MATCHES = 10

/** Tier cut-offs by win rate: S >= .54, A >= .52, B >= .50, C >= .48, else D. */
export const TIER_CUTS = { S: 0.54, A: 0.52, B: 0.5, C: 0.48 } as const

/** "fixtures" = serve design/digest.json-derived data, no network (VITE_DATA=fixtures). */
export const DATA_MODE: 'live' | 'fixtures' = import.meta.env.VITE_DATA === 'fixtures' ? 'fixtures' : 'live'
