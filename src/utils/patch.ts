import type { Patch, StatsWindow } from '../types/deadlock'

const TITLE_DATE = /(\d{1,2})-(\d{1,2})-(\d{4})/
const DAY_S = 86_400
const DAY_MS = DAY_S * 1000

/**
 * "09-29-2026" / "08-22-2026 Update" -> "2026-09-29" (MM-DD-YYYY in the TITLE).
 * Never use the forum pub_date: old patches were reposted with wrong dates.
 */
export function parsePatchTitleDate(title: string): string | null {
  const m = TITLE_DATE.exec(title)
  if (!m) return null
  const month = Number(m[1])
  const day = Number(m[2])
  const year = Number(m[3])
  const ms = Date.UTC(year, month - 1, day)
  const d = new Date(ms)
  if (d.getUTCFullYear() !== year || d.getUTCMonth() !== month - 1 || d.getUTCDate() !== day) return null
  return d.toISOString().slice(0, 10)
}

/** Unix seconds at 00:00 UTC of an ISO date (YYYY-MM-DD). */
export function isoDateToUnix(date: string): number {
  return Math.floor(Date.parse(`${date}T00:00:00Z`) / 1000)
}

/** Whole days between an ISO date and `nowMs`, never negative. */
export function daysSince(date: string, nowMs: number = Date.now()): number {
  return Math.max(0, Math.floor((nowMs - isoDateToUnix(date) * 1000) / DAY_MS))
}

/** Steam posts titled like a gameplay update ("Halloween 2026 + Gameplay Update"). Others are events/news. */
const UPDATE_TITLE = /update/i
const MINOR_TITLE = /minor/i
/** The API's analytics default: the last 30 days. */
export const DEFAULT_WINDOW_DAYS = 30

interface RawPatchLike {
  title: string
  link?: string
  pub_date?: string
  source?: string
}

const isMinor = (p: RawPatchLike): boolean =>
  MINOR_TITLE.test(p.title) || (p.source === 'steam' && !UPDATE_TITLE.test(p.title))

/** Patch date: the TITLE date when present; else the Steam post date (forum dates are unreliable reposts). */
function patchDate(p: RawPatchLike): string | null {
  const fromTitle = parsePatchTitleDate(p.title)
  if (fromTitle) return fromTitle
  if (p.source !== 'steam' || !p.pub_date) return null
  const ms = Date.parse(p.pub_date)
  return Number.isNaN(ms) ? null : new Date(ms).toISOString().slice(0, 10)
}

/**
 * Newest patch first. Accepts /v1/patches (forum only) and /v2/patches (forum + Steam news).
 * Every Steam post is listed (events like "Holiday Greetings from NYC" included); entries without a date are dropped.
 * Minor updates and Steam posts not titled as an update count as `minor`: they never start a stats window.
 * The same date from both sources is kept once (forum first: it links the full notes).
 */
export function sortPatches(raw: readonly RawPatchLike[]): Patch[] {
  const seen = new Set<string>()
  return raw
    .flatMap((p) => {
      const date = patchDate(p)
      return date ? [{ title: p.title.trim(), date, url: p.link ?? '', minor: isMinor(p), forum: p.source !== 'steam' }] : []
    })
    .sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : Number(b.forum) - Number(a.forum)))
    .filter((p) => {
      const key = `${p.date}|${p.minor}`
      if (seen.has(key)) return false
      seen.add(key)
      return true
    })
    .map(({ title, date, url, minor }) => ({ title, date, url, minor }))
}

/**
 * Stats cover the latest gameplay (non-minor) patch when it is younger than the API's
 * default window; otherwise the API's rolling 30 days. Leaving the timestamp out on purpose:
 * default-window queries are precomputed upstream, custom long windows time out (Cloudflare 504).
 */
export function statsWindow(patches: readonly Patch[], nowMs: number = Date.now()): StatsWindow {
  const major = patches.find((p) => !p.minor)
  const defaultSince = new Date(nowMs - DEFAULT_WINDOW_DAYS * DAY_MS).toISOString().slice(0, 10)
  if (major && major.date > defaultSince) return { since: major.date, fromPatch: true }
  return { since: defaultSince, fromPatch: false }
}
