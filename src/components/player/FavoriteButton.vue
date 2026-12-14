<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { usePlayerLists, type PlayerSnapshot } from '../../composables/usePlayerLists'

const props = defineProps<{ snapshot: PlayerSnapshot }>()
const { t } = useI18n()
const { isFavorite, favoritesFull, toggleFavorite } = usePlayerLists()
const on = computed(() => isFavorite(props.snapshot.accountId))
const blocked = computed(() => !on.value && favoritesFull.value)
</script>

<template>
  <div class="fav">
    <button
      type="button"
      class="btn ghost star"
      :aria-pressed="on"
      :aria-label="on ? t('players.removeFavorite') : t('players.addFavorite')"
      :disabled="blocked"
      @click="toggleFavorite(snapshot)"
    >
      <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false">
        <path
          d="M12 2.8 L14.9 8.9 L21.5 9.7 L16.6 14.2 L17.9 20.8 L12 17.5 L6.1 20.8 L7.4 14.2 L2.5 9.7 L9.1 8.9 Z"
          :fill="on ? 'currentColor' : 'none'"
          stroke="currentColor"
          stroke-width="1.8"
          stroke-linejoin="round"
        />
      </svg>
      {{ on ? t('players.favorited') : t('players.favorite') }}
    </button>
    <span v-if="blocked" class="note" role="status">{{ t('players.favoritesFull') }}</span>
  </div>
</template>

<style scoped>
.fav {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.star {
  gap: 8px;
}
.star[aria-pressed='true'] {
  border-color: var(--brass);
  color: var(--brass-hi);
}
.star:focus-visible {
  outline: 2px solid var(--brass);
  outline-offset: 2px;
}
.star:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
