<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { CORE_ITEM_PICK, MIN_PAIR_MATCHES } from '../config'
import { useHeroPage } from '../composables/useHeroPage'
import { leaders } from '../utils/heroStats'
import { deltaVs, num, pct } from '../utils/format'
import AsyncView from '../components/AsyncView.vue'
import BarValue from '../components/BarValue.vue'
import Callout from '../components/Callout.vue'
import DegradedNote from '../components/DegradedNote.vue'
import CalloutRow from '../components/CalloutRow.vue'
import ItemIcon from '../components/ItemIcon.vue'
import ItemTip from '../components/tooltip/ItemTip.vue'
import NotFoundPanel from '../components/NotFoundPanel.vue'
import Panel from '../components/Panel.vue'
import PickBar from '../components/PickBar.vue'
import SectionHead from '../components/SectionHead.vue'
import Skeleton from '../components/Skeleton.vue'
import AbilityRoutes from '../components/hero/AbilityRoutes.vue'
import HeroHeader from '../components/hero/HeroHeader.vue'
import MatchupTable from '../components/hero/MatchupTable.vue'

const { t } = useI18n()
const { data, loading, error, reload, missing } = useHeroPage()

const CORE_PREVIEW = 6
const core = computed(() =>
  (data.value?.items ?? [])
    .filter((i) => i.class === 'core')
    .sort((a, b) => b.pickRate - a.pickRate)
    .slice(0, CORE_PREVIEW),
)
const maxPick = computed(() => Math.max(0, ...core.value.map((i) => i.pickRate)) || 1)

const sampleOf = (rows: { matches: number }[]) => rows.map((r) => t('common.matches', { n: num(r.matches) })).join(', ')
const callouts = computed(() => {
  const d = data.value
  if (!d) return []
  const name = d.meta.hero.name
  const out: { label: string; heroes: typeof d.meta.hero[]; value: string; metric: string; sample: string; plainName?: string; positive?: boolean }[] = []
  if (d.degraded.includes('counters')) {
    out.push({ label: t('hero.matchups'), heroes: [], plainName: t('hero.matchupsUnavailable'), value: '-', metric: t('hero.couldntLoad'), sample: '' })
  }
  const hard = d.degraded.includes('counters') ? [] : leaders(d.counters, (r) => r.winRate, false)
  if (hard.length) out.push({ label: t('hero.hardCounter'), heroes: hard.map((r) => r.other), value: pct(hard[0].winRate, 2), metric: t('hero.winRateAgainst', { name }), sample: sampleOf(hard) })
  const prey = d.degraded.includes('counters') ? [] : leaders(d.favorable, (r) => r.winRate)
  if (prey.length) out.push({ label: t('hero.easyPrey'), heroes: prey.map((r) => r.other), value: pct(prey[0].winRate, 2), metric: t('hero.winRateAgainst', { name }), sample: sampleOf(prey) })
  const kin = leaders(d.synergies, (r) => r.winRate)
  if (kin.length) out.push({ label: t('hero.kindred'), heroes: kin.map((r) => r.other), value: pct(kin[0].winRate, 2), metric: t('hero.sameTeam'), sample: sampleOf(kin) })
  const route = d.routes[0]
  if (route) {
    const delta = route.winRate - d.routeBaseline.winRate
    out.push({
      label: t('hero.mostPlayedRoute'),
      heroes: [],
      plainName: t('hero.routeN', { n: 1 }),
      value: `${deltaVs(route.winRate, d.routeBaseline.winRate)} ${t('hero.pts')}`,
      positive: delta > 0,
      metric: t('hero.vsBaseline', { len: d.routeLength, rate: pct(d.routeBaseline.winRate, 1) }),
      sample: sampleOf([route]),
    })
  }
  return out
})
</script>

