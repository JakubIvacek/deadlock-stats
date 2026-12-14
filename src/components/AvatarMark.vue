<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(defineProps<{ url: string | null; name: string; size?: number }>(), { size: 36 })
/** First letter or digit of the name, so a missing avatar looks intentional. */
const initial = computed(() => (/[\p{L}\p{N}]/u.exec(props.name)?.[0] ?? '#').toUpperCase())
const box = computed(() => ({ width: `${props.size}px`, height: `${props.size}px`, fontSize: `${Math.round(props.size * 0.45)}px` }))
</script>

<template>
  <img v-if="url" class="am" :src="url" alt="" :width="size" :height="size" :style="box" />
  <span v-else class="am ph" :style="box" aria-hidden="true">{{ initial }}</span>
</template>

<style scoped>
.am {
  flex: none;
  box-sizing: border-box;
  border: 1px solid var(--rule);
  background: var(--panel2);
}
.ph {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--brass);
  font-family: var(--font-display);
  line-height: 1;
}
</style>
