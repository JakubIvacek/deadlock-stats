<script setup lang="ts">
import type { Hero } from '../types/deadlock'

withDefaults(defineProps<{ hero: Hero; size?: number; decorative?: boolean }>(), { size: 22, decorative: true })
</script>

<template>
  <img
    class="hi"
    :src="hero.iconUrl"
    :alt="decorative ? '' : hero.name"
    :width="size"
    :height="size"
    :style="{ width: `${size}px`, height: `${size}px` }"
    loading="lazy"
  />
</template>

<style scoped>
.hi {
  flex: none;
  object-fit: contain;
}
</style>
