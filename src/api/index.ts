/**
 * PUBLIC DATA API: the only module the UI imports for data.
 * Owned by the DATA coder. Signatures are a contract: change only by agreement.
 *
 * Every function returns domain types from src/types/deadlock.ts, already joined with
 * asset data (names, images), with rates computed and sample-size thresholds from
 * src/config.ts applied. Failures throw ApiError.
 * In DATA_MODE === 'fixtures' they resolve from local fixture data with no network.
 */
import { MIN_HERO_MATCHES } from '../config'
import {
  ApiError,
  type Hero,
  type HeroPageData,
  type HomeData,
  type LeaderboardEntry,
  type LeaderboardRegion,
  type MatchDetail,
  type Patch,
  type PlayerProfile,
  type PlayerSearchResult,
  type CommunityBuild,
  type StatsWindow,
} from '../types/deadlock'
import type {
  RawAbilityOrder,
  RawBuildEntry,
  RawCounterStat,
  RawHeroStat,
  RawIngestStatus,
  RawItemStat,
  RawLeaderboard,
  RawMateStat,
  RawMatch,
  RawPatch,
  RawPlayerHeroStat,
  RawPlayerRank,
  RawSteamProfile,
  RawSynergyStat,
} from '../types/raw'
import { daysSince, isoDateToUnix, sortPatches, statsWindow } from '../utils/patch'
import { rankFromBadge } from '../utils/rank'
import { parseSearchInput } from '../utils/steamId'
import { includeStatHeroes, loadAssets } from './assets'
import { getJson, getJsonTrimmed } from './client'
import { mapMatch, trimMatch } from './match'
import {
  avatarOf,
  bestMatchups,
  hiddenPairNames,
  LEADERBOARD_MAX,
  topSynergies,
  buildHeroMeta,
  buildTierList,
  mapBuilds,
  mapHeroAbilities,
  mapItems,
  mapLeaderboard,
  mapMatches,
  mapMatchups,
  mapPlayerHeroStats,
  mapRoutes,
  mapSearchResult,
  mapSynergies,
  mapTeammates,
  pickTeammates,
  totalHeroMatches,
  worstMatchups,
} from './mappers'

const BUILDS_LIMIT = 10
/**
 * Recently updated builds have no favorite counts yet (the API returns null), so the recent list
 * is filtered for substance and ranked by version (how often the author kept it up to date).
 */
const RECENT_BUILDS_FETCH = 50
const MIN_BUILD_DESCRIPTION = 60
const MIN_BUILD_SECTIONS = 3
const MIN_BUILD_ITEMS = 12
const isSubstantial = (b: CommunityBuild) =>
  b.description.length >= MIN_BUILD_DESCRIPTION &&
  b.categories.length >= MIN_BUILD_SECTIONS &&
  b.categories.reduce((n, c) => n + c.items.length, 0) >= MIN_BUILD_ITEMS
const pickRecentBuilds = (builds: readonly CommunityBuild[]): CommunityBuild[] =>
  builds
    .filter(isSubstantial)
    .sort((a, b) => b.version - a.version || b.updatedAt - a.updatedAt)
    .slice(0, BUILDS_LIMIT)
const ROUTE_BASELINE_MIN_MATCHES = 1000
const MAX_ACCOUNT_ID = 4_294_967_295
const SEARCH_LIMIT = 10

/**
 * Run a non-essential request. On failure resolves to `fallback` and records `name` in
 * `degraded`, so the UI can say the part is unavailable instead of showing it as empty.
 */
async function soft<T, N extends string>(p: Promise<T>, fallback: T, name: N, degraded: N[]): Promise<T> {
  try {
    return await p
  } catch {
    degraded.push(name)
    return fallback
  }
}

/** A missing resource (404) is "no results", not an error. */
async function orEmptyOn404<T>(p: Promise<T[]>): Promise<T[]> {
  try {
    return await p
  } catch (e) {
    if (e instanceof ApiError && e.status === 404) return []
    throw e
  }
}

async function loadPatches(): Promise<Patch[]> {
  const patches = sortPatches(await getJson<RawPatch[]>('/v2/patches'))
  if (patches.length === 0) throw new ApiError('No dated patch found', 502)
  return patches
}

/** Filter shared by every analytics query. Omitted for the API's default 30 days (precomputed upstream: fast). */
const sinceQuery = (window: StatsWindow) => (window.fromPatch ? { min_unix_timestamp: isoDateToUnix(window.since) } : {})

const heroStatsOf = (window: StatsWindow) => getJson<RawHeroStat[]>('/v1/analytics/hero-stats', sinceQuery(window))

/** Current patch only (cheap: /v1/patches, cached). Used by the app header on every route. */
export async function getCurrentPatch(): Promise<Patch> {
  return (await loadPatches())[0]
}

/** All playable heroes (for search, routing by slug). Cached long (changes per patch). */
export async function getHeroes(): Promise<Hero[]> {
  return (await loadAssets()).heroes
}

