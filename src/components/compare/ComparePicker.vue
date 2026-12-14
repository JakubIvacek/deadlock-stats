<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { searchPlayers } from '../../api'
import { usePlayerSearch, isAccountId } from '../../composables/usePlayerSearch'
import { usePlayerLists } from '../../composables/usePlayerLists'
import type { PlayerSearchResult } from '../../types/deadlock'
import AvatarMark from '../AvatarMark.vue'
import EmptyState from '../EmptyState.vue'

const props = defineProps<{ title: string; exclude: number | null; inputId: string }>()
const emit = defineEmits<{ pick: [accountId: number] }>()
const { t } = useI18n()
const { known } = usePlayerLists()
const { query } = usePlayerSearch()
const results = ref<PlayerSearchResult[] | null>(null)
const busy = ref(false)
const failed = ref(false)
const same = ref(false)
const choices = computed(() => known.value.filter((p) => p.accountId !== props.exclude))
let run = 0

function choose(id: number) {
  if (id === props.exclude) {
    same.value = true
    return
  }
  same.value = false
  emit('pick', id)
}

async function submit() {
  const q = query.value.trim()
  if (!q) return
  if (isAccountId(q)) return choose(Number(q))
  const mine = ++run
  busy.value = true
  failed.value = false
  same.value = false
  try {
    const found = await searchPlayers(q)
    if (mine === run) results.value = found
  } catch {
    if (mine === run) {
      failed.value = true
      results.value = null
    }
  } finally {
    if (mine === run) busy.value = false
  }
}
</script>

<template>
  <section class="p pick" :aria-labelledby="`${inputId}-h`">
    <div class="ph"><h3 :id="`${inputId}-h`">{{ title }}</h3></div>
    <div class="body">
      <form class="f" role="search" @submit.prevent="submit">
        <label :for="inputId" class="sr">{{ t('search.label') }}</label>
        <input :id="inputId" v-model="query" class="field" type="search" :placeholder="t('search.placeholder')" autocomplete="off" />
        <button type="submit" class="btn" :disabled="busy">{{ t('search.submit') }}</button>
      </form>
      <p v-if="same" class="note" role="status">{{ t('compare.samePlayer') }}</p>
      <p v-if="failed" class="note" role="alert">{{ t('compare.searchFailed') }}</p>
      <template v-if="results">
        <p class="note" role="status">{{ t('search.results', { n: results.length, q: query.trim() }, results.length) }}</p>
        <ul v-if="results.length" class="list">
          <li v-for="r in results" :key="r.accountId">
            <button type="button" class="row" @click="choose(r.accountId)">
              <AvatarMark :url="r.avatarUrl" :name="r.name" :size="32" />
              <span class="nm">{{ r.name }}</span>
              <span class="note m">{{ t('player.accountId', { id: r.accountId }) }}</span>
            </button>
          </li>
        </ul>
      </template>
      <div v-if="choices.length" class="known">
        <h4 class="note">{{ t('compare.orPick') }}</h4>
        <ul class="list">
          <li v-for="p in choices" :key="p.accountId">
            <button type="button" class="row" @click="choose(p.accountId)">
              <AvatarMark :url="p.avatarUrl" :name="p.name" :size="32" />
              <span class="nm">{{ p.name }}</span>
              <span v-if="p.rankLabel" class="note">{{ p.rankLabel }}</span>
            </button>
          </li>
        </ul>
      </div>
      <EmptyState v-else :title="t('compare.noKnown')" :body="t('compare.noKnownBody')" />
    </div>
  </section>
</template>

<style scoped>
.body {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 12px;
}
.f {
  display: flex;
  gap: 8px;
}
.f .field {
  flex: 1;
  min-width: 0;
  height: 44px;
}
.field:focus-visible,
.btn:focus-visible,
.row:focus-visible {
  outline: 2px solid var(--brass);
  outline-offset: 2px;
}
.list {
  list-style: none;
  margin: 0;
  padding: 0;
  border: 1px solid var(--line);
}
.list li + li {
  border-top: 1px solid var(--row);
}
.row {
  all: unset;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  min-height: 48px;
  padding: 4px 10px;
  cursor: pointer;
  color: var(--text);
}
.row:hover {
  background: var(--panel2);
  color: var(--brass-hi);
}
.row:focus-visible {
  outline-offset: -2px;
}
.nm {
  flex: 1;
  min-width: 0;
  overflow-wrap: anywhere;
}
.known h4 {
  margin-bottom: 6px;
  font-weight: 500;
}
</style>
