/** Number and date formatting helpers. Rates are fractions 0..1. */

const MINUS = '−'

/** One-decimal signed points; a difference that rounds to zero has no sign. */
function signedPts(d: number): string {
  const text = Math.abs(d).toFixed(1)
  if (Number(text) === 0) return text
  return `${d >= 0 ? '+' : MINUS}${text}`
}

export function pct(frac: number, digits = 1): string {
  return `${(frac * 100).toFixed(digits)}%`
}

export function num(n: number): string {
  return Math.round(n).toLocaleString('en-US')
}

/** 1234 -> "1.2k", 1_234_567 -> "1.23M". */
export function compact(n: number): string {
  if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(2)}M`
  if (n >= 1000) return `${(n / 1000).toFixed(1)}k`
  return String(Math.round(n))
}

/** Signed difference from 50% in percentage points, e.g. "+2.4" / "−1.1". */
export function deltaPts(frac: number): string {
  return signedPts((frac - 0.5) * 100)
}

/** Signed difference between two rates in percentage points, e.g. "+0.4" / "\u22120.2". */
export function deltaVs(frac: number, baseline: number): string {
  return signedPts((frac - baseline) * 100)
}

/** 1500 seconds -> "25:00"; 3725 -> "1:02:05". */
export function duration(totalS: number): string {
  const s = Math.max(0, Math.round(totalS))
  const h = Math.floor(s / 3600)
  const m = Math.floor((s % 3600) / 60)
  const sec = s % 60
  const ss = String(sec).padStart(2, '0')
  return h > 0 ? `${h}:${String(m).padStart(2, '0')}:${ss}` : `${m}:${ss}`
}

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

/** ISO "2026-12-03" -> "Dec 3, 2026" (no timezone drift). */
export function isoDate(iso: string): string {
  const [y, m, d] = iso.split('-').map(Number)
  if (!y || !m || !d) return iso
  return `${MONTHS[m - 1]} ${d}, ${y}`
}

/** Unix seconds -> "Dec 3, 2026" (UTC). */
export function unixDate(sec: number): string {
  const d = new Date(sec * 1000)
  return `${MONTHS[d.getUTCMonth()]} ${d.getUTCDate()}, ${d.getUTCFullYear()}`
}

/** Unix seconds -> "Dec 3, 14:22" (UTC). */
export function unixDateTime(sec: number): string {
  const d = new Date(sec * 1000)
  const hh = String(d.getUTCHours()).padStart(2, '0')
  const mm = String(d.getUTCMinutes()).padStart(2, '0')
  return `${MONTHS[d.getUTCMonth()]} ${d.getUTCDate()}, ${hh}:${mm}`
}

const RELATIVE_UNITS: [number, Intl.RelativeTimeFormatUnit][] = [
  [31_536_000, 'year'],
  [2_592_000, 'month'],
  [604_800, 'week'],
  [86_400, 'day'],
  [3600, 'hour'],
  [60, 'minute'],
]

/** Unix seconds -> "3 days ago" in the given locale. `nowMs` is injectable for tests. */
export function relativeDate(sec: number, locale = 'en', nowMs: number = Date.now()): string {
  const diff = Math.max(0, Math.round((nowMs - sec * 1000) / 1000))
  const rtf = new Intl.RelativeTimeFormat(locale, { numeric: 'auto' })
  for (const [size, unit] of RELATIVE_UNITS) {
    if (diff >= size) return rtf.format(-Math.floor(diff / size), unit)
  }
  return rtf.format(0, 'second')
}

/** (kills + assists) / deaths, deaths floored at 1. */
export function kda(kills: number, deaths: number, assists: number): number {
  return (kills + assists) / Math.max(1, deaths)
}

/** Seconds until retry -> "1 minute" / "45 seconds" in the given locale. */
export function waitLabel(seconds: number, locale = 'en'): string {
  const long = seconds >= 90
  return new Intl.NumberFormat(locale, { style: 'unit', unit: long ? 'minute' : 'second', unitDisplay: 'long' }).format(
    long ? Math.round(seconds / 60) : Math.max(1, Math.round(seconds)),
  )
}
