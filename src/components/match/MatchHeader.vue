<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import type { MatchDetail } from '../../types/deadlock'
import { duration, unixDateTime } from '../../utils/format'
import { rankLabel } from '../../utils/rank'
import KpiStat from '../KpiStat.vue'
import StatStrip from '../StatStrip.vue'
import WinLossMark from '../WinLossMark.vue'

const props = defineProps<{ match: MatchDetail; viewerId: number | null }>()
const { t } = useI18n()

const viewer = computed(() => props.match.teams.flatMap((tm) => tm.players).find((p) => p.accountId === props.viewerId) ?? null)
const viewerWon = computed(() => (viewer.value ? viewer.value.team === props.match.winningTeam : null))
const winnerName = computed(() => t('match.team', { letter: props.match.winningTeam === 0 ? 'A' : 'B' }))
const kills = computed(() => `${props.match.teams[0].kills} : ${props.match.teams[1].kills}`)
const hasRanks = computed(() => props.match.averageRank.some(Boolean))
</script>

<template>
  <section class="p head" aria-labelledby="mt-h1">
    <div class="id">
      <WinLossMark v-if="viewerWon !== null" :won="viewerWon" :size="40" />
      <div class="who">
        <h1 id="mt-h1" class="d">{{ t('match.title', { id: match.matchId }) }}</h1>
        <span v-if="viewer && viewerWon !== null" class="note">
          {{ viewerWon ? t('match.win') : t('match.loss') }} {{ t('match.kpi.viewedAs', { name: viewer.name }) }}
        </span>
        <span v-else class="note">{{ t('match.kpi.teamWon', { team: winnerName }) }}</span>
      </div>
    </div>
    <StatStrip class="strip">
      <KpiStat :label="t('match.kpi.winner')" :value="winnerName" />
      <KpiStat :label="t('match.kpi.started')" :value="unixDateTime(match.startTime)" />
      <KpiStat :label="t('match.kpi.duration')" :value="duration(match.durationS)" />
      <KpiStat :label="t('match.kpi.mode')" :value="t(`match.modes.${match.mode}`)" />
      <KpiStat :label="t('match.kpi.kills')" :value="kills" :sub="t('match.kpi.killsSub')" />
      <template v-if="hasRanks">
        <KpiStat v-for="n in [0, 1]" :key="n" :label="t('match.kpi.avgRank', { team: t('match.team', { letter: n === 0 ? 'A' : 'B' }) })" :value="match.averageRank[n] ? rankLabel(match.averageRank[n]!) : '-'" />
      </template>
    </StatStrip>
  </section>
</template>

<style scoped>
.head {
  flex-direction: row;
  flex-wrap: wrap;
  align-items: center;
}
.id {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 16px;
  flex: 1 1 280px;
  min-width: 0;
}
.who {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
}
h1 {
  font-size: 28px;
  line-height: 1.1;
  color: var(--brass);
  overflow-wrap: anywhere;
}
.strip {
  flex: 3 1 560px;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
}
@container pg (max-width: 639px) {
  h1 {
    font-size: 22px;
  }
  .id {
    padding: 12px;
  }
}
</style>
