<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import AvatarMark from '../AvatarMark.vue'
import type { PlayerSnapshot } from '../../composables/usePlayerLists'

const props = defineProps<{ player: PlayerSnapshot; selectable?: boolean; selected?: boolean; removable?: boolean; selectDisabled?: boolean }>()
defineEmits<{ select: [checked: boolean]; remove: [] }>()
const { t } = useI18n()
const checkId = `pr-${props.player.accountId}-${Math.random().toString(36).slice(2, 7)}`
</script>

<template>
  <li class="pr">
    <template v-if="selectable">
      <input
        :id="checkId"
        type="checkbox"
        class="ck"
        :checked="selected"
        :disabled="selectDisabled && !selected"
        @change="$emit('select', ($event.target as HTMLInputElement).checked)"
      />
      <label :for="checkId" class="sr">{{ t('players.selectToCompare', { name: player.name }) }}</label>
    </template>
    <RouterLink class="lnk" :to="{ name: 'player', params: { accountId: player.accountId } }">
      <AvatarMark :url="player.avatarUrl" :name="player.name" :size="36" />
      <span class="who">
        <span class="nm">{{ player.name }}</span>
        <span class="note m">{{ t('player.accountId', { id: player.accountId }) }}</span>
      </span>
      <span v-if="player.rankLabel" class="rk">
        <img v-if="player.rankImageUrl" :src="player.rankImageUrl" alt="" width="24" height="24" />
        {{ player.rankLabel }}
      </span>
    </RouterLink>
    <button v-if="removable" type="button" class="rm" :aria-label="t('players.remove', { name: player.name })" :title="t('players.removeShort')" @click="$emit('remove')">
      <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" focusable="false"><path d="M3 3 L13 13 M13 3 L3 13" fill="none" stroke="currentColor" stroke-width="1.8" /></svg>
    </button>
  </li>
</template>

<style scoped>
.pr {
  display: flex;
  align-items: center;
  gap: 4px;
  min-height: 56px;
  padding: 0 4px 0 8px;
  border-top: 1px solid var(--row);
}
.pr:first-child {
  border-top: none;
}
.pr:hover {
  background: var(--panel2);
}
.ck {
  flex: none;
  width: 20px;
  height: 20px;
  margin: 0 8px 0 4px;
  accent-color: var(--brass);
  cursor: pointer;
}
.ck:focus-visible {
  outline: 2px solid var(--brass);
  outline-offset: 2px;
}
.lnk {
  flex: 1;
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 56px;
  color: var(--text);
  text-decoration: none;
}
.lnk:hover .nm {
  color: var(--brass-hi);
}
.who {
  display: flex;
  flex-direction: column;
  min-width: 0;
  flex: 1;
}
.nm {
  font-weight: 500;
  overflow-wrap: anywhere;
}
.rk {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--muted);
  flex: none;
}
.rk img {
  object-fit: contain;
}
.rm {
  flex: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  border: none;
  background: transparent;
  color: var(--muted);
  cursor: pointer;
}
.rm:hover {
  color: var(--brass-hi);
}
.rm:focus-visible {
  outline: 2px solid var(--brass);
  outline-offset: -4px;
}
@media (max-width: 480px) {
  .rk {
    display: none;
  }
}
</style>
