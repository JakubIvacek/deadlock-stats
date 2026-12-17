<script setup lang="ts">
import { computed, ref, toRef } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import type { PlayerMatch } from '../../types/deadlock'
import { useMatchFilters } from '../../composables/useMatchFilters'
import { duration, kda, num, unixDateTime } from '../../utils/format'
import BarValue from '../BarValue.vue'
import EmptyState from '../EmptyState.vue'
import HeroName from '../HeroName.vue'
import Panel from '../Panel.vue'
import PickBar from '../PickBar.vue'
import RankBadge from '../RankBadge.vue'
import WinLossMark from '../WinLossMark.vue'
import MatchFilters from './MatchFilters.vue'

const props = defineProps<{ matches: PlayerMatch[]; accountId: number }>()
const { t } = useI18n()
const router = useRouter()

const matchLink = (id: number) => ({ name: 'match', params: { matchId: id }, query: { p: String(props.accountId) } })

/** Whole row opens the match; links inside it (date, hero) keep their own target. Keyboard users use the date link. */
function openRow(e: MouseEvent, id: number) {
  if ((e.target as HTMLElement).closest('a, button')) return
  if (window.getSelection()?.toString()) return
  const to = router.resolve(matchLink(id))
  if (e.ctrlKey || e.metaKey || e.button === 1) window.open(to.href, '_blank', 'noopener')
  else router.push(to)
}
const PAGE_SIZE = 20
const FORM_N = 20
const route = useRoute()
const root = ref<HTMLElement | null>(null)
const filters = useMatchFilters(toRef(props, 'matches'))
const list = filters.filtered
const pageCount = computed(() => Math.max(1, Math.ceil(list.value.length / PAGE_SIZE)))
/** Current page from ?page=N; anything invalid or out of range falls back to 1. */
const page = computed(() => {
  const n = Number(route.query.page)
  return Number.isInteger(n) && n >= 1 && n <= pageCount.value ? n : 1
})
const first = computed(() => (page.value - 1) * PAGE_SIZE)
const visible = computed(() => list.value.slice(first.value, first.value + PAGE_SIZE))
const maxNw = computed(() => Math.max(0, ...visible.value.map((m) => m.netWorth)) || 1)
const form = computed(() => props.matches.slice(0, FORM_N).reverse())
const heading = computed(() => {
  const total = num(list.value.length)
  if (filters.active.value) {
    return list.value.length
      ? t('player.rangeFiltered', { from: first.value + 1, to: first.value + visible.value.length, total })
      : t('player.noneFiltered')
  }
  return pageCount.value > 1
    ? t('player.range', { from: first.value + 1, to: first.value + visible.value.length, total })
    : t('player.lastN', { n: visible.value.length })
})
/** 1 … p-1 p p+1 … last; null marks a gap. */
const pages = computed<(number | null)[]>(() => {
  const last = pageCount.value
  const want = new Set([1, last, page.value - 1, page.value, page.value + 1].filter((n) => n >= 1 && n <= last))
  const sorted = [...want].sort((a, b) => a - b)
  return sorted.flatMap((n, i) => (i > 0 && n - sorted[i - 1] > 1 ? [null, n] : [n]))
})
function goTo(n: number) {
  if (n < 1 || n > pageCount.value || n === page.value) return
  const query = { ...route.query, page: n === 1 ? undefined : String(n) }
  router.replace({ query }).then(() => {
    const top = root.value?.getBoundingClientRect().top ?? 0
    if (top < 0) root.value?.scrollIntoView({ block: 'start' })
  })
}
</script>

