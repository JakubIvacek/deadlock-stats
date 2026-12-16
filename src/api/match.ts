import type {
  Hero,
  Item,
  MatchDetail,
  MatchEvent,
  MatchEventKind,
  MatchModeKey,
  MatchPlayer,
  MatchTeam,
  SoulsPoint,
} from '../types/deadlock'
import type { RawMatchMetadata, RawMatchPlayer, RawSteamProfile } from '../types/raw'
import { rankFromBadge } from '../utils/rank'
import type { Assets } from './assets'
import { avatarOf } from './mappers'

/** match_mode follows the protobuf ECitadelMatchMode; game_mode 4 is ECitadelGameMode StreetBrawl. */
const MODES: Record<number, MatchModeKey> = { 1: 'unranked', 2: 'private', 3: 'coop', 4: 'ranked' }
const STREET_BRAWL = 4
/**
 * team_objective_id is the protobuf ECitadelTeamObjective: 0 Core (the Patron, its fall ends the match),
 * 1-4 Tier1 (Guardians), 5-8 Tier2 (Walkers), 9 Titan (Patron, first phase), 10-11 Titan shield
 * generators (Shrines), 12-15 BarrackBoss (Base Guardians).
 */
function objectiveKind(id: number): MatchEventKind {
  if (id === 0) return 'patron'
  if (id >= 1 && id <= 4) return 'guardian'
  if (id >= 5 && id <= 8) return 'walker'
  if (id === 9) return 'patronPhase1'
  if (id === 10 || id === 11) return 'shrine'
  if (id >= 12 && id <= 15) return 'baseGuardian'
  return 'objective'
}
const SLOT_ORDER = { weapon: 0, vitality: 1, spirit: 2 } as const

const last = <T>(xs: readonly T[] | null | undefined): T | undefined => xs?.[xs.length - 1]
/** Teams are 0 / 1; anything else (spectator slots, junk) is left out of the boards. */
const isTeam = (n: number) => n === 0 || n === 1

/**
 * The metadata response is ~1 MB (damage matrix, movement paths, death details...).
 * Keep only what the mapper reads, so the in-memory cache holds a few KB per match.
 */
export function trimMatch(raw: RawMatchMetadata): RawMatchMetadata {
  const i = raw?.match_info
  if (!i) return raw
  return {
    match_info: {
      match_id: i.match_id,
      start_time: i.start_time,
      duration_s: i.duration_s,
      winning_team: i.winning_team,
      game_mode: i.game_mode,
      match_mode: i.match_mode,
      average_badge_team0: i.average_badge_team0,
      average_badge_team1: i.average_badge_team1,
      objectives: (i.objectives ?? []).map((o) => ({
        team_objective_id: o.team_objective_id,
        team: o.team,
        destroyed_time_s: o.destroyed_time_s,
      })),
      mid_boss: (i.mid_boss ?? []).map((b) => ({ team_killed: b.team_killed, destroyed_time_s: b.destroyed_time_s })),
      players: (i.players ?? []).map((p) => ({
        account_id: p.account_id,
        player_slot: p.player_slot,
        team: p.team,
        hero_id: p.hero_id,
        kills: p.kills,
        deaths: p.deaths,
        assists: p.assists,
        net_worth: p.net_worth,
        last_hits: p.last_hits,
        denies: p.denies,
        level: p.level,
        abandon_match_time_s: p.abandon_match_time_s,
        items: (p.items ?? []).map((it) => ({ item_id: it.item_id, game_time_s: it.game_time_s, sold_time_s: it.sold_time_s })),
        stats: (p.stats ?? []).map((s) => ({
          time_stamp_s: s.time_stamp_s,
          net_worth: s.net_worth,
          player_damage: s.player_damage,
          player_healing: s.player_healing,
        })),
      })),
    },
  }
}

/** Items still owned at the end: shop items (not abilities) that were never sold or upgraded away. */
export function finalItems(p: RawMatchPlayer, assets: Assets): Item[] {
  return (p.items ?? [])
    .filter((it) => it.sold_time_s === 0)
    .sort((a, b) => a.game_time_s - b.game_time_s)
    .flatMap((it) => {
      const item = assets.items.get(it.item_id)
      return item ? [item] : []
    })
    .sort((a, b) => SLOT_ORDER[a.slot] - SLOT_ORDER[b.slot])
}

