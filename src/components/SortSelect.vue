<script setup lang="ts">
import { useId } from 'vue'
import { useI18n } from 'vue-i18n'
import type { SortDir } from '../composables/useSort'

defineProps<{ options: { key: string; label: string }[]; sortKey: string; dir: SortDir }>()
defineEmits<{ 'update:sortKey': [key: string]; toggle: [] }>()

const { t } = useI18n()
const id = useId()
</script>

<template>
  <div class="sortsel">
    <label :for="id">{{ t('sort.by') }}</label>
    <select
      :id="id"
      class="field"
      :value="sortKey"
      @change="$emit('update:sortKey', ($event.target as HTMLSelectElement).value)"
    >
      <option v-for="o in options" :key="o.key" :value="o.key">{{ o.label }}</option>
    </select>
    <button type="button" class="ck" @click="$emit('toggle')">
      {{ dir === 'asc' ? t('sort.ascending') : t('sort.descending') }}
    </button>
  </div>
</template>
