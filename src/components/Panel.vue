<script setup lang="ts">
defineProps<{ title?: string; sub?: string; headingId?: string }>()
</script>

<template>
  <section class="p" :aria-labelledby="title && headingId ? headingId : undefined">
    <div v-if="title || $slots.sub || sub" class="ph">
      <h3 v-if="title" :id="headingId">{{ title }}</h3>
      <span v-if="$slots.sub || sub"><slot name="sub">{{ sub }}</slot></span>
    </div>
    <slot />
    <div v-if="$slots.foot" class="p-foot"><slot name="foot" /></div>
  </section>
</template>
