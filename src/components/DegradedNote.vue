<script setup lang="ts">
import { useI18n } from 'vue-i18n'

defineProps<{ part: string }>()
defineEmits<{ retry: [] }>()
const { t } = useI18n()
</script>

<template>
  <div class="dg" role="status">
    <span>{{ t('error.partFailed', { part: t(`parts.${part}`) }) }}</span>
    <button type="button" class="btn ghost" @click="$emit('retry')">{{ t('error.retry') }}</button>
  </div>
</template>

<style scoped>
.dg {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 12px;
  padding: 10px 12px;
  font-size: 13px;
  color: var(--muted);
}
.btn {
  min-height: 44px;
}
</style>
