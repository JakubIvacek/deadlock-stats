<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { MAX_FAVORITES, MAX_RECENTS, usePlayerLists } from '../composables/usePlayerLists'
import EmptyState from '../components/EmptyState.vue'
import Panel from '../components/Panel.vue'
import SearchBox from '../components/SearchBox.vue'
import SectionHead from '../components/SectionHead.vue'
import PlayerRow from '../components/player/PlayerRow.vue'

const { t } = useI18n()
const router = useRouter()
const { favorites, recents, removeFavorite, clearRecents } = usePlayerLists()
const selected = ref<number[]>([])
const canCompare = computed(() => selected.value.length === 2)

function select(id: number, checked: boolean) {
  selected.value = checked ? [...selected.value.filter((x) => x !== id), id].slice(0, 2) : selected.value.filter((x) => x !== id)
}

function compare() {
  if (!canCompare.value) return
  router.push({ name: 'compare', query: { a: String(selected.value[0]), b: String(selected.value[1]) } })
}

function drop(id: number, remove: (id: number) => void) {
  selected.value = selected.value.filter((x) => x !== id)
  remove(id)
}
</script>

<template>
  <h1 class="d title">{{ t('players.title') }}</h1>
  <section class="p find" aria-labelledby="pl-find">
    <div class="body">
      <h2 id="pl-find" class="sh">{{ t('players.find') }}</h2>
      <p class="note">{{ t('home.findBody') }}</p>
      <SearchBox input-id="players-search" large />
    </div>
  </section>

  <div class="bar" role="group" :aria-label="t('players.compareBar')">
    <p class="note" role="status">{{ t('players.selected', { n: selected.length }) }}</p>
    <button type="button" class="btn" :disabled="!canCompare" @click="compare">{{ t('players.compare') }}</button>
  </div>

  <div class="cols">
    <div class="grow">
      <SectionHead id="fav-h" :title="t('players.favorites')" :aside="t('players.favoritesNote', { n: MAX_FAVORITES })">
        <Panel>
          <ul v-if="favorites.length" class="list">
            <PlayerRow
              v-for="p in favorites"
              :key="p.accountId"
              :player="p"
              selectable
              :selected="selected.includes(p.accountId)"
              :select-disabled="selected.length >= 2"
              removable
              @select="select(p.accountId, $event)"
              @remove="drop(p.accountId, removeFavorite)"
            />
          </ul>
          <EmptyState v-else :title="t('players.noFavorites')" :body="t('players.noFavoritesBody')" />
        </Panel>
      </SectionHead>
    </div>
    <div class="rail">
      <SectionHead id="rec-h" :title="t('players.recents')" :aside="t('players.recentsNote', { n: MAX_RECENTS })">
        <Panel>
          <ul v-if="recents.length" class="list">
            <PlayerRow
              v-for="p in recents"
              :key="p.accountId"
              :player="p"
              selectable
              :selected="selected.includes(p.accountId)"
              :select-disabled="selected.length >= 2"
              @select="select(p.accountId, $event)"
            />
          </ul>
          <EmptyState v-else :title="t('players.noRecents')" :body="t('players.noRecentsBody')" />
          <template v-if="recents.length" #foot>
            <button type="button" class="btn ghost clr" @click="clearRecents">{{ t('players.clear') }}</button>
          </template>
        </Panel>
      </SectionHead>
    </div>
  </div>
</template>

<style scoped>
.title {
  font-size: 32px;
  line-height: 1.1;
  color: var(--brass);
}
.body {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 10px;
  padding: 16px 20px;
}
.body :deep(.sbox) {
  align-self: stretch;
}
.bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 16px;
}
.btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}
.btn:focus-visible,
.clr:focus-visible {
  outline: 2px solid var(--brass);
  outline-offset: 2px;
}
.list {
  list-style: none;
  margin: 0;
  padding: 0;
}
.clr {
  min-height: 36px;
}
</style>