/** Home page: current patch, tier list, leaderboard teaser. */
export async function getHomeData(region: LeaderboardRegion = 'Europe'): Promise<HomeData> {
  const [base, patches] = await Promise.all([loadAssets(), loadPatches()])
  const patch = patches[0]
  const window = statsWindow(patches)
  const degraded: 'leaderboard'[] = []
  const [stats, board] = await Promise.all([
    heroStatsOf(window),
    soft(getJson<RawLeaderboard>(`/v1/leaderboard/${region}`), { entries: [] }, 'leaderboard', degraded),
  ])
  const assets = includeStatHeroes(base, stats, MIN_HERO_MATCHES)
  return {
    patch,
    patches,
    patchAgeDays: daysSince(patch.date),
    window,
    totalHeroMatches: totalHeroMatches(stats),
    heroes: buildTierList(stats, assets, MIN_HERO_MATCHES),
    leaderboard: mapLeaderboard(board, assets),
    leaderboardRegion: region,
    degraded,
  }
}

/** Full leaderboard of a region (top 100). Names are shown as the API gives them. */
export async function getLeaderboard(region: LeaderboardRegion): Promise<LeaderboardEntry[]> {
  const [assets, board] = await Promise.all([loadAssets(), getJson<RawLeaderboard>(`/v1/leaderboard/${region}`)])
  // Top heroes can include live heroes whose asset flags mark them unlisted (e.g. new releases).
  const heroById = new Map([...assets.unlisted, ...assets.heroes].map((h) => [h.id, h]))
  return mapLeaderboard(board, { ...assets, heroById }, LEADERBOARD_MAX)
}

/** Hero page + items/builds page data. Resolves null for an unknown slug. */
export async function getHeroPage(slug: string): Promise<HeroPageData | null> {
  const [base, patches] = await Promise.all([loadAssets(), loadPatches()])
  const window = statsWindow(patches)
  const stats = await heroStatsOf(window)
  const assets = includeStatHeroes(base, stats, MIN_HERO_MATCHES)
  const hero = assets.heroBySlug.get(slug.trim().toLowerCase())
  if (!hero) return null
  const since = sinceQuery(window)
  // No min_matches: the API default (20) is the precomputed query; mappers apply MIN_PAIR_MATCHES.
  const pairQuery = since
  // Lower floor so the pooled route baseline covers most 16-point games (mapRoutes applies MIN_PAIR_MATCHES to routes).
  const routeQuery = { ...since, min_matches: ROUTE_BASELINE_MIN_MATCHES, hero_id: hero.id }
  const degraded: HeroPageData['degraded'] = []
  // counter/synergy endpoints have no hero filter: one cached response serves every hero page.
  const buildsQuery = { hero_id: hero.id, only_latest: true }
  const buildsDegraded: HeroPageData['degraded'] = []
  const [itemStats, routesRaw, counters, synergies, recentBuilds, allTimeBuilds] = await Promise.all([
    getJson<RawItemStat[]>('/v1/analytics/item-stats', { ...since, hero_id: hero.id }),
    // Optional: a cold ability-order query can exceed the upstream 20s cutoff; the page still renders.
    soft(getJson<RawAbilityOrder[]>('/v1/analytics/ability-order-stats', routeQuery), [], 'routes', degraded),
    soft(getJson<RawCounterStat[]>('/v1/analytics/hero-counter-stats', pairQuery), null, 'counters', degraded),
    soft(getJson<RawSynergyStat[]>('/v1/analytics/hero-synergy-stats', pairQuery), null, 'synergies', degraded),
    // Two independent lists: one failing must not hide the other (see buildsDegraded below).
    soft(
      getJson<RawBuildEntry[]>('/v1/builds', {
        ...buildsQuery,
        sort_by: 'updated_at',
        limit: RECENT_BUILDS_FETCH,
        min_unix_timestamp: isoDateToUnix(window.since),
      }),
      [],
      'builds',
      buildsDegraded,
    ),
    soft(getJson<RawBuildEntry[]>('/v1/builds', { ...buildsQuery, sort_by: 'favorites', limit: BUILDS_LIMIT }), [], 'builds', buildsDegraded),
  ])
  // Only report the section as unavailable when both lists failed.
  if (buildsDegraded.length === 2) degraded.push('builds')
  const meta = buildHeroMeta(hero, stats, assets, MIN_HERO_MATCHES)
  const matchups = counters ? mapMatchups(counters, hero.id, assets) : []
  const allSynergies = synergies ? mapSynergies(synergies, hero.id, assets) : []
  return {
    meta,
    abilities: mapHeroAbilities(hero, assets),
    ...mapItems(itemStats, meta.matches, assets),
    ...mapRoutes(routesRaw, assets, meta.matches),
    rankedHeroCount: buildTierList(stats, assets, MIN_HERO_MATCHES).length,
    counters: worstMatchups(matchups),
    favorable: bestMatchups(matchups),
    synergies: topSynergies(allSynergies),
    hiddenPairs: {
      matchups: counters ? hiddenPairNames(matchups, hero.id, assets) : [],
      synergies: synergies ? hiddenPairNames(allSynergies, hero.id, assets) : [],
    },
    builds: { recent: pickRecentBuilds(mapBuilds(recentBuilds, assets)), allTime: mapBuilds(allTimeBuilds, assets) },
    degraded,
  }
}

