<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { getLeaderboard } from '../api'
import { useAsync } from '../composables/useAsync'
import type { LeaderboardRegion } from '../types/deadlock'
import AsyncView from '../components/AsyncView.vue'
import Chips from '../components/Chips.vue'
import EmptyState from '../components/EmptyState.vue'
import Skeleton from '../components/Skeleton.vue'
import LeaderboardTable from '../components/leaderboard/LeaderboardTable.vue'

const REGIONS: readonly LeaderboardRegion[] = ['Europe', 'NAmerica', 'SAmerica', 'Asia', 'Oceania']

const { t } = useI18n()
const route = useRoute()
const router = useRouter()

const region = computed<LeaderboardRegion>(() => REGIONS.find((r) => r === route.query.region) ?? 'Europe')
const options = computed(() => REGIONS.map((r) => ({ value: r, label: t(`region.${r}`) })))
const regionName = computed(() => t(`region.${region.value}`))

const { data, loading, error, reload } = useAsync(() => getLeaderboard(region.value))

function pick(value: string) {
  router.replace({ name: 'leaderboard', query: { region: value } })
}
</script>

<template>
  <h1 class="d title">{{ t('leaderboard.title') }}</h1>
  <p class="note">{{ t('leaderboard.intro') }}</p>
  <Chips :options="options" :model-value="region" :label="t('leaderboard.region')" @update:model-value="pick" />
  <AsyncView :loading="loading" :error="error" @retry="reload">
    <template #loading>
      <div class="p"><Skeleton :rows="12" :row-height="40" :label="t('common.loading')" /></div>
    </template>
    <template v-if="data">
      <EmptyState v-if="!data.length" :title="t('leaderboard.empty', { region: regionName })" :body="t('leaderboard.emptyBody')" />
      <LeaderboardTable v-else :entries="data" :title="t('leaderboard.panelTitle', { region: regionName, n: data.length })" />
    </template>
  </AsyncView>
</template>

<style scoped>
.title {
  font-size: 32px;
  line-height: 1.1;
  color: var(--brass);
}
</style>
