/**
 * Asset trimming: drops the megabytes of fields we never read, so the localStorage
 * asset cache stays small and fixtures stay compact. Pure (no env access), also used
 * by scripts/make-fixtures.mjs. Keep imports type-only.
 */
import type { TipProp, TipSection, TipSeg } from '../types/deadlock'
import { parseRichText } from '../utils/richText.ts'
import { trimAbilityTip } from './trimAbilities.ts'
import type { RawHero, RawItem, RawItemTip, RawRank } from '../types/raw'

type Loose = Record<string, unknown>

const str = (v: unknown): string | undefined => (typeof v === 'string' ? v : undefined)

export function trimHeroes(raw: unknown): RawHero[] {
  return (raw as Loose[]).map((h) => {
    const images = (h.images ?? {}) as Loose
    const items = (h.items ?? {}) as Record<string, string>
    const signatures: Record<string, string> = {}
    for (const k of ['signature1', 'signature2', 'signature3', 'signature4']) {
      if (typeof items[k] === 'string') signatures[k] = items[k]
    }
    return {
      id: h.id as number,
      name: h.name as string,
      player_selectable: h.player_selectable as boolean | undefined,
      disabled: h.disabled as boolean | undefined,
      in_development: h.in_development as boolean | undefined,
      images: {
        icon_image_small_webp: str(images.icon_image_small_webp),
        icon_image_small: str(images.icon_image_small),
        icon_hero_card_webp: str(images.icon_hero_card_webp),
        icon_hero_card: str(images.icon_hero_card),
      },
      items: signatures,
    }
  })
}

/** Rich-text segments -> tooltip segments: line breaks become "\n" inside plain text. */
export function parseTipText(html: unknown): TipSeg[] {
  if (typeof html !== 'string') return []
  const out: TipSeg[] = []
  for (const seg of parseRichText(html)) {
    const text = seg.br ? '\n' : seg.text
    const hl = !seg.br && seg.highlight
    const last = out[out.length - 1]
    if (last && !!last.hl === hl) last.text += text
    else out.push(hl ? { text, hl: true } : { text })
  }
  return out
}

interface RawProp {
  value?: unknown
  label?: unknown
  postfix?: unknown
  prefix?: unknown
  display_units?: unknown
  disable_value?: unknown
}

/** Speeds are stored in "m"; the game shows them as m/s (some lack display_units, e.g. Sprint Speed). */
const isSpeed = (p: RawProp, label: string): boolean => p.display_units === 'EDisplayUnit_MetersPerSecond' || /\bspeed\b/i.test(label)

/** "+20%", "15.0m", "-1.0 s"; null when empty, zero or disabled. */
export function formatTipProp(p: RawProp | undefined): TipProp | null {
  if (!p || (typeof p.value !== 'string' && typeof p.value !== 'number')) return null
  const label = str(p.label)?.trim()
  if (!label) return null
  let v = String(p.value).trim()
  const n = parseFloat(v)
  if (v === '' || n === 0) return null
  if (p.disable_value !== undefined && v === String(p.disable_value)) return null
  const raw = str(p.postfix) ?? (/^-?[\d.]+m$/.test(v) ? 'm' : '')
  const post = raw.trim() === 'm' && isSpeed(p, label) ? ' m/s' : raw
  const bare = raw.trim()
  if (bare && v.endsWith(bare) && /\d/.test(v.slice(0, -bare.length).slice(-1))) v = v.slice(0, -bare.length)
  const sign = p.prefix === '{s:sign}' || p.prefix === '+'
  if (sign && n > 0 && !/^[+-]/.test(v)) v = `+${v}`
  return { label, value: `${v}${post}` }
}

const names = (v: unknown): string[] => (Array.isArray(v) ? v.filter((x): x is string => typeof x === 'string') : [])

