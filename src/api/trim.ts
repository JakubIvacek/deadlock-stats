/**
 * Asset trimming: drops the megabytes of fields we never read, so the localStorage
 * asset cache stays small and fixtures stay compact. Pure (no env access), also used
 * by scripts/make-fixtures.mjs. Keep imports type-only.
 */
import type { RawHero, RawItem, RawRank } from '../types/raw'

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

export function trimItems(raw: unknown): RawItem[] {
  return (raw as Loose[])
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
      if (i.type === 'upgrade') {
        base.shop_image_webp = str(i.shop_image_webp)
        base.shop_image = str(i.shop_image)
        base.item_slot_type = str(i.item_slot_type)
        base.item_tier = i.item_tier as number | undefined
        base.cost = i.cost as number | undefined
        base.shopable = i.shopable as boolean | undefined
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
