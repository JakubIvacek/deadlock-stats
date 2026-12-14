<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { MIN_HERO_MATCHES } from '../config'
import { loadHomeData } from '../composables/useHomeData'
import { useAsync } from '../composables/useAsync'
import { summarizeHeroes } from '../utils/heroStats'
import { num, pct } from '../utils/format'
import DegradedNote from '../components/DegradedNote.vue'
import AsyncView from '../components/AsyncView.vue'
import BarValue from '../components/BarValue.vue'
import Panel from '../components/Panel.vue'
import PickBar from '../components/PickBar.vue'
import SectionHead from '../components/SectionHead.vue'
import Skeleton from '../components/Skeleton.vue'
import WinBar from '../components/WinBar.vue'
import FindProfile from '../components/home/FindProfile.vue'
import HeroBoard from '../components/home/HeroBoard.vue'
import LeaderboardTeaser from '../components/home/LeaderboardTeaser.vue'
import PatchCard from '../components/home/PatchCard.vue'
import PatchList from '../components/home/PatchList.vue'
import SpotCard from '../components/home/SpotCard.vue'
import TierTable from '../components/home/TierTable.vue'

const { t } = useI18n()
let force = false
const { data, loading, error, reload } = useAsync(() => {
  const f = force
  force = false
  return loadHomeData(f)
})
const summary = computed(() => (data.value ? summarizeHeroes(data.value.heroes) : null))
const count = computed(() => data.value?.heroes.length ?? 0)

function retry() {
  force = true
  reload()
}
</script>

<template>
  <h1 class="sr">{{ t('home.title') }}</h1>
  <AsyncView :loading="loading" :error="error" @retry="retry">
    <template #loading>
      <div class="cols">
        <div class="p band"><Skeleton :rows="6" :row-height="30" :label="t('common.loading')" /></div>
        <div class="p band"><Skeleton :rows="5" :row-height="40" /></div>
        <div class="p band"><Skeleton :rows="5" :row-height="40" /></div>
      </div>
      <FindProfile />
      <div class="p"><Skeleton :rows="14" :row-height="32" /></div>
    </template>
    <template v-if="data && summary">
      <div class="cols">
        <PatchCard :data="data" :summary="summary" class="band" />
        <HeroBoard :title="t('home.winLeaders')" :sub="t('home.topOf', { n: count })" :heroes="summary.winLeaders">
          <template #default="{ row }">
            <BarValue><span class="m">{{ pct(row.winRate, 2) }}</span><WinBar :rate="row.winRate" /></BarValue>
          </template>
        </HeroBoard>
        <HeroBoard :title="t('home.mostPicked')" :sub="t('home.shareOfMatches')" :heroes="summary.pickLeaders">
          <template #default="{ row }">
            <BarValue><span class="m">{{ pct(row.pickRate, 1) }}</span><PickBar :frac="row.pickRate / summary.maxPick" :width="36" /></BarValue>
          </template>
        </HeroBoard>
        <Panel v-if="summary.sleeper && summary.longOdds" :title="t('home.worthALook')" class="spots">
          <SpotCard :label="t('home.sleeper')" :row="summary.sleeper" :metric="t('home.sleeperMetric')" />
          <SpotCard :label="t('home.longOdds')" :row="summary.longOdds" :metric="t('home.longOddsMetric', { n: count })" />
        </Panel>
      </div>
      <p class="note thr">{{ t('home.threshold', { n: num(MIN_HERO_MATCHES), window: t(data.window.fromPatch ? 'home.windowShortPatch' : 'home.windowShortRolling') }) }}</p>
      <FindProfile />
      <div class="cols">
        <div class="grow">
          <SectionHead id="tier-list" :title="t('home.tierList')" :aside="t('home.sortHint')">
            <TierTable :heroes="data.heroes" />
          </SectionHead>
        </div>
        <div class="rail stack">
          <SectionHead id="lb-h" :title="t('home.leaderboard')">
            <Panel v-if="data.degraded.includes('leaderboard')"><DegradedNote part="leaderboard" @retry="retry" /></Panel>
            <LeaderboardTeaser v-else :entries="data.leaderboard.slice(0, 10)" :region="data.leaderboardRegion" />
          </SectionHead>
          <SectionHead id="patches" :title="t('home.patches')" :aside="t('home.patchesNote')">
            <PatchList :patches="data.patches" />
          </SectionHead>
        </div>
      </div>
    </template>
  </AsyncView>
</template>

<style scoped>
.band {
  flex: 1 1 300px;
}
.spots {
  flex: 1 1 240px;
}
.thr {
  margin-top: -8px;
}
</style>