<template>
  <div ref="root" class="anchor"></div>
  <Panel :title="heading" :sub="t('player.newestFirst')">
    <EmptyState v-if="!matches.length" :title="t('player.noMatches')" :body="t('player.noMatchesBody')" />
    <template v-else>
      <div class="form">
        <span class="note">{{ t('player.form', { n: form.length }) }}</span>
        <ol :aria-label="t('player.formLabel')">
          <li v-for="m in form" :key="m.matchId"><WinLossMark :won="m.won" /></li>
        </ol>
      </div>
      <MatchFilters
        :mode="filters.mode.value"
        :result="filters.result.value"
        :hero="filters.hero.value"
        :hero-options="filters.heroOptions.value"
        :show-mode="filters.hasQueues.value"
        :active="filters.active.value"
        @set="filters.set"
        @clear="filters.clear"
      />
      <div v-if="!list.length" class="none">
        <EmptyState :title="t('player.filter.emptyTitle')" :body="t('player.filter.emptyBody')" />
      </div>
      <div v-else class="wide">
        <table class="t rt" style="min-width: 800px">
          <caption class="sr">{{ heading }}</caption>
          <thead>
            <tr>
              <th scope="col" style="width: 15%">{{ t('player.cols.date') }}</th>
              <th scope="col" style="width: 6%">{{ t('player.cols.result') }}</th>
              <th scope="col" style="width: 18%">{{ t('player.cols.hero') }}</th>
              <th scope="col" class="n" style="width: 12%">{{ t('player.cols.kdaTriple') }}</th>
              <th scope="col" class="n" style="width: 8%">{{ t('player.cols.kda') }}</th>
              <th scope="col" class="n" style="width: 13%">{{ t('player.cols.souls') }}</th>
              <th scope="col" class="n" style="width: 6%">{{ t('player.cols.lh') }}</th>
              <th scope="col" class="n" style="width: 5%">{{ t('player.cols.lvl') }}</th>
              <th scope="col" class="n" style="width: 8%">{{ t('player.cols.duration') }}</th>
              <th scope="col" style="width: 13%">{{ t('player.cols.rank') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="m in visible" :key="m.matchId" class="go" @click="openRow($event, m.matchId)" @auxclick="openRow($event, m.matchId)">
              <td class="x m muted" data-l=""><RouterLink class="when" :to="matchLink(m.matchId)" :aria-label="t('match.openAt', { when: unixDateTime(m.startTime) })">{{ unixDateTime(m.startTime) }}</RouterLink></td>
              <td><WinLossMark :won="m.won" /></td>
              <th scope="row" class="rh"><HeroName :hero="m.hero" /></th>
              <td class="n">{{ m.kills }} / {{ m.deaths }} / {{ m.assists }}</td>
              <td class="n x" :data-l="t('player.cols.kda')">{{ kda(m.kills, m.deaths, m.assists).toFixed(2) }}</td>
              <td class="n x" :data-l="t('player.cols.souls')"><BarValue>{{ num(m.netWorth) }}<PickBar :frac="m.netWorth / maxNw" :width="44" /></BarValue></td>
              <td class="n x hm">{{ m.lastHits }}</td>
              <td class="n x hm">{{ m.heroLevel }}</td>
              <td class="n x" :data-l="t('player.cols.duration')">{{ duration(m.durationS) }}</td>
              <td class="x hm"><RankBadge :rank="m.rank" /></td>
            </tr>
          </tbody>
        </table>
      </div>
      <nav v-if="pageCount > 1" class="pager" :aria-label="t('player.pager')">
        <button type="button" class="pgb" :disabled="page === 1" @click="goTo(page - 1)">‹ {{ t('player.prev') }}</button>
        <span class="nums">
          <template v-for="(n, i) in pages" :key="n ?? `gap${i}`">
            <span v-if="n === null" class="gap" aria-hidden="true">…</span>
            <button v-else type="button" class="pgb num" :aria-current="n === page ? 'page' : undefined" :aria-label="t('player.pageN', { n })" @click="goTo(n)">{{ n }}</button>
          </template>
        </span>
        <span class="compact" aria-hidden="true">{{ page }} / {{ pageCount }}</span>
        <button type="button" class="pgb" :disabled="page === pageCount" @click="goTo(page + 1)">{{ t('player.next') }} ›</button>
      </nav>
    </template>
  </Panel>
</template>

<style scoped>
.go {
  cursor: pointer;
}
.go:hover > * {
  background: color-mix(in srgb, var(--brass) 7%, transparent);
}
.when {
  color: var(--brass);
  text-decoration: none;
}
.when:hover {
  color: var(--brass-hi);
  text-decoration: underline;
}
.form {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  padding: 8px 12px;
  border-bottom: 1px solid var(--line);
}
.anchor {
  scroll-margin-top: 80px;
}
.pager {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 10px 12px;
  border-top: 1px solid var(--line);
}
.nums {
  display: flex;
  align-items: center;
  gap: 4px;
}
.pgb {
  min-width: 44px;
  min-height: 44px;
  padding: 0 12px;
  border: 1px solid var(--line);
  background: transparent;
  color: var(--brass);
  font: 600 13px var(--font-ui);
  font-variant-numeric: tabular-nums;
  cursor: pointer;
}
.pgb:hover:not(:disabled) {
  border-color: var(--brass);
  color: var(--brass-hi);
}
.pgb:disabled {
  color: var(--muted);
  opacity: 0.5;
  cursor: default;
}
.pgb[aria-current='page'] {
  background: var(--brass);
  border-color: var(--brass);
  color: var(--pg);
}
.gap {
  padding: 0 4px;
  color: var(--muted);
}
.compact {
  display: none;
  font: 600 13px var(--font-ui);
  font-variant-numeric: tabular-nums;
  padding: 0 8px;
}
@media (max-width: 560px) {
  .nums {
    display: none;
  }
  .compact {
    display: inline;
  }
  .pager {
    justify-content: space-between;
  }
}
.none {
  padding-bottom: 16px;
}
ol {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-wrap: wrap;
  gap: 2px;
}
</style>
