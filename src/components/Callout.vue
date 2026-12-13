<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import type { Hero } from '../types/deadlock'
import HeroIcon from './HeroIcon.vue'

const props = defineProps<{ label: string; heroes: Hero[]; value: string; metric: string; sample: string; plainName?: string; positive?: boolean }>()
const { t } = useI18n()
const names = computed(() => props.plainName ?? props.heroes.map((h) => h.name).join(t('common.and')))
</script>

<template>
  <li class="co">
    <span class="lb">{{ label }}</span>
    <span class="who">
      <HeroIcon v-for="h in heroes" :key="h.id" :hero="h" :size="32" />
      <b>{{ names }}</b>
      <span v-if="heroes.length > 1" class="tag">{{ t('common.tie') }}</span>
    </span>
    <span class="val"><span class="m big" :class="{ up: positive }">{{ value }}</span><span class="note">{{ metric }}</span></span>
    <span class="m note">{{ sample }}</span>
  </li>
</template>

<style scoped>
.co {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 12px 14px;
  background: var(--panel);
  min-width: 0;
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
.who b {
  font-size: 15px;
  font-weight: 600;
}
.val {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 4px 8px;
}
.big {
  font-size: 20px;
}
</style>