<template>
  <NotFoundPanel v-if="missing" :title="t('hero.unknownTitle')" :body="t('hero.unknownBody')" />
  <AsyncView v-else :loading="loading" :error="error" @retry="reload">
    <template #loading>
      <div class="p"><Skeleton :rows="3" :row-height="48" :label="t('common.loading')" /></div>
      <div class="p"><Skeleton :rows="3" :row-height="52" /></div>
      <div class="p"><Skeleton :rows="8" :row-height="32" /></div>
    </template>
    <template v-if="data">
      <HeroHeader :page="data" />
      <CalloutRow :label="t('hero.callouts')" :note="t('hero.calloutNote', { n: num(MIN_PAIR_MATCHES) })">
        <Callout v-for="c in callouts" :key="c.label" v-bind="c" />
      </CalloutRow>
      <div class="two">
        <SectionHead id="core-h" :title="t('hero.coreItems')">
          <Panel :title="t('hero.coreTop', { n: CORE_PREVIEW })" :sub="t('hero.corePick', { n: pct(CORE_ITEM_PICK, 0) })">
            <table class="t rt">
              <caption class="sr">{{ t('hero.coreItems') }}</caption>
              <thead>
                <tr>
                  <th scope="col" style="width: 32%">{{ t('items.cols.name') }}</th>
                  <th scope="col" class="n" style="width: 18%">{{ t('items.cols.pickRate') }}</th>
                  <th scope="col" class="n" style="width: 13%">{{ t('items.cols.winRate') }}</th>
                  <th scope="col" class="n" style="width: 15%">{{ t('items.cols.matches') }}</th>
                  <th scope="col" class="n" style="width: 10%">{{ t('items.cols.cost') }}</th>
                  <th scope="col" class="n" style="width: 12%">{{ t('items.cols.buy') }}</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="i in core" :key="i.item.id">
                  <th scope="row" class="rh"><ItemTip :item="i.item" :stat="i"><span class="nm"><ItemIcon :item="i.item" />{{ i.item.name }}</span></ItemTip></th>
                  <td class="n"><BarValue>{{ pct(i.pickRate, 1) }}<PickBar :frac="i.pickRate / maxPick" /></BarValue></td>
                  <td class="n">{{ pct(i.winRate, 2) }}</td>
                  <td class="n x" :data-l="t('items.cols.matches')">{{ num(i.matches) }}</td>
                  <td class="n x" :data-l="t('items.cols.cost')">{{ num(i.item.cost) }}</td>
                  <td class="n x" :data-l="t('items.cols.buy')">{{ i.avgBuyMinute.toFixed(1) }}</td>
                </tr>
              </tbody>
            </table>
            <template #foot>
              <RouterLink class="more" :to="{ name: 'hero-items', params: { slug: data.meta.hero.slug } }">{{ t('hero.allItems') }}</RouterLink>
            </template>
          </Panel>
        </SectionHead>
        <SectionHead id="ab-h" :title="t('hero.abilityOrder')">
          <Panel v-if="data.degraded.includes('routes')"><DegradedNote part="routes" @retry="reload" /></Panel>
          <AbilityRoutes v-else :routes="data.routes" :abilities="data.abilities" :route-length="data.routeLength" :baseline="data.routeBaseline" />
        </SectionHead>
      </div>
      <SectionHead id="mu-h" :title="t('hero.matchups')" :aside="t('hero.matchupNote', { n: num(MIN_PAIR_MATCHES) })">
        <div class="three">
          <Panel v-if="data.degraded.includes('counters')" :title="t('hero.counters')"><DegradedNote part="counters" @retry="reload" /></Panel>
          <MatchupTable v-else :title="t('hero.counters')" :rate-label="t('hero.rateVs', { name: data.meta.hero.name })" :rows="data.counters" :hidden="data.hiddenPairs.matchups" :threshold="num(MIN_PAIR_MATCHES)" />
          <Panel v-if="data.degraded.includes('counters')" :title="t('hero.favorable')"><DegradedNote part="counters" @retry="reload" /></Panel>
          <MatchupTable v-else :title="t('hero.favorable')" :rate-label="t('hero.rateVs', { name: data.meta.hero.name })" :rows="data.favorable" :hidden="data.hiddenPairs.matchups" :threshold="num(MIN_PAIR_MATCHES)" />
          <Panel v-if="data.degraded.includes('synergies')" :title="t('hero.synergies')"><DegradedNote part="synergies" @retry="reload" /></Panel>
          <MatchupTable v-else :title="t('hero.synergies')" :rate-label="t('hero.duoRate')" :rows="data.synergies" :hidden="data.hiddenPairs.synergies" :threshold="num(MIN_PAIR_MATCHES)" />
        </div>
      </SectionHead>
    </template>
  </AsyncView>
</template>

<style scoped>
.two {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(600px, 100%), 1fr));
  gap: 20px;
  align-items: start;
}
.three {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(400px, 100%), 1fr));
  gap: 20px;
  align-items: start;
}
.nm {
  display: flex;
  align-items: center;
  gap: 8px;
}
.more {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  font-weight: 500;
}
</style>
