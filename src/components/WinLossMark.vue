<script setup lang="ts">
import { useI18n } from 'vue-i18n'

withDefaults(defineProps<{ won: boolean; size?: number }>(), { size: 24 })
const { t } = useI18n()
</script>

<template>
  <span class="wl" :style="{ width: `${size}px`, height: `${size}px` }">
    <span class="dia" :class="won ? 'win' : 'loss'" aria-hidden="true" />
    <span class="m let" :class="{ on: won }" aria-hidden="true">{{ won ? t('match.winLetter') : t('match.lossLetter') }}</span>
    <span class="sr">{{ won ? t('match.win') : t('match.loss') }}</span>
  </span>
</template>

<style scoped>
.wl {
  position: relative;
  display: inline-grid;
  place-items: center;
  flex: none;
}
.dia {
  position: absolute;
  inset: 4px;
  transform: rotate(45deg);
}
.dia.win {
  background: var(--brass);
}
.dia.loss {
  border: 1px solid var(--muted);
}
.let {
  position: relative;
  font-size: 12px;
  font-weight: 600;
  color: var(--text);
}
.let.on {
  color: var(--pg);
}
</style>