const steamProfiles = (ids: readonly number[]) =>
  getJson<RawSteamProfile[]>('/v1/players/steam', { account_ids: ids })

/** Player profile. Rejects with ApiError(404) when the account has no data. */
export async function getPlayerProfile(accountId: number): Promise<PlayerProfile> {
  if (!Number.isInteger(accountId) || accountId < 1 || accountId > MAX_ACCOUNT_ID) throw new ApiError('Invalid account id', 400)
  const id = accountId
  const degraded: PlayerProfile['degraded'] = []
  const [assets, history, heroStats, rankRaw, matesRaw, steam, ingest] = await Promise.all([
    loadAssets(),
    getJson<RawMatch[]>(`/v1/players/${id}/match-history`).catch((e: unknown) => {
      if (e instanceof ApiError && e.status === 404) return [] as RawMatch[]
      throw e
    }),
    soft(getJson<RawPlayerHeroStat[]>('/v1/players/hero-stats', { account_ids: [id] }), [], 'heroStats', degraded),
    soft(getJson<RawPlayerRank>(`/v1/players/${id}/rank`), null, 'rank', degraded),
    soft(getJson<RawMateStat[]>(`/v1/players/${id}/mate-stats`, { min_matches_played: 10 }), [], 'teammates', degraded),
    soft(steamProfiles([id]), [], 'profile', degraded),
    soft(getJson<RawIngestStatus>(`/v1/players/${id}/ingest-status`), null, 'tracked', degraded),
  ])
  const profile = steam.find((p) => p.account_id === id) ?? steam[0]
  if (history.length === 0 && !profile) throw new ApiError('No data found for this account', 404)

  const mates = pickTeammates(matesRaw, id)
  const mateProfiles = mates.length ? await soft(steamProfiles(mates.map((m) => m.mate_id)), [], 'teammates', degraded) : []
  const matches = mapMatches(history, assets)
  return {
    accountId: id,
    name: profile?.personaname ?? `#${id}`,
    avatarUrl: avatarOf(profile),
    rank: rankFromBadge(rankRaw?.badge, assets.ranks) ?? matches[0]?.rank ?? null,
    matches,
    heroStats: mapPlayerHeroStats(heroStats, assets),
    teammates: mapTeammates(mates, mateProfiles),
    degraded: [...new Set(degraded)],
    tracked: ingest ? Boolean(ingest.active || ingest.friend_active || ingest.prioritized) : null,
  }
}

/** Finished matches never change; ids are positive integers (12 digits max, same as the proxy allowlist). */
const MAX_MATCH_ID = 999_999_999_999
const validMatchId = (id: number) => Number.isSafeInteger(id) && id > 0 && id <= MAX_MATCH_ID

/** Match detail with player names. Rejects with ApiError(400) for an invalid id, (404) for an unknown match. */
export async function getMatch(matchId: number): Promise<MatchDetail> {
  if (!validMatchId(matchId)) throw new ApiError('Invalid match id', 400)
  const [assets, raw] = await Promise.all([loadAssets(), getJsonTrimmed(`/v1/matches/${matchId}/metadata`, trimMatch)])
  if (!raw?.match_info?.players?.length) throw new ApiError('Match has no player data', 404)
  const degraded: MatchDetail['degraded'] = []
  const ids = [...new Set(raw.match_info.players.map((p) => p.account_id).filter((id) => id > 0))]
  const names = await soft(steamProfiles(ids), [], 'names', degraded)
  return mapMatch(raw, assets, new Map(names.map((p) => [p.account_id, p])), degraded)
}

/** Search by persona name, account id (32-bit) or SteamID64 / profile URL. */
export async function searchPlayers(query: string): Promise<PlayerSearchResult[]> {
  const parsed = parseSearchInput(query)
  if (parsed.kind === 'invalid') throw new ApiError(parsed.reason, 400)
  if (parsed.kind === 'account') {
    const profiles = await orEmptyOn404(steamProfiles([parsed.accountId]))
    return [profiles[0] ? mapSearchResult(profiles[0]) : { accountId: parsed.accountId, name: `#${parsed.accountId}`, avatarUrl: null }]
  }
  const found = await orEmptyOn404(
    getJson<RawSteamProfile[]>('/v1/players/steam-search', { search_query: parsed.query, limit: SEARCH_LIMIT }),
  )
  return found.map(mapSearchResult)
}
