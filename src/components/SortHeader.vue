<script setup lang="ts">
defineProps<{ label: string; sort?: 'ascending' | 'descending' }>()
defineEmits<{ sort: [] }>()
</script>

<template>
  <th scope="col" :aria-sort="sort">
    <button type="button" class="sb" @click="$emit('sort')">
      {{ label }}<span class="sb-i" aria-hidden="true"></span>
    </button>
  </th>
</template>
