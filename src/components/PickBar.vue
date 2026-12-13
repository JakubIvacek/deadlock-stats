<script setup lang="ts">
import { computed } from 'vue'

/** Plain horizontal bar, `frac` of `width` (0..1). No track. */
const props = withDefaults(defineProps<{ frac: number; width?: number }>(), { width: 40 })
const w = computed(() => Math.max(1, Math.round(Math.min(Math.max(props.frac, 0), 1) * props.width)))
</script>

<template>
  <span class="bar pb" aria-hidden="true" :style="{ width: `${w}px` }" />
</template>

<style scoped>
.pb {
  display: inline-block;
  height: 8px;
  background: var(--bar);
  vertical-align: middle;
}
</style>
