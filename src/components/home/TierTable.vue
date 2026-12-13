<script setup lang="ts">
import { computed, toRef } from 'vue'
import { useI18n } from 'vue-i18n'
import type { HeroMetaRow } from '../../types/deadlock'
import { TIER_CUTS } from '../../config'
import { useSort, type SortColumn } from '../../composables/useSort'
import { compact, num, pct } from '../../utils/format'
import HeroName from '../HeroName.vue'
import Panel from '../Panel.vue'
import PickBar from '../PickBar.vue'
import SortHeader from '../SortHeader.vue'
import SortSelect from '../SortSelect.vue'
import WinBar from '../WinBar.vue'
import BarValue from '../BarValue.vue'

const props = defineProps<{ heroes: HeroMetaRow[] }>()
const { t } = useI18n()

const columns: SortColumn<HeroMetaRow>[] = [
  { key: 'name', value: (h) => h.hero.name, firstDir: 'asc' },
  { key: 'tier', value: (h) => h.winRate },
  { key: 'winRate', value: (h) => h.winRate },
  { key: 'matches', value: (h) => h.matches },
  { key: 'pickRate', value: (h) => h.pickRate },
  { key: 'kda', value: (h) => h.kda },
  { key: 'avgNetWorth', value: (h) => h.avgNetWorth },
]
const { key, dir, sorted, setSort, toggleDir, ariaSort } = useSort(toRef(props, 'heroes'), columns, 'winRate')
const maxPick = computed(() => Math.max(0, ...props.heroes.map((h) => h.pickRate)) || 1)
const options = computed(() => columns.map((c) => ({ key: c.key, label: t(`home.cols.${c.key}`) })))
const caption = computed(() => t('home.tierCaption', { sort: t(`home.cols.${key.value}`), dir: t(`sort.${dir.value === 'asc' ? 'ascending' : 'descending'}`) }))
const cuts = computed(() => ({ S: pct(TIER_CUTS.S, 0), A: pct(TIER_CUTS.A, 0), B: pct(TIER_CUTS.B, 0), C: pct(TIER_CUTS.C, 0) }))
</script>

<template>
  <Panel :title="t('home.allHeroes', { n: heroes.length })">
    <template #sub>{{ t('home.tierRule', cuts) }}</template>
    <SortSelect :options="options" :sort-key="key" :dir="dir" @update:sort-key="setSort" @toggle="toggleDir" />
    <table class="t st rt">
      <caption class="sr">{{ caption }}</caption>
      <thead>
        <tr>
          <th scope="col" class="n" style="width: 5%">#</th>
          <SortHeader style="width: 25%" :label="t('home.cols.name')" :sort="ariaSort('name')" @sort="setSort('name')" />
          <SortHeader class="ctr" style="width: 6%" :label="t('home.cols.tier')" :sort="ariaSort('tier')" @sort="setSort('tier')" />
          <SortHeader class="n" style="width: 18%" :label="t('home.cols.winRate')" :sort="ariaSort('winRate')" @sort="setSort('winRate')" />
          <SortHeader class="n" style="width: 11%" :label="t('home.cols.matches')" :sort="ariaSort('matches')" @sort="setSort('matches')" />
          <SortHeader class="n" style="width: 15%" :label="t('home.cols.pickRate')" :sort="ariaSort('pickRate')" @sort="setSort('pickRate')" />
          <SortHeader class="n" style="width: 9%" :label="t('home.cols.kda')" :sort="ariaSort('kda')" @sort="setSort('kda')" />
          <SortHeader class="n" style="width: 11%" :label="t('home.cols.avgNetWorth')" :sort="ariaSort('avgNetWorth')" @sort="setSort('avgNetWorth')" />
        </tr>
      </thead>
      <tbody>
        <tr v-for="h in sorted" :key="h.hero.id">
          <td class="n muted">{{ h.rank }}</td>
          <th scope="row" class="rh"><HeroName :hero="h.hero" /></th>
          <td class="m ctr tier" :class="{ hi: h.tier === 'S' || h.tier === 'A' }">
            <span class="sr">{{ t('home.tier') }} </span>{{ h.tier }}
          </td>
          <td class="n"><BarValue>{{ pct(h.winRate, 2) }}<WinBar :rate="h.winRate" /></BarValue></td>
          <td class="n x" :data-l="t('home.cols.matches')">{{ compact(h.matches) }}</td>
          <td class="n x" :data-l="t('home.cols.pickRate')"><BarValue>{{ pct(h.pickRate, 1) }}<PickBar :frac="h.pickRate / maxPick" :width="36" /></BarValue></td>
          <td class="n x" :data-l="t('home.cols.kda')">{{ h.kda.toFixed(2) }}</td>
          <td class="n x hm">{{ num(h.avgNetWorth) }}</td>
        </tr>
      </tbody>
    </table>
  </Panel>
</template>

<style scoped>
.tier {
  font-weight: 600;
}
.tier.hi {
  color: var(--brass);
}
</style>
