<script setup lang="ts">
defineProps<{ id: string; title: string; aside?: string }>()
</script>

<template>
  <section :aria-labelledby="id" class="section">
    <div class="head">
      <h2 :id="id" class="sh">{{ title }}</h2>
      <p v-if="aside" class="note">{{ aside }}</p>
    </div>
    <slot />
  </section>
</template>

<style scoped>
.section {
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-width: 0;
}
.head {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
</style>
