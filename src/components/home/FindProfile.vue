<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { usePlayerLists } from '../../composables/usePlayerLists'
import AvatarMark from '../AvatarMark.vue'
import SearchBox from '../SearchBox.vue'

const QUICK_LINKS = 4
const { t } = useI18n()
const { known } = usePlayerLists()
const quick = computed(() => known.value.slice(0, QUICK_LINKS))
</script>

<template>
  <section class="p find" aria-labelledby="find-h">
    <div class="body">
      <h2 id="find-h" class="d">{{ t('home.findTitle') }}</h2>
      <p class="note lead">{{ t('home.findBody') }}</p>
      <SearchBox input-id="home-search" large />
      <div v-if="quick.length" class="quick">
        <span class="note">{{ t('home.findQuick') }}</span>
        <ul>
          <li v-for="p in quick" :key="p.accountId">
            <RouterLink :to="{ name: 'player', params: { accountId: p.accountId } }">
              <AvatarMark :url="p.avatarUrl" :name="p.name" :size="24" />
              <span class="nm">{{ p.name }}</span>
            </RouterLink>
          </li>
        </ul>
        <RouterLink class="note all" :to="{ name: 'players' }">{{ t('home.findAll') }}</RouterLink>
      </div>
    </div>
  </section>
</template>

<style scoped>
.find {
  border-color: var(--rule);
}
.body {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 10px;
  padding: 18px 20px;
}
h2 {
  font-size: 26px;
  line-height: 1.1;
  color: var(--brass);
}
.lead {
  font-size: 13px;
}
.body :deep(.sbox) {
  align-self: stretch;
}
.quick {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px 12px;
}
ul {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  list-style: none;
  margin: 0;
  padding: 0;
}
ul a {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-height: 44px;
  padding: 0 12px 0 8px;
  border: 1px solid var(--line);
  color: var(--text);
  text-decoration: none;
  font-size: 13px;
}
ul a:hover {
  border-color: var(--rule);
  color: var(--brass-hi);
}
ul a:focus-visible,
.all:focus-visible {
  outline: 2px solid var(--brass);
  outline-offset: 2px;
}
.nm {
  max-width: 160px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.all {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
}
</style>
