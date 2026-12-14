export const MINUTE_MS = 60_000
/** Analytics and player data. */
export const DATA_TTL_MS = 5 * MINUTE_MS
/** Static assets (heroes, items, ranks): change only on game patches. */
export const ASSET_TTL_MS = 24 * 60 * MINUTE_MS
/** Bump to invalidate every persisted asset entry. */
export const ASSET_CACHE_VERSION = 2

interface Entry {
  expires: number
  data: unknown
}

const memory = new Map<string, Entry>()
const inFlight = new Map<string, Promise<unknown>>()

export function memoryGet<T>(key: string): T | undefined {
  const hit = memory.get(key)
  if (!hit) return undefined
  if (hit.expires <= Date.now()) {
    memory.delete(key)
    return undefined
  }
  // refresh recency (Map keeps insertion order)
  memory.delete(key)
  memory.set(key, hit)
  return hit.data as T
}

/** Hard cap on cached keys; least recently used entries go first. */
const MAX_ENTRIES = 200

export function memorySet(key: string, data: unknown, ttlMs: number): void {
  const now = Date.now()
  for (const [k, e] of memory) if (e.expires <= now) memory.delete(k)
  memory.delete(key)
  memory.set(key, { expires: now + ttlMs, data })
  while (memory.size > MAX_ENTRIES) memory.delete(memory.keys().next().value as string)
}

/** Share one pending promise between concurrent callers with the same key. */
export function dedupe<T>(key: string, start: () => Promise<T>): Promise<T> {
  const pending = inFlight.get(key)
  if (pending) return pending as Promise<T>
  const p = start().finally(() => inFlight.delete(key))
  inFlight.set(key, p)
  return p
}

/** localStorage, or null when unavailable (private mode, SSR). */
export function storage(): Storage | null {
  try {
    return typeof localStorage === 'undefined' ? null : localStorage
  } catch {
    return null
  }
}

const storageKey = (name: string) => `deadlock:asset:v${ASSET_CACHE_VERSION}:${name}`

export function persistedGet<T>(name: string): T | undefined {
  const ls = storage()
  if (!ls) return undefined
  const key = storageKey(name)
  try {
    const raw = ls.getItem(key)
    if (!raw) return undefined
    const parsed = JSON.parse(raw) as { expires: number; data: T }
    if (parsed.expires > Date.now()) return parsed.data
    ls.removeItem(key)
  } catch {
    ls.removeItem(key)
  }
  return undefined
}

/** Best effort: quota errors are ignored (memory cache still works). */
export function persistedSet(name: string, data: unknown, ttlMs: number): void {
  try {
    storage()?.setItem(storageKey(name), JSON.stringify({ expires: Date.now() + ttlMs, data }))
  } catch {
    /* storage full or unavailable: the in-memory cache is enough */
  }
}
