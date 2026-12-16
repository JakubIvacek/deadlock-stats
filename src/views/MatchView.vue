<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { getMatch } from '../api'
import { useAsync } from '../composables/useAsync'
import AsyncView from '../components/AsyncView.vue'
import DegradedNote from '../components/DegradedNote.vue'
import NotFoundPanel from '../components/NotFoundPanel.vue'
import SectionHead from '../components/SectionHead.vue'
import Skeleton from '../components/Skeleton.vue'
import MatchHeader from '../components/match/MatchHeader.vue'
import MatchScoreboard from '../components/match/MatchScoreboard.vue'
import MatchTimeline from '../components/match/MatchTimeline.vue'
import SoulsChart from '../components/match/SoulsChart.vue'

const { t } = useI18n()
const route = useRoute()

const MAX_MATCH_ID = 999_999_999_999
const MAX_ACCOUNT_ID = 0xffffffff
const matchId = computed(() => Number(route.params.matchId))
const validId = computed(() => /^\d+$/.test(String(route.params.matchId)) && matchId.value > 0 && matchId.value <= MAX_MATCH_ID)
/** The player the user came from (?p=): used for the result and the highlighted row. */
const viewerId = computed(() => {
  const raw = route.query.p
  const n = typeof raw === 'string' && /^\d+$/.test(raw) ? Number(raw) : NaN
  return n > 0 && n <= MAX_ACCOUNT_ID ? n : null
})
const { data, loading, error, reload } = useAsync(() => (validId.value ? getMatch(matchId.value) : Promise.resolve(null)))
const maxNetWorth = computed(() => Math.max(1, ...(data.value?.teams.flatMap((tm) => tm.players.map((p) => p.netWorth)) ?? [])))
// Winner first, as the loser's board is read in comparison.
const teams = computed(() => (data.value ? [...data.value.teams].sort((a, b) => Number(b.won) - Number(a.won)) : []))
</script>

<template>
  <NotFoundPanel v-if="!validId" :title="t('match.invalidTitle')" :body="t('match.invalidBody')" />
  <AsyncView v-else :loading="loading" :error="error" @retry="reload">
    <template #loading>
      <div class="p"><Skeleton :rows="2" :row-height="60" :label="t('common.loading')" /></div>
      <div class="p"><Skeleton :rows="7" :row-height="34" /></div>
      <div class="p"><Skeleton :rows="7" :row-height="34" /></div>
    </template>
    <template v-if="data">
      <MatchHeader :match="data" :viewer-id="viewerId" />
      <div v-if="data.degraded.length" class="p">
        <DegradedNote v-for="part in data.degraded" :key="part" :part="part" @retry="reload" />
      </div>
      <SectionHead id="sb-h" :title="t('match.scoreboard')" :aside="t('match.scoreboardNote')">
        <div class="stack">
          <MatchScoreboard v-for="tm in teams" :key="tm.team" :team="tm" :viewer-id="viewerId" :max-net-worth="maxNetWorth" />
        </div>
      </SectionHead>
      <div class="cols">
        <div class="grow"><SoulsChart :points="data.souls" /></div>
        <div class="rail"><MatchTimeline :events="data.events" /></div>
      </div>
    </template>
  </AsyncView>
</template>
