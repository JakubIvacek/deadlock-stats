<script setup lang="ts">
defineProps<{ label: string; note?: string }>()
</script>

<template>
  <section :aria-label="label" class="cr">
    <ul class="grid"><slot /></ul>
    <p v-if="note" class="note">{{ note }}</p>
  </section>
</template>

<style scoped>
.cr {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.grid {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 1px;
  background: var(--line);
  border: 1px solid var(--line);
}
</style>
