/**
 * Domain types shared by the data layer (src/api) and the UI (src/views, src/components).
 *
 * CONTRACT: the UI only ever sees these shapes. Raw deadlock-api.com response
 * types live in src/types/raw.ts and never leak past src/api.
 * Rates are fractions 0..1 (0.4838 = 48.38%). Times are unix seconds unless noted.
 */

export type Tier = 'S' | 'A' | 'B' | 'C' | 'D'

export interface Hero {
  id: number
  name: string
  /** URL-safe slug, e.g. "mo-and-krill". */
  slug: string
  iconUrl: string
  cardUrl: string
}

export interface HeroMetaRow {
  hero: Hero
  /** 1-based position when sorted by win rate (highest first). */
  rank: number
  tier: Tier
  winRate: number
  /** Share of matches that include this hero. */
  pickRate: number
  matches: number
  kda: number
  avgNetWorth: number
}

export interface Patch {
  title: string
  /** ISO date (YYYY-MM-DD): from the TITLE when it has one, else the Steam post date. Never the forum pub_date. */
  date: string
  url: string
  /** Hotfixes ("Minor Update") and Steam event/news posts: listed, but they never start a new stats window. */
  minor: boolean
}

/** Time range every analytics number covers. */
export interface StatsWindow {
  /** ISO date the window starts. */
  since: string
  /** true: since the last gameplay patch. false: the API's rolling last 30 days (patch is older). */
  fromPatch: boolean
}

export interface LeaderboardEntry {
  rank: number
  /** Display name. Show as given; the API only provides possible account ids. */
  name: string
  topHeroes: Hero[]
}

export interface HomeData {
  patch: Patch
  /** Most recent first. */
  patches: Patch[]
  /** Days between patch.date and now. */
  patchAgeDays: number
  /** Range all stats on the page cover. */
  window: StatsWindow
  /** Sum of hero appearances in the stats window (as returned by hero-stats). */
  totalHeroMatches: number
  /** Sorted by win rate, highest first. Only heroes meeting MIN_HERO_MATCHES. */
  heroes: HeroMetaRow[]
  leaderboard: LeaderboardEntry[]
  leaderboardRegion: LeaderboardRegion
  /** Parts that failed to load and were replaced by empty data. */
  degraded: 'leaderboard'[]
}

export type LeaderboardRegion = 'Europe' | 'NAmerica' | 'SAmerica' | 'Asia' | 'Oceania'

export type ItemSlot = 'weapon' | 'vitality' | 'spirit'

/** A run of tooltip text; `hl` marks game terms the API wraps in highlight spans. Never HTML. */
export interface TipSeg {
  text: string
  hl?: boolean
}

/** One stat line, already formatted: value "+20%", label "Melee Resist". */
export interface TipProp {
  label: string
  value: string
  /** Shown larger / in the slot tint. */
  key?: boolean
}

export interface TipSection {
  kind: 'innate' | 'passive' | 'active'
  text: TipSeg[]
  props: TipProp[]
  /** Active items only, formatted e.g. "70s". */
  cooldown?: string
}

export interface ItemTip {
  sections: TipSection[]
  /** Items that list this one as a component. */
  upgradesTo: { id: number; name: string; imageUrl: string }[]
}

export interface Item {
  id: number
  name: string
  slot: ItemSlot
  /** 1..4 */
  tier: number
  cost: number
  imageUrl: string
  tip: ItemTip
}

/**
 * core: pickRate >= CORE_ITEM_PICK; situational: MIN_ITEM_PICK <= pickRate < CORE_ITEM_PICK.
 * Items under MIN_ITEM_PICK are not ItemStats; they are listed by name in HeroPageData.hiddenItems.
 */
export type ItemClass = 'core' | 'situational'

export interface ItemStat {
  item: Item
  winRate: number
  /** Share of this hero's matches where the item was bought. */
  pickRate: number
  matches: number
  avgBuyMinute: number
  class: ItemClass
}

