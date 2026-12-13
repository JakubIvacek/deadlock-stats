/** Offset between SteamID64 and the 32-bit account id used by deadlock-api. */
export const STEAM_ID64_BASE = 76561197960265728n
const MAX_ACCOUNT_ID = 0xffffffffn
export const MAX_QUERY_LENGTH = 100

export type ParsedQuery =
  | { kind: 'account'; accountId: number }
  | { kind: 'name'; query: string }
  | { kind: 'invalid'; reason: string }

/** SteamID64 -> 32-bit account id, or null if out of range. */
export function steamId64ToAccountId(id: bigint): number | null {
  const v = id - STEAM_ID64_BASE
  return v > 0n && v <= MAX_ACCOUNT_ID ? Number(v) : null
}

/**
 * Classify a search box value: 32-bit account id, SteamID64, steamcommunity
 * /profiles/<id> URL, or a persona name. Vanity URLs (/id/<name>) fall back to a name search.
 */
export function parseSearchInput(input: string): ParsedQuery {
  const q = input.trim()
  if (!q) return { kind: 'invalid', reason: 'Empty query' }
  if (q.length > MAX_QUERY_LENGTH) return { kind: 'invalid', reason: 'Query too long' }

  const profile = /steamcommunity\.com\/profiles\/(\d{17})/i.exec(q)
  const vanity = /steamcommunity\.com\/id\/([^/?#\s]+)/i.exec(q)
  const digits = profile ? profile[1] : /^\d{1,20}$/.test(q) ? q : null

  if (digits) {
    const n = BigInt(digits)
    if (n >= STEAM_ID64_BASE) {
      const id = steamId64ToAccountId(n)
      return id ? { kind: 'account', accountId: id } : { kind: 'invalid', reason: 'SteamID64 out of range' }
    }
    if (n > 0n && n <= MAX_ACCOUNT_ID) return { kind: 'account', accountId: Number(n) }
    if (!profile && n === 0n) return { kind: 'invalid', reason: 'Invalid account id' }
  }
  if (profile) return { kind: 'invalid', reason: 'Invalid SteamID64' }
  return { kind: 'name', query: vanity ? decodeURIComponent(vanity[1]) : q }
}
