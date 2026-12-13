<script setup lang="ts">
import { computed } from 'vue'
import type { Rank } from '../types/deadlock'
import { rankLabel } from '../utils/rank'

const props = withDefaults(defineProps<{ rank: Rank | null; size?: number; showName?: boolean }>(), { size: 22, showName: true })
const label = computed(() => (props.rank ? rankLabel(props.rank) : ''))
</script>

<template>
  <span v-if="rank" class="rb">
    <img v-if="rank.imageUrl" :src="rank.imageUrl" :alt="showName ? '' : label" :width="size" :height="size" :style="{ width: `${size}px`, height: `${size}px` }" />
    <span v-if="showName">{{ label }}</span>
  </span>
  <span v-else class="muted">-</span>
</template>

<style scoped>
.rb {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
img {
  flex: none;
  object-fit: contain;
}
</style>
