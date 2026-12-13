<script setup lang="ts">
import type { AsyncError } from '../composables/useAsync'
import ErrorState from './ErrorState.vue'

defineProps<{ loading: boolean; error: AsyncError | null }>()
defineEmits<{ retry: [] }>()
</script>

<template>
  <ErrorState v-if="error" :error="error" @retry="$emit('retry')" />
  <slot v-else-if="loading" name="loading" />
  <slot v-else />
</template>
