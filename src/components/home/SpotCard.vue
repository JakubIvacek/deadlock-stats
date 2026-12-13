<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import type { HeroMetaRow } from '../../types/deadlock'
import { num, pct } from '../../utils/format'
import HeroIcon from '../HeroIcon.vue'

defineProps<{ label: string; row: HeroMetaRow; metric: string }>()
const { t } = useI18n()
</script>

<template>
  <div class="spot">
    <span class="lb">{{ label }}</span>
    <span class="who">
      <HeroIcon :hero="row.hero" :size="32" />
      <RouterLink :to="{ name: 'hero', params: { slug: row.hero.slug } }">{{ row.hero.name }}</RouterLink>
    </span>
    <span class="v"><span class="m big">{{ pct(row.winRate, 2) }}</span><span class="note">{{ metric }}</span></span>
    <span class="m note">{{ t('common.matches', { n: num(row.matches) }) }}</span>
  </div>
</template>

<style scoped>
.spot {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 12px 14px;
  border-top: 1px solid var(--row);
}
.spot:first-of-type {
  border-top: none;
}
.lb {
  font-size: 12px;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--brass);
}
.who {
  display: flex;
  align-items: center;
  gap: 10px;
}
.who a {
  font-size: 15px;
  font-weight: 600;
  color: var(--text);
  text-decoration: none;
}
.who a:hover {
  color: var(--brass-hi);
  text-decoration: underline;
}
.v {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 4px 8px;
}
.big {
  font-size: 20px;
}
</style>
