<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import { usePlayerSearch } from '../composables/usePlayerSearch'

withDefaults(defineProps<{ inputId?: string; large?: boolean }>(), { inputId: 'site-search', large: false })
const { t } = useI18n()
const { query, submit } = usePlayerSearch()
</script>

<template>
  <form class="sbox" :class="{ large }" role="search" @submit.prevent="submit">
    <label :for="inputId" class="sr">{{ t('search.label') }}</label>
    <input :id="inputId" v-model="query" type="search" :placeholder="t('search.placeholder')" autocomplete="off" />
    <button type="submit">{{ t('search.submit') }}</button>
  </form>
</template>

<style scoped>
.sbox {
  display: flex;
  align-items: center;
  flex: 0 1 340px;
  margin-left: auto;
  border: 1px solid var(--rule);
  background: var(--pg);
}
.sbox:focus-within {
  outline: 2px solid var(--brass);
  outline-offset: 2px;
}
input {
  flex: 1;
  min-width: 0;
  height: 44px;
  padding: 0 10px;
  border: none;
  background: transparent;
  color: var(--text);
  font: 13px var(--font-ui);
}
input:focus-visible {
  outline: none;
}
button {
  height: 44px;
  padding: 0 14px;
  border: none;
  background: var(--brass);
  color: var(--pg);
  font: 600 13px var(--font-ui);
  cursor: pointer;
}
button:hover {
  background: var(--brass-hi);
}
button:focus-visible {
  outline-offset: -4px;
  outline-color: var(--pg);
}
.sbox.large {
  flex: 1 1 auto;
  margin-left: 0;
  max-width: 640px;
}
.large input {
  height: 52px;
  padding: 0 14px;
  font-size: 16px;
}
.large button {
  height: 52px;
  padding: 0 22px;
  font-size: 14px;
}
</style>
