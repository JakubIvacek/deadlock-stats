<script setup lang="ts">
import { useI18n } from 'vue-i18n'

defineProps<{ team: number }>()
const { t } = useI18n()
</script>

<template>
  <span class="tm">
    <svg class="sw" :class="team === 0 ? 'a' : 'b'" viewBox="0 0 10 10" width="10" height="10" aria-hidden="true"><path d="M5 0 10 5 5 10 0 5z" fill="currentColor" /></svg>
    {{ t('match.team', { letter: team === 0 ? 'A' : 'B' }) }}
  </span>
</template>

<style scoped>
.tm {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  white-space: nowrap;
}
.sw {
  flex: none;
}
.sw.a {
  color: var(--brass);
}
.sw.b {
  color: var(--verdigris);
}
</style>
