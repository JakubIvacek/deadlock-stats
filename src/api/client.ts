import { API_BASE, DATA_MODE, META_BASE, META_ROUTE } from '../config'
import { ApiError } from '../types/deadlock'
import {
  ASSET_TTL_MS,
  DATA_TTL_MS,
  dedupe,
  memoryGet,
  memorySet,
  persistedGet,
  persistedSet,
} from './cache'

const FETCH_TIMEOUT_MS = 25_000
const MAX_CONCURRENT = 6
/** Longest Retry-After we are willing to wait for before the single automatic retry. */
const MAX_RETRY_WAIT_S = 5
const DEFAULT_RETRY_WAIT_S = 1
const RETRY_STATUSES = new Set([429, 503])
const RETRY_AFTER_STATUSES = new Set([429, 503, 504])

export type QueryValue = string | number | boolean | readonly (string | number)[] | null | undefined
export type Query = Record<string, QueryValue>

export function buildPath(path: string, query: Query = {}): string {
  const params = Object.keys(query)
    .sort()
    .flatMap((k) => {
      const v = query[k]
      if (v === undefined || v === null) return []
      const value = Array.isArray(v) ? v.join(',') : String(v)
      return [`${encodeURIComponent(k)}=${encodeURIComponent(value).replace(/%2C/g, ',')}`]
    })
  return params.length ? `${path}?${params.join('&')}` : path
}

// --- concurrency limiter ---

let active = 0
const waiting: (() => void)[] = []

async function withSlot<T>(task: () => Promise<T>): Promise<T> {
  if (active >= MAX_CONCURRENT) await new Promise<void>((resolve) => waiting.push(resolve))
  active++
  try {
    return await task()
  } finally {
    active--
    waiting.shift()?.()
  }
}

// --- HTTP ---

function parseRetryAfter(header: string | null): number | null {
  if (!header) return null
  const seconds = Number(header)
  if (Number.isFinite(seconds)) return Math.max(0, seconds)
  const date = Date.parse(header)
  return Number.isNaN(date) ? null : Math.max(0, Math.ceil((date - Date.now()) / 1000))
}

const sleep = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms))

async function fetchOnce(url: string): Promise<Response> {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), FETCH_TIMEOUT_MS)
  try {
    return await fetch(url, { signal: controller.signal, headers: { accept: 'application/json' } })
  } catch (e) {
    if (e instanceof DOMException && e.name === 'AbortError') {
      throw new ApiError(`deadlock-api did not respond within ${FETCH_TIMEOUT_MS / 1000}s`, 408)
    }
    throw new ApiError(e instanceof Error ? e.message : 'Network error', 0)
  } finally {
    clearTimeout(timer)
  }
}

async function toApiError(res: Response, path: string): Promise<ApiError> {
  const retryAfter = RETRY_AFTER_STATUSES.has(res.status) ? parseRetryAfter(res.headers.get('retry-after')) : null
  let detail = ''
  try {
    detail = (await res.text()).slice(0, 200)
  } catch {
    /* body unreadable: status is enough */
  }
  const route = path.split('?')[0]
  return new ApiError(`deadlock-api ${res.status} ${route}${detail ? `: ${detail}` : ''}`, res.status, retryAfter)
}

/**
 * Meta routes try the cached proxy first. deadlock-api times out some heavy analytics
 * queries from the proxy's data-centre IPs (Cloudflare 504), so a proxy 5xx or network
 * failure falls back to calling deadlock-api directly from the browser. So does a 429:
 * rate limits are per IP (match metadata not yet in deadlock-api's store comes from Steam
 * at 3 req/h per IP), and the proxy's one IP is shared by every visitor.
 */
async function fetchPreferProxy(path: string): Promise<Response> {
  const direct = `${API_BASE}${path}`
  if (!META_ROUTE.test(path) || META_BASE === API_BASE) return fetchOnce(direct)
  try {
    const res = await fetchOnce(`${META_BASE}${path}`)
    if (res.status < 500 && res.status !== 429) return res
  } catch {
    /* proxy unreachable: fall through to the direct call */
  }
  return fetchOnce(direct)
}

async function requestLive<T>(path: string): Promise<T> {
  const url = `${API_BASE}${path}`
  return withSlot(async () => {
    let res = await fetchPreferProxy(path)
    if (!res.ok && RETRY_STATUSES.has(res.status)) {
      const wait = parseRetryAfter(res.headers.get('retry-after')) ?? DEFAULT_RETRY_WAIT_S
      if (wait <= MAX_RETRY_WAIT_S) {
        await sleep(wait * 1000)
        res = await fetchOnce(url)
      }
    }
    if (!res.ok) throw await toApiError(res, path)
    try {
      return (await res.json()) as T
    } catch {
      throw new ApiError(`deadlock-api returned invalid JSON for ${path.split('?')[0]}`, res.status)
    }
  })
}

async function requestFixture<T>(path: string): Promise<T> {
  const { fixtureResponse } = await import('./fixtures')
  return fixtureResponse<T>(path)
}

const transport = <T>(path: string): Promise<T> => (DATA_MODE === 'fixtures' ? requestFixture<T>(path) : requestLive<T>(path))

/** GET JSON with in-memory TTL cache (default 5 min) and in-flight de-duplication. */
export function getJson<T>(path: string, query: Query = {}, ttlMs: number = DATA_TTL_MS): Promise<T> {
  const full = buildPath(path, query)
  const hit = memoryGet<T>(full)
  if (hit !== undefined) return Promise.resolve(hit)
  return dedupe(full, async () => {
    const data = await transport<T>(full)
    memorySet(full, data, ttlMs)
    return data
  })
}

/**
 * Like getJson, but only the trimmed result is cached: for large responses where the
 * app reads a small part (match metadata is ~1 MB, the mapper needs a few KB).
 */
export function getJsonTrimmed<TRaw, T>(path: string, trim: (raw: TRaw) => T, ttlMs: number = DATA_TTL_MS): Promise<T> {
  const key = `trim:${path}`
  const hit = memoryGet<T>(key)
  if (hit !== undefined) return Promise.resolve(hit)
  return dedupe(key, async () => {
    const data = trim(await transport<TRaw>(path))
    memorySet(key, data, ttlMs)
    return data
  })
}

/**
 * Static asset: memory (24h) -> localStorage (24h, versioned) -> network.
 * `trim` shrinks the payload before it is cached/persisted.
 */
export function getAsset<TRaw, T>(name: string, path: string, trim: (raw: TRaw) => T): Promise<T> {
  const key = `asset:${name}`
  const mem = memoryGet<T>(key)
  if (mem !== undefined) return Promise.resolve(mem)
  return dedupe(key, async () => {
    const stored = DATA_MODE === 'fixtures' ? undefined : persistedGet<T>(name)
    if (stored !== undefined) {
      memorySet(key, stored, ASSET_TTL_MS)
      return stored
    }
    const data = trim(await transport<TRaw>(path))
    memorySet(key, data, ASSET_TTL_MS)
    if (DATA_MODE !== 'fixtures') persistedSet(name, data, ASSET_TTL_MS)
    return data
  })
}