function trimTip(i: Loose, up: number[]): RawItemTip | undefined {
  const props = (i.properties ?? {}) as Record<string, RawProp>
  const desc = (i.description ?? {}) as Loose
  const isActive = i.is_active_item === true
  const sections: TipSection[] = []
  for (const sec of (Array.isArray(i.tooltip_sections) ? i.tooltip_sections : []) as Loose[]) {
    const raw = str(sec.section_type)
    const kind: TipSection['kind'] = raw === 'innate' || raw === 'passive' || raw === 'active' ? raw : isActive ? 'active' : 'passive'
    const text: TipSeg[] = []
    const seen = new Set<string>()
    const out: TipProp[] = []
    const add = (name: string, key: boolean) => {
      if (seen.has(name)) return
      seen.add(name)
      if (kind === 'active' && name === 'AbilityCooldown') return
      const f = formatTipProp(props[name])
      if (f) out.push(key ? { ...f, key: true } : f)
    }
    for (const a of (Array.isArray(sec.section_attributes) ? sec.section_attributes : []) as Loose[]) {
      const t = parseTipText(a.loc_string)
      if (t.length) {
        if (text.length) text.push({ text: '\n' })
        text.push(...t)
      }
      const imp = [...names(a.important_properties), ...((Array.isArray(a.important_properties_with_icon) ? a.important_properties_with_icon : []) as Loose[]).flatMap((x) => str(x.name) ?? [])]
      for (const n of names(a.elevated_properties)) add(n, true)
      for (const n of imp) add(n, true)
      for (const n of names(a.properties)) add(n, false)
    }
    if (kind === 'innate') for (const p of out) p.key = undefined
    const cooldown = kind === 'active' ? formatTipProp(props.AbilityCooldown)?.value : undefined
    if (text.length || out.length) sections.push({ kind, text, props: out, ...(cooldown ? { cooldown } : {}) })
  }
  const body = sections.find((s) => s.kind !== 'innate')
  const fallback = parseTipText(desc.desc)
  if (fallback.length && !sections.some((s) => s.kind !== 'innate' && s.text.length)) {
    if (body) body.text = fallback
    else sections.push({ kind: isActive ? 'active' : 'passive', text: fallback, props: [] })
  }
  return sections.length || up.length ? { sections, up } : undefined
}

const isTrimmedTip = (v: unknown): v is RawItemTip => typeof v === 'object' && v !== null && Array.isArray((v as RawItemTip).sections)

export function trimItems(raw: unknown): RawItem[] {
  const all = raw as Loose[]
  const parents = new Map<string, number[]>()
  for (const i of all) {
    if (i.type !== 'upgrade' || i.disabled === true || i.shopable === false) continue
    for (const c of names(i.component_items)) parents.set(c, [...(parents.get(c) ?? []), i.id as number])
  }
  return all
    .filter((i) => i.type === 'upgrade' || i.type === 'ability')
    .map((i) => {
      const base: RawItem = {
        type: i.type as RawItem['type'],
        id: i.id as number,
        class_name: i.class_name as string,
        name: i.name as string,
        image_webp: str(i.image_webp),
        image: str(i.image),
      }
      if (i.type === 'ability') {
        const abilityTip = trimAbilityTip(i)
        if (abilityTip) base.abilityTip = abilityTip
      }
      if (i.type === 'upgrade') {
        base.shop_image_webp = str(i.shop_image_webp)
        base.shop_image = str(i.shop_image)
        base.item_slot_type = str(i.item_slot_type)
        base.item_tier = i.item_tier as number | undefined
        base.cost = i.cost as number | undefined
        base.shopable = i.shopable as boolean | undefined
        // already-trimmed input (offline fixtures are re-trimmed on load) passes through unchanged
        const tip = isTrimmedTip(i.tip) ? i.tip : trimTip(i, parents.get(i.class_name as string) ?? [])
        if (tip) base.tip = tip
      }
      return base
    })
}

export function trimRanks(raw: unknown): RawRank[] {
  return (raw as { tier: number; name: string; images?: Record<string, string> }[]).map((r) => {
    const images: Record<string, string> = {}
    for (const [k, v] of Object.entries(r.images ?? {})) {
      if (k === 'small_webp' || k === 'large_webp' || /^small_subrank\d_webp$/.test(k)) images[k] = v
    }
    return { tier: r.tier, name: r.name, images }
  })
}
