import type { Ability, Hero, Item, ItemSlot, ItemTip } from '../types/deadlock'
import type { RawHero, RawItem, RawRank } from '../types/raw'
import { slugify } from '../utils/slug'
import { ASSET_TTL_MS } from './cache'
import { getAsset } from './client'
import { trimHeroes, trimItems, trimRanks } from './trim'

export interface Assets {
  heroes: Hero[]
  heroById: Map<number, Hero>
  heroBySlug: Map<string, Hero>
  /** hero id -> class names of its four abilities (signature1..4). */
  heroAbilityClasses: Map<number, string[]>
  /** Shop items (type === 'upgrade'). */
  items: Map<number, Item>
  /** Abilities (type === 'ability') by id. */
  abilities: Map<number, Ability>
  abilityByClass: Map<string, Ability>
  ranks: RawRank[]
  /** Heroes that are not selectable per the asset flags; added back when hero-stats shows real play. */
  unlisted: Hero[]
}

const SLOTS: readonly ItemSlot[] = ['weapon', 'vitality', 'spirit']

/** in_development is ignored on purpose: live heroes (Violet, Baba) carry it. */
export function isPlayable(h: RawHero): boolean {
  return h.player_selectable === true && h.disabled !== true
}

export function mapHero(h: RawHero): Hero {
  const img = h.images ?? {}
  const icon = img.icon_image_small_webp ?? img.icon_image_small ?? img.icon_hero_card_webp ?? img.icon_hero_card ?? ''
  const card = img.icon_hero_card_webp ?? img.icon_hero_card ?? icon
  return { id: h.id, name: h.name, slug: slugify(h.name), iconUrl: icon, cardUrl: card }
}

const NO_UPGRADES: ItemTip['upgradesTo'] = []

/** API image URLs are untrusted: only http(s) reaches an <img src>. */
const httpUrl = (u: string | undefined): string => (u && /^https?:\/\//i.test(u) ? u : '')
const itemImage = (i: RawItem): string => httpUrl(i.shop_image_webp ?? i.image_webp ?? i.shop_image ?? i.image)

export function mapItem(i: RawItem, upgradesTo: ItemTip['upgradesTo'] = NO_UPGRADES): Item {
  const slot = SLOTS.find((s) => s === i.item_slot_type) ?? 'weapon'
  return {
    id: i.id,
    name: i.name,
    slot,
    tier: i.item_tier ?? 1,
    cost: i.cost ?? 0,
    imageUrl: itemImage(i),
    tip: { sections: i.tip?.sections ?? [], upgradesTo },
  }
}

export function mapAbility(i: RawItem, slotNo?: number): Ability {
  return {
    id: i.id,
    name: i.name,
    imageUrl: httpUrl(i.image_webp ?? i.image),
    ...(slotNo ? { slotNo } : {}),
    ...(i.abilityTip ? { tip: i.abilityTip } : {}),
  }
}

export function buildAssets(rawHeroes: RawHero[], rawItems: RawItem[], ranks: RawRank[]): Assets {
  const playable = rawHeroes.filter(isPlayable)
  const heroes = playable.map(mapHero).sort((a, b) => a.name.localeCompare(b.name))
  const heroAbilityClasses = new Map<number, string[]>()
  for (const h of rawHeroes) {
    const sig = h.items ?? {}
    heroAbilityClasses.set(
      h.id,
      ['signature1', 'signature2', 'signature3', 'signature4'].flatMap((k) => (sig[k] ? [sig[k]] : [])),
    )
  }
  const items = new Map<number, Item>()
  const abilities = new Map<number, Ability>()
  const abilityByClass = new Map<string, Ability>()
  const rawById = new Map(rawItems.map((i) => [i.id, i]))
  const upgradesOf = (i: RawItem): ItemTip['upgradesTo'] =>
    (i.tip?.up ?? []).flatMap((id) => {
      const u = rawById.get(id)
      return u ? [{ id, name: u.name, imageUrl: itemImage(u) }] : []
    })
  const slotOf = new Map<string, number>()
  for (const classes of heroAbilityClasses.values()) classes.forEach((c, n) => slotOf.set(c, n + 1))
  for (const i of rawItems) {
    if (i.type === 'upgrade') items.set(i.id, mapItem(i, upgradesOf(i)))
    else if (i.type === 'ability') {
      const a = mapAbility(i, slotOf.get(i.class_name))
      abilities.set(i.id, a)
      abilityByClass.set(i.class_name, a)
    }
  }
  return {
    heroes,
    heroById: new Map(heroes.map((h) => [h.id, h])),
    heroBySlug: new Map(heroes.map((h) => [h.slug, h])),
    heroAbilityClasses,
    items,
    abilities,
    abilityByClass,
    ranks,
    unlisted: rawHeroes.filter((h) => !isPlayable(h) && h.disabled !== true).map(mapHero),
  }
}

/** Include any hero that appears in hero-stats with >= minMatches, whatever its asset flags say. */
export function includeStatHeroes(assets: Assets, stats: readonly { hero_id: number; matches: number }[], minMatches: number): Assets {
  const extra = assets.unlisted.filter(
    (h) => !assets.heroById.has(h.id) && stats.some((s) => s.hero_id === h.id && s.matches >= minMatches),
  )
  if (extra.length === 0) return assets
  const heroes = [...assets.heroes, ...extra].sort((a, b) => a.name.localeCompare(b.name))
  return {
    ...assets,
    heroes,
    heroById: new Map(heroes.map((h) => [h.id, h])),
    heroBySlug: new Map(heroes.map((h) => [h.slug, h])),
  }
}

let assetsPromise: Promise<Assets> | null = null
let assetsExpires = 0

/** Heroes, items and ranks joined into lookup tables. Cached 24h (memory + localStorage). */
export function loadAssets(): Promise<Assets> {
  if (!assetsPromise || assetsExpires <= Date.now()) {
    assetsExpires = Date.now() + ASSET_TTL_MS
    assetsPromise = Promise.all([
      getAsset('heroes', '/v1/assets/heroes', trimHeroes),
      getAsset('items', '/v1/assets/items', trimItems),
      getAsset('ranks', '/v1/assets/ranks', trimRanks),
    ])
      .then(([h, i, r]) => buildAssets(h, i, r))
      .catch((e) => {
        assetsPromise = null
        throw e
      })
  }
  return assetsPromise
}
