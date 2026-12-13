import type { Patch } from '../types/deadlock'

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

/** Newest patch first, by TITLE date. Entries without a parseable date are dropped. */
export function sortPatches(raw: { title: string; link?: string }[]): Patch[] {
  return raw
    .flatMap((p) => {
      const date = parsePatchTitleDate(p.title)
      return date ? [{ title: p.title, date, url: p.link ?? '' }] : []
    })
    .sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : 0))
}
