/**
 * Vercel function: cached pass-through to deadlock-api.com for the META routes only
 * (patches, hero/item analytics, builds, leaderboards, assets). The CDN caches each
 * response, so many visitors cost one upstream call per URL per TTL.
 * Player routes are NOT proxied: the browser calls deadlock-api directly for those.
 *
 * Reached as /api/dl/<upstream path>?<query> (vercel.json rewrites it to ?path=...).
 */
const UPSTREAM = 'https://api.deadlock-api.com'
const TIMEOUT_MS = 25_000

const META_TTL_S = 15 * 60
const ASSET_TTL_S = 24 * 60 * 60
/** A finished match never changes. */
const MATCH_TTL_S = 7 * 24 * 60 * 60
const STALE_S = 60 * 60
const STALE_IF_ERROR_S = 24 * 60 * 60

const ROUTES: readonly { pattern: RegExp; ttl: number }[] = [
  { pattern: /^\/v1\/assets\/(heroes|items|ranks)$/, ttl: ASSET_TTL_S },
  { pattern: /^\/v1\/matches\/\d{1,12}\/metadata$/, ttl: MATCH_TTL_S },
  { pattern: /^\/v[12]\/patches$/, ttl: META_TTL_S },
  { pattern: /^\/v1\/builds$/, ttl: META_TTL_S },
  { pattern: /^\/v1\/leaderboard\/(Europe|NAmerica|SAmerica|Asia|Oceania)$/, ttl: META_TTL_S },
  {
    pattern: /^\/v1\/analytics\/(hero-stats|item-stats|ability-order-stats|hero-counter-stats|hero-synergy-stats)$/,
    ttl: META_TTL_S,
  },
]

/** Only the query params the app sends; anything else is dropped (keeps the cache key space small). */
const ALLOWED_PARAMS = new Set(['min_unix_timestamp', 'hero_id', 'min_matches', 'sort_by', 'only_latest', 'limit'])
const MAX_PARAM_LENGTH = 32

function json(status: number, body: unknown, headers: Record<string, string> = {}): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'content-type': 'application/json', 'cache-control': 'no-store', ...headers },
  })
}

function upstreamUrl(request: Request): { url: string; ttl: number } | null {
  const incoming = new URL(request.url)
  const path = `/${incoming.searchParams.get('path') ?? ''}`.replace(/\/+$/, '')
  const route = ROUTES.find((r) => r.pattern.test(path))
  if (!route) return null
  const params = [...incoming.searchParams]
    .filter(([k, v]) => ALLOWED_PARAMS.has(k) && v.length <= MAX_PARAM_LENGTH)
    .sort(([a], [b]) => a.localeCompare(b))
  const query = new URLSearchParams(params).toString()
  return { url: `${UPSTREAM}${path}${query ? `?${query}` : ''}`, ttl: route.ttl }
}

export async function GET(request: Request): Promise<Response> {
  const target = upstreamUrl(request)
  if (!target) return json(404, { error: 'Route not proxied' })

  let res: Response
  try {
    res = await fetch(target.url, {
      headers: { accept: 'application/json' },
      signal: AbortSignal.timeout(TIMEOUT_MS),
    })
  } catch {
    return json(504, { error: 'deadlock-api did not respond' })
  }

  if (!res.ok) {
    const retryAfter = res.headers.get('retry-after')
    const detail = (await res.text().catch(() => '')).slice(0, 200)
    return json(res.status, { error: `deadlock-api ${res.status}`, detail }, retryAfter ? { 'retry-after': retryAfter } : {})
  }

  return new Response(res.body, {
    status: 200,
    headers: {
      'content-type': res.headers.get('content-type') ?? 'application/json',
      // Browser: 5 min (matches the in-app cache). Vercel CDN: TTL, then serve stale while refreshing.
      'cache-control': 'public, max-age=300',
      // stale-if-error: keep serving the last good copy while deadlock-api returns 5xx.
      'cdn-cache-control': `public, s-maxage=${target.ttl}, stale-while-revalidate=${STALE_S}, stale-if-error=${STALE_IF_ERROR_S}`,
    },
  })
}
