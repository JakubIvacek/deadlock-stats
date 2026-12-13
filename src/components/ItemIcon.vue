<script setup lang="ts">
import type { Item } from '../types/deadlock'

withDefaults(defineProps<{ item: Item; size?: number }>(), { size: 22 })
</script>

<template>
  <img
    class="ii"
    :src="item.imageUrl"
    alt=""
    :width="size"
    :height="size"
    :style="{ width: `${size}px`, height: `${size}px` }"
    loading="lazy"
  />
</template>

<style scoped>
.ii {
  flex: none;
  object-fit: contain;
}
</style>
