<script setup lang="ts">
defineProps<{ labelledby?: string }>()
</script>

<template>
  <section class="fr" :aria-labelledby="labelledby"><slot /></section>
</template>
