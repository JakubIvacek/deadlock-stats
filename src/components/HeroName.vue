<script setup lang="ts">
import type { Hero } from '../types/deadlock'
import HeroIcon from './HeroIcon.vue'

withDefaults(defineProps<{ hero: Hero; size?: number; link?: boolean }>(), { size: 22, link: true })
</script>

<template>
  <span class="hn">
    <HeroIcon :hero="hero" :size="size" />
    <RouterLink v-if="link" :to="{ name: 'hero', params: { slug: hero.slug } }">{{ hero.name }}</RouterLink>
    <template v-else>{{ hero.name }}</template>
  </span>
</template>

<style scoped>
.hn {
  display: flex;
  align-items: center;
  gap: 8px;
}
</style>
