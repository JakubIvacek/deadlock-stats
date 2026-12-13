<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import type { HeroPairStat } from '../../types/deadlock'
import { deltaPts, num, pct } from '../../utils/format'
import BarValue from '../BarValue.vue'
import EmptyState from '../EmptyState.vue'
import HeroName from '../HeroName.vue'
import Panel from '../Panel.vue'
import WinBar from '../WinBar.vue'

defineProps<{ title: string; rateLabel: string; rows: HeroPairStat[]; hidden?: string[]; threshold: string }>()
const { t } = useI18n()
</script>

<template>
  <Panel :title="title" :sub="rateLabel">
    <EmptyState v-if="!rows.length" :title="t('hero.noPairs')" />
    <table v-else class="t rt">
      <caption class="sr">{{ title }}</caption>
      <thead>
        <tr>
          <th scope="col" style="width: 38%">{{ t('hero.cols.hero') }}</th>
          <th scope="col" class="n" style="width: 30%">{{ rateLabel }}</th>
          <th scope="col" class="n" style="width: 18%">{{ t('hero.cols.matches') }}</th>
          <th scope="col" class="n" style="width: 14%">{{ t('hero.cols.vs50') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="r in rows" :key="r.other.id">
          <th scope="row" class="rh"><HeroName :hero="r.other" /></th>
          <td class="n"><BarValue>{{ pct(r.winRate, 2) }}<WinBar :rate="r.winRate" /></BarValue></td>
          <td class="n x" :data-l="t('hero.cols.matches')">{{ num(r.matches) }}</td>
          <td class="n x" :data-l="t('hero.cols.vs50')"><span class="m" :class="{ up: r.winRate >= 0.5 }">{{ deltaPts(r.winRate) }}</span></td>
        </tr>
      </tbody>
    </table>
    <template v-if="hidden?.length" #foot>
      <details v-if="hidden.length > 8">
        <summary>{{ t('hero.hiddenCount', { n: hidden.length, min: threshold }) }}</summary>
        {{ hidden.join(', ') }}
      </details>
      <template v-else>{{ t('hero.hiddenUnder', { min: threshold, names: hidden.join(', ') }) }}</template>
    </template>
  </Panel>
</template>
