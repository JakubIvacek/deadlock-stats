<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import type { AsyncError } from '../../composables/useAsync'
import type { PlayerProfile } from '../../types/deadlock'
import AvatarMark from '../AvatarMark.vue'
import RankBadge from '../RankBadge.vue'

export interface SideState {
  data: PlayerProfile | null
  loading: boolean
  error: AsyncError | null
}

defineProps<{ side: SideState }>()
defineEmits<{ retry: [] }>()
const { t } = useI18n()
</script>

<template>
  <div class="sd" :aria-busy="side.loading">
    <template v-if="side.error">
      <p class="err" role="alert">{{ side.error.status === 404 ? t('compare.notFound') : t('compare.sideFailed') }}</p>
      <button v-if="side.error.status !== 404" type="button" class="btn ghost rt" @click="$emit('retry')">{{ t('error.retry') }}</button>
    </template>
    <div v-else-if="side.loading || !side.data" class="skel ph" role="status"><span class="sr">{{ t('common.loading') }}</span></div>
    <template v-else>
      <AvatarMark :url="side.data.avatarUrl" :name="side.data.name" :size="40" />
      <RouterLink class="nm" :to="{ name: 'player', params: { accountId: side.data.accountId } }">{{ side.data.name }}</RouterLink>
      <RankBadge v-if="side.data.rank" :rank="side.data.rank" :size="22" />
      <span v-else class="note">{{ t('player.unranked') }}</span>
      <span class="note m">{{ t('player.accountId', { id: side.data.accountId }) }}</span>
    </template>
  </div>
</template>

<style scoped>
.sd {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 4px;
  min-width: 0;
  text-transform: none;
  letter-spacing: 0;
  font-weight: 400;
  color: var(--text);
}
.nm {
  font-size: 16px;
  font-weight: 600;
  color: var(--brass);
  text-decoration: none;
  overflow-wrap: anywhere;
  white-space: normal;
}
.nm:hover {
  color: var(--brass-hi);
  text-decoration: underline;
}
.err {
  font-size: 13px;
  white-space: normal;
}
.ph {
  width: 100%;
  height: 80px;
}
.rt {
  min-height: 44px;
}
</style>
