<script setup lang="ts">
import { computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { getPlayerProfile } from '../api'
import { snapshotOf, usePlayerLists } from '../composables/usePlayerLists'
import { useAsync } from '../composables/useAsync'
import { kda, num, pct } from '../utils/format'
import { rankLabel } from '../utils/rank'
import { summarizeMatches } from '../utils/player'
import AvatarMark from '../components/AvatarMark.vue'
import DegradedNote from '../components/DegradedNote.vue'
import AsyncView from '../components/AsyncView.vue'
import EmptyState from '../components/EmptyState.vue'
import HeroName from '../components/HeroName.vue'
import KpiStat from '../components/KpiStat.vue'
import NotFoundPanel from '../components/NotFoundPanel.vue'
import Panel from '../components/Panel.vue'
import SectionHead from '../components/SectionHead.vue'
import Skeleton from '../components/Skeleton.vue'
import StatStrip from '../components/StatStrip.vue'
import FavoriteButton from '../components/player/FavoriteButton.vue'
import MatchesTable from '../components/player/MatchesTable.vue'

const { t } = useI18n()
const route = useRoute()
const accountId = computed(() => Number(route.params.accountId))
const MAX_ACCOUNT_ID = 0xffffffff
const validId = computed(() => Number.isInteger(accountId.value) && accountId.value > 0 && accountId.value <= MAX_ACCOUNT_ID)
const { data, loading, error, reload } = useAsync(() => (validId.value ? getPlayerProfile(accountId.value) : Promise.resolve(null)))
const { recordRecent } = usePlayerLists()
const snapshot = computed(() => (data.value ? snapshotOf(data.value) : null))
// A successful load counts as "viewed"; the list is stored locally, no extra requests.
watch(snapshot, (snap) => {
  if (snap) recordRecent(snap)
})
const RECENT_MATCHES = 20
const recent = computed(() => data.value?.matches.slice(0, RECENT_MATCHES) ?? [])
const summary = computed(() => (data.value ? summarizeMatches(recent.value) : null))
const hasMatches = computed(() => recent.value.length > 0)
const rankTrend = computed(() => {
  const withRank = recent.value.filter((m) => m.rank)
  if (withRank.length < 2) return null
  const newest = withRank[0].rank!
  const oldest = withRank[withRank.length - 1].rank!
  const score = (r: typeof newest) => r.tier * 10 + r.subrank
  if (score(newest) === score(oldest)) return null
  return { dir: score(newest) > score(oldest) ? 'rankUp' : 'rankDown', from: rankLabel(oldest) }
})
const rank = computed(() => data.value?.rank ?? data.value?.matches.find((m) => m.rank)?.rank ?? null)
const failedParts = computed(() => {
  const d = data.value?.degraded ?? []
  const out: string[] = []
  if (d.includes('profile')) out.push('profile')
  if (d.includes('rank') && !rank.value) out.push('rank')
  if (d.includes('tracked')) out.push('tracked')
  return out
})
const rankFromMatch = computed(() => !!data.value?.degraded.includes('rank') && !!rank.value)
</script>

<template>
  <NotFoundPanel v-if="!validId" :title="t('player.invalidTitle')" :body="t('player.invalidBody')" />
  <AsyncView v-else :loading="loading" :error="error" @retry="reload">
    <template #loading>
      <div class="p"><Skeleton :rows="2" :row-height="60" :label="t('common.loading')" /></div>
      <div class="p"><Skeleton :rows="10" :row-height="34" /></div>
    </template>
    <template v-if="data && summary">
      <section class="p head" aria-labelledby="pl-h1">
        <div class="id">
          <img v-if="rank?.imageUrl" :src="rank.imageUrl" :alt="t('player.rankBadge', { rank: rankLabel(rank) })" width="72" height="72" class="rk" />
          <div class="who">
            <div class="nm">
              <AvatarMark :url="data.avatarUrl" :name="data.name" :size="28" />
              <h1 id="pl-h1" class="d" :title="data.name">{{ data.name }}</h1>
            </div>
            <span v-if="rank" class="rankname">{{ rankLabel(rank) }}</span>
            <span v-else class="note">{{ t('player.unranked') }}</span>
            <span v-if="rankTrend" class="note">{{ t('player.kpi.rankTrend', { dir: t(`player.${rankTrend.dir}`), from: rankTrend.from, n: recent.length }) }}</span>
            <span class="note m">{{ t('player.accountId', { id: data.accountId }) }}</span>
          <div v-if="snapshot" class="acts">
            <FavoriteButton :snapshot="snapshot" />
            <RouterLink class="btn ghost" :to="{ name: 'compare', query: { a: String(data.accountId) } }">{{ t('compare.action') }}</RouterLink>
          </div>
          </div>
        </div>
        <StatStrip v-if="hasMatches" class="strip">
          <KpiStat :label="t('player.kpi.last', { n: summary.count })" :value="t('player.kpi.wl', { w: summary.wins, l: summary.losses })" :sub="t('player.kpi.winRate', { n: pct(summary.winRate, 0) })" />
          <KpiStat :label="t('player.kpi.kda')" :value="summary.kda.toFixed(2)" :sub="`${summary.avgKills.toFixed(1)} / ${summary.avgDeaths.toFixed(1)} / ${summary.avgAssists.toFixed(1)}`" />
          <KpiStat :label="t('player.kpi.souls')" :value="num(Math.round(summary.avgNetWorth))" />
          <KpiStat :label="t('player.kpi.streak')" :value="summary.streak" :sub="t('player.kpi.streakSub')" />
          <KpiStat v-if="summary.mainHero" :label="t('player.kpi.main')" :value="summary.mainHero.name" :sub="t('player.kpi.mainSub', { n: summary.mainHero.count, total: summary.count })" />
        </StatStrip>
      </section>
      <aside v-if="data.tracked !== true || !hasMatches" class="cov" :aria-label="t('player.coverageLabel')">
        <b class="cb">{{ t('player.coverage') }}</b>
        <span>{{ t('player.coverageBody') }}</span>
      </aside>
      <div v-if="failedParts.length" class="p">
        <DegradedNote v-for="part in failedParts" :key="part" :part="part" @retry="reload" />
      </div>
      <p v-if="rankFromMatch" class="note" role="status">{{ t('player.rankFromMatch') }}</p>
      <div class="cols">
        <div class="grow">
          <SectionHead id="m-h" :title="t('player.matches')">
            <MatchesTable :matches="data.matches" :account-id="data.accountId" />
          </SectionHead>
        </div>
        <div class="rail stack">
          <SectionHead id="hs-h" :title="t('player.heroes')" :aside="t('player.heroesNote')">
            <Panel>
              <DegradedNote v-if="data.degraded.includes('heroStats')" part="heroStats" @retry="reload" />
              <EmptyState v-else-if="!data.heroStats.length" :title="t('player.noHeroes')" />
              <table v-else class="t rt">
                <caption class="sr">{{ t('player.heroesCaption') }}</caption>
                <thead>
                  <tr>
                    <th scope="col" style="width: 40%">{{ t('player.cols.hero') }}</th>
                    <th scope="col" class="n" style="width: 20%">{{ t('player.cols.winRate') }}</th>
                    <th scope="col" class="n" style="width: 22%">{{ t('player.cols.matches') }}</th>
                    <th scope="col" class="n" style="width: 18%">{{ t('player.cols.kda') }}</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="h in data.heroStats" :key="h.hero.id">
                    <th scope="row" class="rh"><HeroName :hero="h.hero" /></th>
                    <td class="n">{{ pct(h.matches ? h.wins / h.matches : 0, 1) }}</td>
                    <td class="n x" :data-l="t('player.cols.matches')">{{ num(h.matches) }}</td>
                    <td class="n x" :data-l="t('player.cols.kda')">{{ kda(h.kills, h.deaths, h.assists).toFixed(2) }}</td>
                  </tr>
                </tbody>
              </table>
            </Panel>
          </SectionHead>
          <SectionHead id="tm-h" :title="t('player.teammates')" :aside="t('player.teammatesNote')">
            <Panel>
              <DegradedNote v-if="data.degraded.includes('teammates')" part="teammates" @retry="reload" />
              <EmptyState v-else-if="!data.teammates.length" :title="t('player.noTeammates')" />
              <table v-else class="t rt">
                <caption class="sr">{{ t('player.teammatesCaption') }}</caption>
                <thead>
                  <tr>
                    <th scope="col" style="width: 40%">{{ t('player.cols.player') }}</th>
                    <th scope="col" class="n" style="width: 22%">{{ t('player.cols.winRate') }}</th>
                    <th scope="col" class="n" style="width: 20%">{{ t('player.cols.matches') }}</th>
                    <th scope="col" class="n" style="width: 18%">{{ t('player.cols.wins') }}</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="m in data.teammates" :key="m.accountId">
                    <th scope="row" class="rh">
                      <RouterLink :to="{ name: 'player', params: { accountId: m.accountId } }">{{ m.name ?? t('player.anonymous', { id: m.accountId }) }}</RouterLink>
                    </th>
                    <td class="n">{{ pct(m.matches ? m.wins / m.matches : 0, 1) }}</td>
                    <td class="n x" :data-l="t('player.cols.matches')">{{ m.matches }}</td>
                    <td class="n x" :data-l="t('player.cols.wins')">{{ m.wins }}</td>
                  </tr>
                </tbody>
              </table>
            </Panel>
          </SectionHead>
        </div>
      </div>
    </template>
  </AsyncView>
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
  flex: 1 1 420px;
  min-width: 0;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  gap: 8px;
  margin-top: 6px;
}
.acts .btn:focus-visible {
  outline: 2px solid var(--brass);
  outline-offset: 2px;
}
.rk {
  flex: none;
  object-fit: contain;
}
.who {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
}
.nm {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}
h1 {
  font-size: 32px;
  line-height: 1.1;
  color: var(--brass);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  min-width: 0;
}
.rankname {
  font-size: 14px;
}
.strip {
  flex: 2 1 620px;
}
.cov {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 12px;
  align-items: baseline;
  padding: 10px 14px;
  border: 1px dashed var(--rule);
  font-size: 13px;
}
.cb {
  color: var(--brass);
  font-size: 12px;
  letter-spacing: 0.08em;
}
.cov span {
  flex: 1 1 300px;
}
@container pg (max-width: 639px) {
  h1 {
    font-size: 24px;
  }
  .rk {
    width: 52px;
    height: 52px;
  }
  .id {
    gap: 10px;
    padding: 12px;
  }
}
</style>
