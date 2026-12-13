<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import type { HeroPageData } from '../../types/deadlock'
import { compact, deltaPts, num, pct } from '../../utils/format'
import BrassFrame from '../BrassFrame.vue'
import HeroIcon from '../HeroIcon.vue'
import KpiStat from '../KpiStat.vue'
import StatStrip from '../StatStrip.vue'

defineProps<{ page: HeroPageData }>()

const { t } = useI18n()
</script>

<template>
  <BrassFrame labelledby="hero-h1">
    <div class="hh">
      <div class="id">
        <span class="portrait"><HeroIcon :hero="page.meta.hero" :size="60" /></span>
        <div class="who">
          <h1 id="hero-h1" class="d">{{ page.meta.hero.name }}</h1>
          <span class="note">
            {{ t('hero.tier') }} <b class="m tx">{{ page.meta.tier }}</b>{{ t('hero.rankOf', { rank: page.meta.rank, total: page.rankedHeroCount }) }}
          </span>
        </div>
      </div>
      <StatStrip class="strip">
        <KpiStat :label="t('hero.kpi.winRate')" :value="pct(page.meta.winRate, 2)">
          <template #sub><span class="m" :class="{ up: page.meta.winRate >= 0.5 }">{{ deltaPts(page.meta.winRate) }}</span> {{ t('hero.ptsVs50') }}</template>
        </KpiStat>
        <KpiStat :label="t('hero.kpi.matches')" :value="num(page.meta.matches)" />
        <KpiStat :label="t('hero.kpi.pickRate')" :value="pct(page.meta.pickRate, 2)" />
        <KpiStat :label="t('hero.kpi.kda')" :value="page.meta.kda.toFixed(2)" />
        <KpiStat :label="t('hero.kpi.avgSouls')" :value="compact(page.meta.avgNetWorth)" />
      </StatStrip>
    </div>
    <nav class="tabs" :aria-label="t('hero.sections')">
      <RouterLink class="nl" :to="{ name: 'hero', params: { slug: page.meta.hero.slug } }">{{ t('hero.overview') }}</RouterLink>
      <RouterLink class="nl" :to="{ name: 'hero-items', params: { slug: page.meta.hero.slug } }">{{ t('hero.itemsBuilds') }}</RouterLink>
    </nav>
  </BrassFrame>
</template>

<style scoped>
.hh {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  padding: 8px 8px 0;
}
.id {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 12px 16px;
  flex: 1 1 340px;
}
.portrait {
  display: grid;
  place-items: center;
  width: 72px;
  height: 72px;
  border: 1px solid var(--brass);
  outline: 1px solid var(--rule);
  outline-offset: 3px;
  flex: none;
}
.who {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
h1 {
  font-size: 36px;
  line-height: 1.1;
  color: var(--brass);
}
.tx {
  color: var(--text);
}
.strip {
  flex: 999 1 700px;
}
.tabs {
  display: flex;
  border-top: 1px solid var(--line);
  margin: 6px 8px 0;
}
@container pg (max-width: 639px) {
  h1 {
    font-size: 28px;
  }
}
</style>
