<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import type { HeroOption, ModeFilter, ResultFilter } from '../../composables/useMatchFilters'
import HeroPicker from './HeroPicker.vue'

defineProps<{
  mode: ModeFilter
  result: ResultFilter
  hero: string
  heroOptions: HeroOption[]
  showMode: boolean
  active: boolean
}>()
const emit = defineEmits<{ set: [patch: { mode?: ModeFilter; result?: ResultFilter; hero?: string }]; clear: [] }>()

const { t } = useI18n()
const MODES: readonly ModeFilter[] = ['all', 'ranked', 'unranked']
const RESULTS: readonly ResultFilter[] = ['all', 'win', 'loss']
const modeOptions = computed(() => MODES.map((v) => ({ value: v, label: t(`player.filter.mode.${v}`) })))
const resultOptions = computed(() => RESULTS.map((v) => ({ value: v, label: t(`player.filter.result.${v}`) })))
</script>

<template>
  <div class="filters">
    <div v-if="showMode" class="seg" role="group" :aria-label="t('player.filter.modeLabel')">
      <button
        v-for="o in modeOptions"
        :key="o.value"
        type="button"
        :aria-pressed="o.value === mode ? 'true' : 'false'"
        @click="emit('set', { mode: o.value })"
      >
        {{ o.label }}
      </button>
    </div>
    <div class="seg" role="group" :aria-label="t('player.filter.resultLabel')">
      <button
        v-for="o in resultOptions"
        :key="o.value"
        type="button"
        :aria-pressed="o.value === result ? 'true' : 'false'"
        @click="emit('set', { result: o.value })"
      >
        {{ o.label }}
      </button>
    </div>
    <HeroPicker :options="heroOptions" :model-value="hero" :label="t('player.filter.heroLabel')" @update:model-value="emit('set', { hero: $event })" />
    <button v-if="active" type="button" class="ck clear" @click="emit('clear')">{{ t('player.filter.clear') }}</button>
  </div>
</template>

<style scoped>
.filters {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 12px;
  padding: 10px 12px;
  border-bottom: 1px solid var(--line);
}
/* Segmented switch: one bordered track, the selected option filled. */
.seg {
  display: inline-flex;
  padding: 3px;
  gap: 2px;
  border: 1px solid var(--line);
  background: var(--pg);
}
.seg button {
  min-height: 36px;
  padding: 0 12px;
  border: 0;
  background: transparent;
  color: var(--muted);
  font: 500 13px var(--font-ui);
  cursor: pointer;
  white-space: nowrap;
}
.seg button:hover {
  color: var(--text);
  background: var(--panel2);
}
.seg button[aria-pressed='true'] {
  background: var(--brass);
  color: var(--pg);
}
.seg button:focus-visible {
  outline: 2px solid var(--brass-hi);
  outline-offset: 1px;
}
.clear {
  margin-left: auto;
}
@media (max-width: 560px) {
  .seg {
    display: flex;
    width: 100%;
  }
  .seg button {
    flex: 1;
    padding: 0 6px;
  }
}
</style>
