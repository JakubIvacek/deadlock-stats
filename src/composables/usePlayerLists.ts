import { computed, ref } from 'vue'
import { storage } from '../api/cache'
import type { PlayerProfile } from '../types/deadlock'
import { rankLabel } from '../utils/rank'

/** What a list entry keeps so it can render without fetching the profile. */
export interface PlayerSnapshot {
  accountId: number
  name: string
  avatarUrl: string | null
  rankLabel: string | null
  rankImageUrl: string | null
  savedAt: number
}

export const MAX_FAVORITES = 50
export const MAX_RECENTS = 8
export const FAVORITES_KEY = 'deadlock:players:favorites:v1'
export const RECENTS_KEY = 'deadlock:players:recents:v1'

const MAX_ACCOUNT_ID = 0xffffffff
const MAX_NAME_LENGTH = 80

const isUrl = (v: unknown): v is string => typeof v === 'string' && /^https?:\/\//i.test(v) && v.length < 500
const strOrNull = (v: unknown, max = 100): string | null => (typeof v === 'string' && v.length <= max ? v : null)

/** Returns a clean snapshot or null for anything malformed. */
export function parseSnapshot(raw: unknown): PlayerSnapshot | null {
  if (!raw || typeof raw !== 'object') return null
  const r = raw as Record<string, unknown>
  const id = r.accountId
  if (typeof id !== 'number' || !Number.isInteger(id) || id < 1 || id > MAX_ACCOUNT_ID) return null
  if (typeof r.name !== 'string' || !r.name.trim()) return null
  const savedAt = typeof r.savedAt === 'number' && Number.isFinite(r.savedAt) ? r.savedAt : 0
  return {
    accountId: id,
    name: r.name.slice(0, MAX_NAME_LENGTH),
    avatarUrl: isUrl(r.avatarUrl) ? r.avatarUrl : null,
    rankLabel: strOrNull(r.rankLabel),
    rankImageUrl: isUrl(r.rankImageUrl) ? r.rankImageUrl : null,
    savedAt,
  }
}

function readList(key: string, max: number): PlayerSnapshot[] {
  try {
    const raw = storage()?.getItem(key)
    if (!raw) return []
    const parsed: unknown = JSON.parse(raw)
    if (!Array.isArray(parsed)) return []
    const seen = new Set<number>()
    const out: PlayerSnapshot[] = []
    for (const item of parsed) {
      const s = parseSnapshot(item)
      if (!s || seen.has(s.accountId)) continue
      seen.add(s.accountId)
      out.push(s)
      if (out.length >= max) break
    }
    return out
  } catch {
    return []
  }
}

/** Best effort, like the asset cache: quota or privacy-mode errors leave the in-memory list working. */
function writeList(key: string, list: readonly PlayerSnapshot[]): void {
  try {
    storage()?.setItem(key, JSON.stringify(list))
  } catch {
    /* storage full or unavailable */
  }
}

const favorites = ref<readonly PlayerSnapshot[]>(readList(FAVORITES_KEY, MAX_FAVORITES))
const recents = ref<readonly PlayerSnapshot[]>(readList(RECENTS_KEY, MAX_RECENTS))

if (typeof window !== 'undefined') {
  // Other tabs: the storage event only fires for changes made elsewhere.
  window.addEventListener('storage', (e) => {
    if (e.key === null || e.key === FAVORITES_KEY) favorites.value = readList(FAVORITES_KEY, MAX_FAVORITES)
    if (e.key === null || e.key === RECENTS_KEY) recents.value = readList(RECENTS_KEY, MAX_RECENTS)
  })
}

export function snapshotOf(profile: PlayerProfile): PlayerSnapshot {
  return {
    accountId: profile.accountId,
    name: profile.name,
    avatarUrl: profile.avatarUrl,
    rankLabel: profile.rank ? rankLabel(profile.rank) : null,
    rankImageUrl: profile.rank?.imageUrl ?? null,
    savedAt: Date.now(),
  }
}

function setFavorites(next: readonly PlayerSnapshot[]) {
  favorites.value = next
  writeList(FAVORITES_KEY, next)
}

function setRecents(next: readonly PlayerSnapshot[]) {
  recents.value = next
  writeList(RECENTS_KEY, next)
}

/** Reactive favorites and recently viewed players, shared by every component and synced across tabs. */
export function usePlayerLists() {
  const favoriteIds = computed(() => new Set(favorites.value.map((p) => p.accountId)))
  const isFavorite = (accountId: number) => favoriteIds.value.has(accountId)
  const favoritesFull = computed(() => favorites.value.length >= MAX_FAVORITES)

  /** Adds or removes. Returns false only when adding is refused because the list is full. */
  function toggleFavorite(snap: PlayerSnapshot): boolean {
    if (isFavorite(snap.accountId)) {
      setFavorites(favorites.value.filter((p) => p.accountId !== snap.accountId))
      return true
    }
    if (favoritesFull.value) return false
    setFavorites([snap, ...favorites.value])
    return true
  }

  function removeFavorite(accountId: number) {
    setFavorites(favorites.value.filter((p) => p.accountId !== accountId))
  }

  /** Newest first, deduplicated, capped. Also refreshes the snapshot of a saved favorite. */
  function recordRecent(snap: PlayerSnapshot) {
    setRecents([snap, ...recents.value.filter((p) => p.accountId !== snap.accountId)].slice(0, MAX_RECENTS))
    if (isFavorite(snap.accountId)) setFavorites(favorites.value.map((p) => (p.accountId === snap.accountId ? { ...snap, savedAt: p.savedAt } : p)))
  }

  function removeRecent(accountId: number) {
    setRecents(recents.value.filter((p) => p.accountId !== accountId))
  }

  function clearRecents() {
    setRecents([])
  }

  /** Favorites first, then recents, without duplicates. */
  const known = computed(() => {
    const seen = new Set<number>()
    return [...favorites.value, ...recents.value].filter((p) => !seen.has(p.accountId) && seen.add(p.accountId))
  })

  return { favorites, recents, known, isFavorite, favoritesFull, toggleFavorite, removeFavorite, recordRecent, removeRecent, clearRecents }
}
