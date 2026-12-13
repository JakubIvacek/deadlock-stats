import { getHomeData } from '../api'
import type { HomeData } from '../types/deadlock'

const TTL_MS = 5 * 60 * 1000

let cached: { promise: Promise<HomeData>; at: number } | null = null

/** Memoised home payload for the home page. Cached for 5 minutes; `force` bypasses the cache; a rejection clears it. */
export function loadHomeData(force = false): Promise<HomeData> {
  if (!force && cached && Date.now() - cached.at < TTL_MS) return cached.promise
  const entry = { at: Date.now(), promise: getHomeData() }
  entry.promise.catch(() => {
    if (cached === entry) cached = null
  })
  cached = entry
  return entry.promise
}
