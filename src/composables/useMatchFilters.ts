import { computed, type Ref } from 'vue'
import { useRoute, useRouter, type LocationQuery } from 'vue-router'
import type { Hero, PlayerMatch } from '../types/deadlock'

export type ModeFilter = 'all' | 'ranked' | 'unranked'
export type ResultFilter = 'all' | 'win' | 'loss'
export interface HeroOption {
  hero: Hero
  count: number
}
interface FilterPatch {
  mode?: ModeFilter
  result?: ResultFilter
  hero?: string
}

const MODES: readonly ModeFilter[] = ['all', 'ranked', 'unranked']
const RESULTS: readonly ResultFilter[] = ['all', 'win', 'loss']

const pick = <T extends string>(allowed: readonly T[], v: unknown, fallback: T): T =>
  allowed.includes(v as T) ? (v as T) : fallback

/** Match-history filters kept in the URL (?mode=&result=&hero=); invalid values read as "all". */
export function useMatchFilters(matches: Ref<readonly PlayerMatch[]>) {
  const route = useRoute()
  const router = useRouter()

  const heroOptions = computed<HeroOption[]>(() => {
    const counts = new Map<number, HeroOption>()
    for (const m of matches.value) {
      const o = counts.get(m.hero.id)
      counts.set(m.hero.id, { hero: m.hero, count: (o?.count ?? 0) + 1 })
    }
    return [...counts.values()].sort((a, b) => b.count - a.count || a.hero.name.localeCompare(b.hero.name))
  })
  const hasQueues = computed(() => matches.value.some((m) => m.queue !== 'other'))

  const mode = computed(() => (hasQueues.value ? pick(MODES, route.query.mode, 'all') : 'all'))
  const result = computed(() => pick(RESULTS, route.query.result, 'all'))
  const hero = computed(() => {
    const slug = route.query.hero
    return heroOptions.value.some((o) => o.hero.slug === slug) ? (slug as string) : ''
  })
  const active = computed(() => mode.value !== 'all' || result.value !== 'all' || hero.value !== '')

  const filtered = computed(() =>
    matches.value.filter(
      (m) =>
        (mode.value === 'all' || m.queue === mode.value) &&
        (result.value === 'all' || m.won === (result.value === 'win')) &&
        (!hero.value || m.hero.slug === hero.value),
    ),
  )

  /** Applies a filter change and drops ?page, since the old page number no longer means anything. */
  function set(patch: FilterPatch) {
    const next = { mode: mode.value, result: result.value, hero: hero.value, ...patch }
    const query: LocationQuery = { ...route.query }
    delete query.page
    delete query.mode
    delete query.result
    delete query.hero
    if (next.mode !== 'all') query.mode = next.mode
    if (next.result !== 'all') query.result = next.result
    if (next.hero) query.hero = next.hero
    router.replace({ query })
  }
  const clear = () => set({ mode: 'all', result: 'all', hero: '' })

  return { mode, result, hero, heroOptions, hasQueues, active, filtered, set, clear }
}
