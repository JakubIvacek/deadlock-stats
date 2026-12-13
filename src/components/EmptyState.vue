<script setup lang="ts">
defineProps<{ title: string; body?: string }>()
</script>

<template>
  <div class="em">
    <p class="t">{{ title }}</p>
    <p v-if="body" class="note">{{ body }}</p>
    <slot />
  </div>
</template>

<style scoped>
.em {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 20px 16px;
  border: 1px dashed var(--rule);
}
.t {
  font-weight: 500;
}
</style>
