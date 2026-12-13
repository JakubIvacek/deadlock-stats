<script setup lang="ts">
withDefaults(defineProps<{ rows?: number; rowHeight?: number; label?: string }>(), { rows: 8, rowHeight: 34 })
</script>

<template>
  <div class="sk" role="status" aria-busy="true">
    <span class="sr">{{ label ?? 'Loading' }}</span>
    <div v-for="i in rows" :key="i" class="skel row" :style="{ height: `${rowHeight}px`, opacity: 1 - i * (0.5 / rows) }" aria-hidden="true" />
  </div>
</template>

<style scoped>
.sk {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 8px 12px;
}
.row {
  width: 100%;
}
</style>
