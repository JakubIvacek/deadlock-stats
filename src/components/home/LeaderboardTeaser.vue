<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import type { LeaderboardEntry, LeaderboardRegion } from '../../types/deadlock'
import HeroIcon from '../HeroIcon.vue'
import Panel from '../Panel.vue'

defineProps<{ entries: LeaderboardEntry[]; region: LeaderboardRegion }>()
const { t } = useI18n()
</script>

<template>
  <Panel :title="t('home.leaderboardTitle', { region: t(`region.${region}`), n: entries.length })">
    <table class="t">
      <caption class="sr">{{ t('home.leaderboardCaption') }}</caption>
      <thead>
        <tr>
          <th scope="col" class="n" style="width: 12%">#</th>
          <th scope="col" style="width: 40%">{{ t('home.player') }}</th>
          <th scope="col" style="width: 48%">{{ t('home.topHeroes') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="e in entries" :key="e.rank">
          <td class="n" :class="e.rank <= 3 ? 'brass' : 'muted'">{{ e.rank }}</td>
          <th scope="row" class="rh">{{ e.name }}</th>
          <td>
            <span v-if="e.topHeroes.length" class="heroes">
              <HeroIcon v-for="h in e.topHeroes" :key="h.id" :hero="h" :size="24" :decorative="false" />
            </span>
            <span v-else class="muted">{{ t('home.noneListed') }}</span>
          </td>
        </tr>
      </tbody>
    </table>
    <template #foot>
      <RouterLink class="more" :to="{ name: 'leaderboard', query: { region } }">{{ t('home.fullBoard') }}</RouterLink>
    </template>
  </Panel>
</template>

<style scoped>
.heroes {
  display: flex;
  gap: 4px;
}
.more {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
}
.brass {
  color: var(--brass);
}
</style>
