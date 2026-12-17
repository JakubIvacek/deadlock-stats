/**
 * Raw deadlock-api.com response shapes (only the fields we read).
 * Never imported by UI code. Asset types are the TRIMMED forms produced by src/api/trim.ts.
 */

import type { AbilityTip, TipSection } from './deadlock'

export interface RawHero {
  id: number
  name: string
  player_selectable?: boolean
  disabled?: boolean
  in_development?: boolean
  images?: {
    icon_image_small_webp?: string
    icon_image_small?: string
    icon_hero_card_webp?: string
    icon_hero_card?: string
    minimap_image_webp?: string
  }
  /** Only signature1..4 are kept: class names of the hero's four abilities. */
  items?: Record<string, string>
}

export interface RawItem {
  type: 'upgrade' | 'ability'
  id: number
  class_name: string
  name: string
  image?: string
  image_webp?: string
  shop_image?: string
  shop_image_webp?: string
  item_slot_type?: string
  item_tier?: number
  cost?: number
  shopable?: boolean
  /** Trimmed tooltip data (upgrade items only). `up` = ids of items that list this one as a component. */
  tip?: RawItemTip
  /** Trimmed ability tooltip data (ability entries only). */
  abilityTip?: AbilityTip
}

export interface RawItemTip {
  sections: TipSection[]
  up: number[]
}

export interface RawRank {
  tier: number
  name: string
  images: Record<string, string>
}

export interface RawPatch {
  title: string
  pub_date?: string
  link?: string
  /** /v2/patches: 'forum' (changelog threads) or 'steam' (Steam news). */
  source?: string
}

export interface RawHeroStat {
  hero_id: number
  wins: number
  losses: number
  matches: number
  total_kills: number
  total_deaths: number
  total_assists: number
  total_net_worth: number
}

export interface RawItemStat {
  item_id: number
  wins: number
  losses: number
  matches: number
  avg_buy_time_s: number
}

export interface RawAbilityOrder {
  abilities: number[]
  wins: number
  losses: number
  matches: number
}

export interface RawCounterStat {
  hero_id: number
  enemy_hero_id: number
  wins: number
  matches_played: number
}

export interface RawSynergyStat {
  hero_id1: number
  hero_id2: number
  wins: number
  matches_played: number
}

export interface RawBuildEntry {
  hero_build: {
    hero_id: number
    hero_build_id: number
    last_updated_timestamp: number
    name: string
    description?: string | null
    version: number
    details?: { mod_categories?: { name?: string; description?: string | null; mods?: { ability_id: number }[] | null }[] }
  }
  num_favorites: number | null
  num_weekly_favorites: number | null
}

export interface RawLeaderboard {
  entries: { account_name: string; rank: number; top_hero_ids: number[] }[]
}

export interface RawMatch {
  match_id: number
  hero_id: number
  start_time: number
  hero_level: number
  player_team: number
  player_kills: number
  player_deaths: number
  player_assists: number
  net_worth: number
  last_hits: number
  match_duration_s: number
  match_result: number
  ranked_display_badge: number | null
  /** 1 unranked, 4 ranked; other values are lobbies, bots and tests. */
  match_mode?: number
  /** 1 normal, 4 Street Brawl. */
  game_mode?: number
}

export interface RawPlayerHeroStat {
  hero_id: number
  matches_played: number
  wins: number
  kills: number
  deaths: number
  assists: number
  last_played: number
}

export interface RawMateStat {
  mate_id: number
  wins: number
  matches_played: number
}

export interface RawPlayerRank {
  badge: number | null
}

export interface RawIngestStatus {
  active?: boolean
  friend_active?: boolean
  prioritized?: boolean
}

export interface RawSteamProfile {
  account_id: number
  personaname: string | null
  avatarfull?: string | null
  avatarmedium?: string | null
  avatar?: string | null
}

/** GET /v1/matches/{id}/metadata, only the fields the mapper reads. */
export interface RawMatchMetadata {
  match_info: {
    match_id: number
    start_time: number
    duration_s: number
    winning_team: number
    game_mode?: number
    match_mode?: number
    average_badge_team0?: number | null
    average_badge_team1?: number | null
    objectives?: RawMatchObjective[] | null
    mid_boss?: RawMatchMidBoss[] | null
    players: RawMatchPlayer[]
  }
}

export interface RawMatchObjective {
  team_objective_id: number
  /** Owner of the structure. */
  team: number
  /** 0 = never destroyed. */
  destroyed_time_s: number
}

export interface RawMatchMidBoss {
  team_killed: number
  destroyed_time_s: number
}

export interface RawMatchItem {
  item_id: number
  game_time_s: number
  /** 0 = still owned at the end of the match. */
  sold_time_s: number
}

export interface RawMatchStatSnapshot {
  time_stamp_s: number
  net_worth: number
  player_damage?: number
  player_healing?: number
}

export interface RawMatchPlayer {
  account_id: number
  player_slot: number
  team: number
  hero_id: number
  kills: number
  deaths: number
  assists: number
  net_worth: number
  last_hits: number
  denies: number
  level: number
  /** Set (> 0) when the player left for good. */
  abandon_match_time_s?: number | null
  items?: RawMatchItem[] | null
  stats?: RawMatchStatSnapshot[] | null
}
