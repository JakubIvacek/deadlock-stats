<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { searchPlayers } from '../api'
import { useAsync } from '../composables/useAsync'
import AsyncView from '../components/AsyncView.vue'
import EmptyState from '../components/EmptyState.vue'
import Skeleton from '../components/Skeleton.vue'

const { t } = useI18n()
const route = useRoute()
const q = computed(() => (typeof route.query.q === 'string' ? route.query.q.trim() : ''))
const { data, loading, error, reload } = useAsync(() => (q.value ? searchPlayers(q.value) : Promise.resolve([])))
</script>

<template>
  <h1 class="d title">{{ t('search.title') }}</h1>
  <EmptyState v-if="!q" :title="t('search.enterQuery')" :body="t('search.enterQueryBody')" />
  <AsyncView v-else :loading="loading" :error="error" @retry="reload">
    <template #loading>
      <div class="p"><Skeleton :rows="6" :row-height="52" :label="t('common.loading')" /></div>
    </template>
    <template v-if="data">
      <p class="note" role="status">{{ t('search.results', { n: data.length, q }, data.length) }}</p>
      <EmptyState v-if="!data.length" :title="t('search.noResults', { q })" :body="t('search.noResultsBody')" />
      <ul v-else class="p list">
        <li v-for="r in data" :key="r.accountId">
          <RouterLink class="row" :to="{ name: 'player', params: { accountId: r.accountId } }">
            <img v-if="r.avatarUrl" :src="r.avatarUrl" alt="" width="36" height="36" />
            <span v-else class="av" aria-hidden="true" />
            <span class="nm">{{ r.name }}</span>
            <span class="m note">{{ t('player.accountId', { id: r.accountId }) }}</span>
          </RouterLink>
        </li>
      </ul>
    </template>
  </AsyncView>
</template>

<style scoped>
.title {
  font-size: 32px;
  line-height: 1.1;
  color: var(--brass);
}
.list {
  list-style: none;
  margin: 0;
  padding: 0;
}
.row {
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 56px;
  padding: 6px 14px;
  border-top: 1px solid var(--row);
  color: var(--text);
  text-decoration: none;
}
li:first-child .row {
  border-top: none;
}
.row:hover {
  background: var(--panel2);
}
.row:hover .nm {
  color: var(--brass-hi);
}
img,
.av {
  width: 36px;
  height: 36px;
  flex: none;
  border: 1px solid var(--rule);
  background: var(--panel2);
}
.nm {
  flex: 1;
  min-width: 0;
  font-weight: 500;
  overflow-wrap: anywhere;
}
</style>
