/**
 * Ability tooltip trimming: raw /v1/assets/items entry (type 'ability') -> compact AbilityTip.
 * Pure (also run by scripts/make-fixtures.mjs). Text is plain segments, never HTML.
 */
import type { AbilityStat, AbilityTip } from '../types/deadlock'
import { parseRichText } from '../utils/richText.ts'

type Loose = Record<string, unknown>

interface RawProp {
  value?: unknown
  label?: unknown
  postfix?: unknown
  prefix?: unknown
  display_units?: unknown
  disable_value?: unknown
  scale_function?: { stat_scale?: unknown; specific_stat_scale_type?: unknown }
}

const str = (v: unknown): string | undefined => (typeof v === 'string' ? v : undefined)
const list = (v: unknown): Loose[] => (Array.isArray(v) ? (v as Loose[]) : [])
const TIP_TYPES = new Set(['signature', 'ultimate'])
const MIN_SPIRIT_SCALE = 0.1
const MAX_DECIMALS = 2
const SPEED_UNIT = 'm/s'
/** Melee-scaled damage stores a placeholder value; the real amount is stat_scale x the hero's melee damage. */
const MELEE_SCALES: Record<string, string> = { ELightMeleeDamage: 'Light Melee', EHeavyMeleeDamage: 'Heavy Melee' }
const PERCENT = 100

/** Compact number: 13.3333 -> "13.33", 45 -> "45". */
function fmtNum(n: number): string {
  return String(parseFloat(n.toFixed(MAX_DECIMALS)))
}

/** Unit for a property: "m/s" for speeds, else the trimmed postfix. */
function unitOf(p: RawProp | undefined): string {
  const post = (str(p?.postfix) ?? '').trim()
  return p?.display_units === 'EDisplayUnit_MetersPerSecond' && post === 'm' ? SPEED_UNIT : post
}

/** "40" + "s" -> "40s"; "+60" + "%" -> "+60%". Null for empty or zero values. */
function formatStat(p: RawProp | undefined, label?: string): AbilityStat | null {
  if (!p || (typeof p.value !== 'string' && typeof p.value !== 'number')) return null
  const name = (label ?? str(p.label))?.trim()
  const n = parseFloat(String(p.value))
  if (!name || !Number.isFinite(n) || n === 0) return null
  if (p.disable_value !== undefined && String(p.value) === String(p.disable_value)) return null
  const melee = MELEE_SCALES[str(p.scale_function?.specific_stat_scale_type) ?? '']
  const meleeScale = p.scale_function?.stat_scale
  if (melee && typeof meleeScale === 'number' && meleeScale > 0) return { label: `${name} (${melee})`, value: `${fmtNum(meleeScale * PERCENT)}%` }
  const sign = p.prefix === '{s:sign}' || p.prefix === '+'
  const unit = unitOf(p)
  return { label: name, value: `${sign && n > 0 ? '+' : ''}${fmtNum(n)}${unit === SPEED_UNIT ? ' ' : ''}${unit}` }
}

function spiritScale(p: RawProp | undefined): string | undefined {
  const f = p?.scale_function
  const n = typeof f?.stat_scale === 'number' ? f.stat_scale : NaN
  return f?.specific_stat_scale_type === 'ETechPower' && n >= MIN_SPIRIT_SCALE ? `x${n.toFixed(2)}` : undefined
}

/** "+45 Damage Per Second" from one property upgrade; null when the property has no label. */
function upgradeLine(u: Loose, props: Record<string, RawProp>): { label: string; line: string } | null {
  const p = props[str(u.name) ?? '']
  const label = str(p?.label)?.trim()
  const n = parseFloat(String(u.bonus))
  if (!label || !Number.isFinite(n) || n === 0) return null
  const unit = unitOf(p)
  return { label, line: `${n > 0 ? '+' : ''}${fmtNum(n)}${unit === SPEED_UNIT ? ' ' : ''}${unit} ${label}` }
}

/** Lines of the API's own tier text (description.t1_desc..t3_desc), split on line breaks; [] when absent. */
function tierDescLines(desc: Loose, tier: number): string[] {
  const lines: string[] = ['']
  for (const seg of parseRichText(str(desc[`t${tier}_desc`]) ?? '')) {
    if (seg.br) lines.push('')
    else lines[lines.length - 1] += seg.text
  }
  return lines.map((l) => l.trim()).filter(Boolean)
}

export function trimAbilityTip(i: Loose): AbilityTip | undefined {
  // Offline fixtures are stored already trimmed and pass through trimItems again: keep them as is.
  if (i.abilityTip && typeof i.abilityTip === 'object') return i.abilityTip as AbilityTip
  const type = str(i.ability_type)
  const details = (i.tooltip_details ?? {}) as Loose
  if (!type || !TIP_TYPES.has(type) || !Array.isArray(details.info_sections)) return undefined
  const props = (i.properties ?? {}) as Record<string, RawProp>
  const text: AbilityTip['text'] = []
  const chips: AbilityStat[] = []
  const boxes: AbilityStat[] = []
  const seen = new Set<string>()
  for (const sec of details.info_sections as Loose[]) {
    if ('property_upgrade_required' in sec) continue
    const parts = parseRichText(str(sec.loc_string) ?? '')
    if (parts.length) {
      if (text.length) text.push({ text: '', highlight: false, br: true }, { text: '', highlight: false, br: true })
      text.push(...parts)
    }
    for (const block of list(sec.properties_block)) {
      for (const ip of list(block.properties)) {
        const name = str(ip.important_property)
        if (!name || seen.has(name)) continue
        seen.add(name)
        const effect = str(ip.status_effect_name)
        const f = effect && ip.show_property_value === true ? formatStat(props[str(ip.status_effect_value) ?? ''], effect) : formatStat(props[name])
        if (!f) continue
        const scale = spiritScale(props[name])
        boxes.push(scale ? { ...f, key: true, scale } : f)
      }
    }
    const basic = Array.isArray(sec.basic_properties) ? sec.basic_properties.filter((x): x is string => typeof x === 'string') : []
    for (const name of basic) {
      if (seen.has(name)) continue
      seen.add(name)
      const f = formatStat(props[name])
      if (f) chips.push(f)
    }
  }
  const desc = (i.description ?? {}) as Loose
  // The API's tier text is what the game shows (and gets signs right, e.g. slows); property bonuses are the fallback.
  const upgrades = list(i.upgrades).map((u, n) => {
    const own = tierDescLines(desc, n + 1)
    if (own.length) return own
    const seenLabels = new Set<string>()
    return list(u.property_upgrades).flatMap((x) => {
      const r = upgradeLine(x, props)
      if (!r || seenLabels.has(r.label)) return []
      seenLabels.add(r.label)
      return [r.line]
    })
  })
  const cooldown = formatStat(props.AbilityCooldown)?.value
  return { type, ...(cooldown ? { cooldown } : {}), chips, text, boxes, upgrades }
}
