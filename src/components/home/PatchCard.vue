<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import type { HomeData } from '../../types/deadlock'
import type { HomeSummary } from '../../utils/heroStats'
import { compact, isoDate, pct } from '../../utils/format'
import BrassFrame from '../BrassFrame.vue'
import KpiStat from '../KpiStat.vue'

const props = defineProps<{ data: HomeData; summary: HomeSummary }>()
const { t } = useI18n()
const windowText = computed(() =>
  t(props.data.window.fromPatch ? 'home.windowPatch' : 'home.windowRolling', { date: isoDate(props.data.window.since) }),
)
const windowShort = computed(() => t(props.data.window.fromPatch ? 'home.windowShortPatch' : 'home.windowShortRolling'))
</script>

<template>
  <BrassFrame labelledby="pc-h">
    <div class="pc">
      <div class="top">
        <span class="eyebrow">{{ t('home.currentPatch', { day: data.patchAgeDays }) }}</span>
        <h2 id="pc-h" class="d date">{{ isoDate(data.patch.date) }}</h2>
        <p class="note body">{{ t('home.patchBody', { title: data.patch.title, window: windowText }) }}</p>
      </div>
      <div class="kpis">
        <KpiStat bare :label="t('home.kpi.matches')" :value="compact(data.totalHeroMatches)" :sub="windowShort" />
        <KpiStat bare :label="t('home.kpi.median')" :value="pct(summary.medianWin, 2)" :sub="t('home.kpi.ofHeroes', { n: data.heroes.length })" />
        <KpiStat bare :label="t('home.kpi.strong')" :value="summary.strongCount" :sub="t('home.kpi.strongSub')" />
        <KpiStat bare :label="t('home.kpi.weak')" :value="summary.weakCount" :sub="t('home.kpi.weakSub')" />
      </div>
      <a class="notes" :href="data.patch.url" rel="noopener">{{ t('home.patchNotes') }}</a>
    </div>
  </BrassFrame>
</template>

<style scoped>
.pc {
  padding: 20px 22px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.top {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.eyebrow {
  font-size: 12px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--muted);
}
.date {
  font-size: 32px;
  line-height: 1.1;
  color: var(--brass);
}
.body {
  font-size: 13px;
}
.kpis {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px 16px;
  padding-top: 14px;
  border-top: 1px solid var(--rule);
}
.notes {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  font-weight: 500;
}
</style>