function mapPlayer(p: RawMatchPlayer, assets: Assets, profiles: ReadonlyMap<number, RawSteamProfile>): MatchPlayer {
  const profile = p.account_id > 0 ? profiles.get(p.account_id) : undefined
  const hero: Hero | null = assets.heroById.get(p.hero_id) ?? assets.unlisted.find((h) => h.id === p.hero_id) ?? null
  const stats = last(p.stats)
  return {
    accountId: p.account_id,
    slot: p.player_slot,
    name: profile?.personaname ?? (p.account_id > 0 ? `#${p.account_id}` : ''),
    avatarUrl: avatarOf(profile),
    team: p.team,
    hero,
    heroId: p.hero_id,
    kills: p.kills,
    deaths: p.deaths,
    assists: p.assists,
    netWorth: p.net_worth,
    lastHits: p.last_hits,
    denies: p.denies,
    level: p.level,
    damage: stats?.player_damage ?? null,
    healing: stats?.player_healing ?? null,
    abandonedS: p.abandon_match_time_s && p.abandon_match_time_s > 0 ? p.abandon_match_time_s : null,
    items: finalItems(p, assets),
  }
}

/**
 * Souls lead of team 0 over team 1 at each snapshot time, starting from an even 0:00.
 * A player without a snapshot at a time (left the match, or snapshots a second apart)
 * counts with their latest earlier one, so a leaver does not drop their team's souls to 0.
 */
export function soulsSeries(players: readonly RawMatchPlayer[]): SoulsPoint[] {
  const tracked = players
    .filter((p) => isTeam(p.team))
    .map((p) => ({ team: p.team, stats: [...(p.stats ?? [])].sort((a, b) => a.time_stamp_s - b.time_stamp_s) }))
  const times = [...new Set(tracked.flatMap((p) => p.stats.map((s) => s.time_stamp_s)))].filter((s) => s > 0).sort((a, b) => a - b)
  const points = times.map((timeS) => {
    const sum = [0, 0]
    for (const p of tracked) {
      let nw = 0
      for (const s of p.stats) {
        if (s.time_stamp_s > timeS) break
        nw = s.net_worth
      }
      sum[p.team] += nw
    }
    return { timeS, lead: sum[0] - sum[1] }
  })
  return points.length ? [{ timeS: 0, lead: 0 }, ...points] : []
}

/** A structure's `team` is its owner (the final objective belongs to the loser), so the other team took it. */
export function matchEvents(info: RawMatchMetadata['match_info']): MatchEvent[] {
  const objectives = (info.objectives ?? [])
    .filter((o) => o.destroyed_time_s > 0 && isTeam(o.team))
    .map<MatchEvent>((o) => ({
      timeS: o.destroyed_time_s,
      kind: objectiveKind(o.team_objective_id),
      team: o.team === 0 ? 1 : 0,
      objectiveId: o.team_objective_id,
    }))
  const boss = (info.mid_boss ?? [])
    .filter((b) => b.destroyed_time_s > 0 && isTeam(b.team_killed))
    .map<MatchEvent>((b) => ({ timeS: b.destroyed_time_s, kind: 'midBoss', team: b.team_killed, objectiveId: null }))
  return [...objectives, ...boss].sort((a, b) => a.timeS - b.timeS)
}

export function mapMatch(
  raw: RawMatchMetadata,
  assets: Assets,
  profiles: ReadonlyMap<number, RawSteamProfile>,
  degraded: MatchDetail['degraded'],
): MatchDetail {
  const info = raw.match_info
  const players = info.players.map((p) => mapPlayer(p, assets, profiles))
  const team = (n: number): MatchTeam => {
    const members = players.filter((p) => p.team === n).sort((a, b) => b.netWorth - a.netWorth)
    return {
      team: n,
      won: info.winning_team === n,
      kills: members.reduce((s, p) => s + p.kills, 0),
      netWorth: members.reduce((s, p) => s + p.netWorth, 0),
      players: members,
    }
  }
  return {
    matchId: info.match_id,
    startTime: info.start_time,
    durationS: info.duration_s,
    winningTeam: info.winning_team,
    mode: info.game_mode === STREET_BRAWL ? 'streetBrawl' : (MODES[info.match_mode ?? 0] ?? 'other'),
    averageRank: [rankFromBadge(info.average_badge_team0, assets.ranks), rankFromBadge(info.average_badge_team1, assets.ranks)],
    teams: [team(0), team(1)],
    souls: soulsSeries(info.players),
    events: matchEvents(info),
    degraded,
  }
}
