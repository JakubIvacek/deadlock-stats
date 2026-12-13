<script setup lang="ts">
import { computed } from 'vue'

/** Diverging bar from 50%: solid brass above, outlined below; a full half = 10 points. */
const props = withDefaults(defineProps<{ rate: number; width?: number; scale?: number }>(), { width: 44, scale: 10 })

const half = computed(() => Math.floor(props.width / 2))
const delta = computed(() => (props.rate - 0.5) * 100)
const len = computed(() => Math.max(1, Math.round(Math.min(Math.abs(delta.value) / props.scale, 1) * half.value)))
</script>

<template>
  <span class="bar wb" aria-hidden="true" :style="{ width: `${width}px` }">
    <span v-if="delta >= 0" class="half" :style="{ width: `${half}px` }" />
    <span v-if="delta >= 0" class="up" :style="{ width: `${len}px` }" />
    <span v-else class="half neg" :style="{ width: `${half}px` }">
      <span class="down" :style="{ width: `${len}px` }" />
    </span>
  </span>
</template>

<style scoped>
.wb {
  display: inline-flex;
  height: 8px;
  vertical-align: middle;
}
.half {
  border-right: 1px solid var(--muted);
}
.neg {
  display: flex;
  justify-content: flex-end;
}
.up {
  background: var(--brass);
}
.down {
  box-sizing: border-box;
  border: 1px solid var(--muted);
}
</style>
