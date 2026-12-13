<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import type { AsyncError } from '../composables/useAsync'
import { waitLabel } from '../utils/format'

const props = defineProps<{ error: AsyncError }>()
defineEmits<{ retry: [] }>()
const { t, locale } = useI18n()

const rateLimited = computed(() => props.error.retryAfterS != null)
const notFound = computed(() => props.error.status === 404)
</script>

<template>
  <div class="es p" role="alert">
    <h2 class="d title">{{ notFound ? t('error.notFoundTitle') : t('error.title') }}</h2>
    <p v-if="rateLimited">{{ t('error.retryAfter', { wait: waitLabel(error.retryAfterS ?? 0, locale) }) }}</p>
    <p v-else-if="notFound">{{ t('error.notFoundBody') }}</p>
    <p v-else>{{ t('error.body') }}</p>
    <details class="note">
      <summary>{{ t('error.details') }}</summary>
      <p class="m raw">{{ error.message }}</p>
    </details>
    <div class="acts">
      <button v-if="!notFound" type="button" class="btn" @click="$emit('retry')">{{ t('error.retry') }}</button>
      <RouterLink class="btn ghost" to="/">{{ t('error.home') }}</RouterLink>
    </div>
  </div>
</template>

<style scoped>
.es {
  padding: 24px;
  gap: 10px;
  align-items: flex-start;
}
.title {
  font-size: 28px;
  line-height: 1.1;
  color: var(--brass);
}
summary {
  cursor: pointer;
  min-height: 24px;
}
.raw {
  margin-top: 6px;
  overflow-wrap: anywhere;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 6px;
}
</style>
