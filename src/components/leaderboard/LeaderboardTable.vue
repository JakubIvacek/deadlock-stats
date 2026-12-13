<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import type { LeaderboardEntry } from '../../types/deadlock'
import HeroName from '../HeroName.vue'
import Panel from '../Panel.vue'

defineProps<{ entries: LeaderboardEntry[]; title: string }>()
const { t } = useI18n()
</script>

<template>
  <Panel :title="title">
    <table class="t rt">
      <caption class="sr">{{ t('leaderboard.caption') }}</caption>
      <thead>
        <tr>
          <th scope="col" class="n" style="width: 10%">#</th>
          <th scope="col" style="width: 34%">{{ t('home.player') }}</th>
          <th scope="col" style="width: 56%">{{ t('home.topHeroes') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(e, i) in entries" :key="`${e.rank}-${i}`">
          <td class="n" :class="e.rank <= 3 ? 'brass' : 'muted'">{{ e.rank }}</td>
          <th scope="row" class="rh name">{{ e.name }}</th>
          <td class="x fullrow">
            <span v-if="e.topHeroes.length" class="heroes">
              <HeroName v-for="h in e.topHeroes" :key="h.id" :hero="h" :size="24" />
            </span>
            <span v-else class="muted">{{ t('home.noneListed') }}</span>
          </td>
        </tr>
      </tbody>
    </table>
  </Panel>
</template>

<style scoped>
.heroes {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 16px;
}
.brass {
  color: var(--brass);
}
.name {
  overflow-wrap: anywhere;
}
@container pg (max-width: 639px) {
  .x::before {
    content: none;
  }
  .name {
    white-space: normal !important;
  }
}
</style>
