<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
const router = useRouter()
const query = ref('')
const MAX_ACCOUNT_ID = 0xffffffff
/** 32-bit account ids only; larger numbers are SteamID64 and go through search. */
function isAccountId(q: string): boolean {
  if (!/^\d{1,10}$/.test(q)) return false
  const n = Number(q)
  return n > 0 && n <= MAX_ACCOUNT_ID
}

function submit() {
  const q = query.value.trim()
  if (!q) return
  if (isAccountId(q)) router.push({ name: 'player', params: { accountId: q } })
  else router.push({ name: 'search', query: { q } })
}
</script>

<template>
  <form class="sbox" role="search" @submit.prevent="submit">
    <label for="site-search" class="sr">{{ t('search.label') }}</label>
    <input id="site-search" v-model="query" type="search" :placeholder="t('search.placeholder')" autocomplete="off" />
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
</style>