/** One ability stat, already formatted: value "+60%", label "Bullet Resist". */
export interface AbilityStat {
  label: string
  value: string
  /** Featured box (spirit-scaling damage). */
  key?: boolean
  /** Spirit scaling, e.g. "x1.34". */
  scale?: string
}

export interface AbilityText {
  text: string
  highlight: boolean
  /** Line break segment. */
  br?: boolean
}

export interface AbilityTip {
  /** API ability_type: signature or ultimate. */
  type: string
  /** Formatted, e.g. "40s". */
  cooldown?: string
  chips: AbilityStat[]
  text: AbilityText[]
  boxes: AbilityStat[]
  /** Upgrade lines for tiers 1..3 (cost 1 / 2 / 5 ability points). */
  upgrades: string[][]
}

export interface Ability {
  id: number
  name: string
  imageUrl: string
  /** 1..4 = position among the hero's signature abilities; absent when unknown. */
  slotNo?: number
  tip?: AbilityTip
}

export interface AbilityRoute {
  /** Upgrade order, one entry per point spent (first 16). */
  steps: Ability[]
  winRate: number
  matches: number
}

/** `winRate` is always from the viewed hero's perspective. */
export interface HeroPairStat {
  other: Hero
  winRate: number
  matches: number
}

export interface CommunityBuild {
  id: number
  name: string
  favorites: number
  /** null when the API does not report it. */
  weeklyFavorites: number | null
  /** unix seconds */
  updatedAt: number
  version: number
  /** Category / section names of the build (not raw tag ids). */
  sections: string[]
  /** Author's description; empty when none. */
  description: string
  /** Build sections in the author's order, with their shop items (unknown ids dropped). */
  categories: BuildCategory[]
}

export interface BuildCategory {
  name: string
  description: string
  items: Item[]
}

export interface HeroPageData {
  meta: HeroMetaRow
  /** Hero's own abilities (4), for labels. */
  abilities: Ability[]
  /** core + situational, sorted by pickRate desc. */
  items: ItemStat[]
  hiddenItems: { name: string; pickRate: number }[]
  /** Sorted by matches desc; routes[0] = default (most played). Only routes >= MIN_PAIR_MATCHES. */
  routes: AbilityRoute[]
  /** Hero's worst matchups (lowest winRate first). >= MIN_PAIR_MATCHES. */
  counters: HeroPairStat[]
  /** Hero's best matchups (highest winRate first). >= MIN_PAIR_MATCHES. */
  favorable: HeroPairStat[]
  /** Best teammates (highest duo winRate first). >= MIN_PAIR_MATCHES. */
  synergies: HeroPairStat[]
  /**
   * Community builds, two lists. `recent`: updated since the stats window started, ranked by the API's weekly
   * favorites (counts are often missing on fresh builds). `allTime`: most favorited, any age.
   */
  builds: { recent: CommunityBuild[]; allTime: CommunityBuild[] }
  /** Number of heroes ranked by win rate (those with >= MIN_HERO_MATCHES): the N in "#k of N". */
  /** Points per route compared (routes shorter than this are excluded). */
  routeLength: number
  /**
   * Baseline for routes: pooled win rate of ALL ability-order rows at routeLength points
   * (not just the kept routes), how many matches that is, and the share of the hero's matches it covers.
   * Route win rates should be shown relative to baseline.winRate.
   */
  routeBaseline: { winRate: number; matches: number; share: number }
  rankedHeroCount: number
  /** Names of heroes dropped from matchups / synergies for having < MIN_PAIR_MATCHES. */
  hiddenPairs: { matchups: string[]; synergies: string[] }
  /** Parts that failed to load and were replaced by empty data (UI shows "couldn't load", not "none"). */
  degraded: ('counters' | 'synergies' | 'builds' | 'routes')[]
}

export interface Rank {
  /** 0..11 */
  tier: number
  /** 1..6 (0 for unranked tiers) */
  subrank: number
  name: string
  imageUrl: string | null
}

