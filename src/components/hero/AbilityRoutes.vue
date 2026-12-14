<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { MIN_PAIR_MATCHES } from '../../config'
import type { Ability, AbilityRoute } from '../../types/deadlock'
import { deltaVs, num, pct } from '../../utils/format'
import Chips from '../Chips.vue'
import EmptyState from '../EmptyState.vue'
import Panel from '../Panel.vue'
import AbilityTip from '../tooltip/AbilityTip.vue'

const props = defineProps<{ routes: AbilityRoute[]; abilities: Ability[]; routeLength: number; baseline: { winRate: number; matches: number; share: number } }>()
const { t } = useI18n()
const picked = ref('0')
const idx = computed(() => Math.min(Number(picked.value), Math.max(0, props.routes.length - 1)))
const route = computed(() => props.routes[idx.value])
const chips = computed(() => props.routes.map((_, i) => ({ value: String(i), label: t('hero.routeN', { n: i + 1 }) })))

/** Rows: the hero's own abilities, plus any ability that appears in a route but is missing there. */
const rows = computed<Ability[]>(() => {
  const list = [...props.abilities]
  for (const r of props.routes) for (const s of r.steps) if (!list.some((a) => a.id === s.id)) list.push(s)
  return list
})

/** Shortest unique initials, e.g. Scorn -> S, Sand Blast -> SB. */
const abbr = computed(() => {
  const out = new Map<number, string>()
  const used = new Set<string>()
  for (const a of rows.value) {
    const words = a.name.split(/\s+/).filter(Boolean)
    const candidates = [words.map((w) => w[0]).join(''), a.name.slice(0, 2), a.name.slice(0, 3), a.name]
    const pick = candidates.map((c) => c.toUpperCase()).find((c) => !used.has(c)) ?? a.name
    used.add(pick)
    out.set(a.id, pick)
  }
  return out
})

const stepCount = computed(() => route.value?.steps.length ?? 0)
const cells = computed(() =>
  rows.value.map((ab) => {
    let n = 0
    return { ab, cells: (route.value?.steps ?? []).map((s) => (s.id === ab.id ? ++n : 0)) }
  }),
)
const legend = computed(() => rows.value.map((a) => `${abbr.value.get(a.id)} ${a.name}`).join(', '))
</script>

<template>
  <Panel :title="t('hero.abilityOrder')">
    <template #sub>
      <template v-if="route">
        {{ idx === 0 ? t('hero.routeMostPlayed', { n: idx + 1 }) : t('hero.routeSelected', { n: idx + 1 }) }}:
        {{ t('hero.winRateReaching', { len: routeLength }) }} <b class="m tx">{{ pct(route.winRate, 2) }}</b> {{ t('hero.over') }} <b class="m tx">{{ num(route.matches) }}</b> {{ t('hero.matchesWord') }}
      </template>
    </template>
    <EmptyState v-if="!route" :title="t('hero.noRoutes', { n: num(MIN_PAIR_MATCHES) })" />
    <template v-else>
      <div class="pick">
        <Chips v-model="picked" :options="chips" :label="t('hero.chooseRoute')" />
        <p class="note cav">{{ t('hero.routeCaveat', { len: routeLength, share: pct(baseline.share, 0) }) }}</p>
      </div>
      <div class="scrollx">
        <table class="t grid">
          <caption class="sr">{{ t('hero.routeCaption', { n: idx + 1 }) }}</caption>
          <thead>
            <tr>
              <th scope="col" class="ab">{{ t('hero.cols.ability') }}</th>
              <th v-for="s in stepCount" :key="s" scope="col" class="m step"><span class="sr">{{ t('hero.point') }} </span>{{ s }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in cells" :key="row.ab.id">
              <th scope="row" class="rh ab">
                <AbilityTip :ability="row.ab"><span class="nm"><img :src="row.ab.imageUrl" alt="" width="22" height="22" /><span class="full">{{ row.ab.name }}</span><span class="short" aria-hidden="true">{{ abbr.get(row.ab.id) }}</span></span></AbilityTip>
              </th>
              <td v-for="(c, i) in row.cells" :key="i" class="m step">
                <span v-if="c" class="on">{{ c }}</span>
                <span v-else class="off" aria-hidden="true" />
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div class="sep">
        <table class="t rt">
          <caption class="sr">{{ t('hero.routesCaption') }}</caption>
          <thead>
            <tr>
              <th scope="col" style="width: 18%">{{ t('hero.cols.route') }}</th>
              <th scope="col" class="n" style="width: 18%">{{ t('hero.cols.winRate') }}</th>
              <th scope="col" class="n" style="width: 13%">{{ t('hero.cols.vsBaseline') }}</th>
              <th scope="col" class="n" style="width: 12%">{{ t('hero.cols.matches') }}</th>
              <th scope="col" class="n" style="width: 9%">{{ t('hero.cols.points') }}</th>
              <th scope="col" style="width: 28%">{{ t('hero.cols.order') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(r, i) in routes" :key="i">
              <th scope="row" class="rh">{{ t('hero.routeN', { n: i + 1 }) }}<span v-if="i === 0" class="tag">{{ t('hero.default') }}</span></th>
              <td class="n">{{ pct(r.winRate, 2) }}</td>
              <td class="n x" :data-l="t('hero.cols.vsBaseline')"><span class="m" :class="{ up: r.winRate > baseline.winRate }">{{ deltaVs(r.winRate, baseline.winRate) }}</span></td>
              <td class="n x" :data-l="t('hero.cols.matches')">{{ num(r.matches) }}</td>
              <td class="n x" :data-l="t('hero.cols.points')">{{ r.steps.length }}</td>
              <td class="m muted x fullrow wrap" :data-l="t('hero.cols.order')">{{ r.steps.map((s) => abbr.get(s.id) ?? '?').join(' ') }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
    <template v-if="route" #foot>
      {{ t('hero.routeKey', { key: legend }) }} {{ t('hero.routeLengthNote', { len: routeLength, n: num(MIN_PAIR_MATCHES) }) }}
    </template>
  </Panel>
</template>

<style scoped>
.tx {
  color: var(--text);
}
.cav {
  margin-top: 8px;
}
.pick {
  padding: 8px 12px;
  border-bottom: 1px solid var(--line);
}
.scrollx {
  position: relative;
  overflow-x: auto;
}
.sep {
  border-top: 1px solid var(--line);
}
.grid {
  min-width: 560px;
  table-layout: fixed;
}
.ab {
  width: 150px;
}
.short {
  display: none;
}
@container pg (max-width: 639px) {
  .grid {
    min-width: 0;
  }
  .scrollx {
    overflow-x: visible;
  }
  .ab {
    width: 52px;
  }
  .nm img {
    display: none;
  }
  .full {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip: rect(0 0 0 0);
  }
  .short {
    display: inline;
  }
  .rh.ab {
    padding-right: 2px !important;
  }
}
.nm {
  display: flex;
  align-items: center;
  gap: 8px;
}
.step {
  text-align: center;
  padding: 3px 1px !important;
}
th.step {
  padding: 6px 0 !important;
}
.on,
.off {
  display: grid;
  place-items: center;
  height: 24px;
}
.on {
  background: var(--brass);
  color: var(--pg);
  font-weight: 600;
  font-size: 12px;
}
.off {
  background: var(--panel2);
}
</style>