export interface PlayerMatch {
  matchId: number
  startTime: number
  hero: Hero
  kills: number
  deaths: number
  assists: number
  netWorth: number
  lastHits: number
  heroLevel: number
  durationS: number
  won: boolean
  /** Decoded from ranked_display_badge; null when absent. */
  rank: Rank | null
  queue: MatchQueue
}

/** Ranked and unranked are normal-mode matchmaking; everything else (Street Brawl, lobbies, bots) is "other". */
export type MatchQueue = 'ranked' | 'unranked' | 'other'

export interface PlayerHeroStat {
  hero: Hero
  matches: number
  wins: number
  kills: number
  deaths: number
  assists: number
  lastPlayed: number
}

export interface Teammate {
  accountId: number
  /** Steam persona name when known, else null (UI shows a fallback). */
  name: string | null
  matches: number
  wins: number
}

export interface PlayerProfile {
  accountId: number
  name: string
  avatarUrl: string | null
  rank: Rank | null
  /** Most recent first. */
  matches: PlayerMatch[]
  /** Sorted by matches desc. */
  heroStats: PlayerHeroStat[]
  /** Sorted by matches desc, matches >= MIN_TEAMMATE_MATCHES. */
  teammates: Teammate[]
  /** Whether deadlock-api actively tracks this account (complete history); null = unknown. */
  tracked: boolean | null
  /** Parts that failed to load and were replaced by empty/null data. */
  degraded: ('heroStats' | 'rank' | 'teammates' | 'profile' | 'tracked')[]
}

export interface PlayerSearchResult {
  accountId: number
  name: string
  avatarUrl: string | null
}

export interface MatchPlayer {
  /** 0 for bots / anonymous slots (no profile link). */
  accountId: number
  /** player_slot: unique within a match, unlike accountId (bots share 0). */
  slot: number
  /** Persona name, "#<id>" when the lookup failed or the profile is private, "" when accountId is 0. */
  name: string
  avatarUrl: string | null
  team: number
  hero: Hero | null
  heroId: number
  kills: number
  deaths: number
  assists: number
  netWorth: number
  lastHits: number
  denies: number
  level: number
  /** player_damage of the last stats snapshot; null when the player has no snapshots. */
  damage: number | null
  /** player_healing of the last stats snapshot (verified: self_healing + teammate_healing); null without snapshots. */
  healing: number | null
  /** abandon_match_time_s when the player left for good, else null. */
  abandonedS: number | null
  /** Items still owned at the end (sold_time_s === 0), shop items only. */
  items: Item[]
}

export interface MatchTeam {
  team: number
  won: boolean
  kills: number
  netWorth: number
  players: MatchPlayer[]
}

/** Souls lead of team 0 over team 1 at a time (negative = team 1 ahead). */
export interface SoulsPoint {
  timeS: number
  lead: number
}

/** Structure kinds from the protobuf ECitadelTeamObjective; 'objective' is an id outside that enum. */
export type MatchEventKind = 'midBoss' | 'guardian' | 'walker' | 'baseGuardian' | 'shrine' | 'patronPhase1' | 'patron' | 'objective'

export interface MatchEvent {
  timeS: number
  kind: MatchEventKind
  /** The team that scored the event (destroyed the structure / killed the boss). */
  team: number
  /** Raw objective id, for the generic label. */
  objectiveId: number | null
}

export type MatchModeKey = 'ranked' | 'unranked' | 'private' | 'coop' | 'streetBrawl' | 'other'

export interface MatchDetail {
  matchId: number
  startTime: number
  durationS: number
  winningTeam: number
  mode: MatchModeKey
  /** Per team 0 / 1; null when the API gives no average badge. */
  averageRank: [Rank | null, Rank | null]
  /** Ordered team 0, team 1. */
  teams: [MatchTeam, MatchTeam]
  souls: SoulsPoint[]
  events: MatchEvent[]
  degraded: 'names'[]
}

/** Thrown by src/api for any failed request. `retryAfterS` set on 429/503/504. */
export class ApiError extends Error {
  readonly status: number
  readonly retryAfterS: number | null
  constructor(message: string, status: number, retryAfterS: number | null = null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.retryAfterS = retryAfterS
  }
}
