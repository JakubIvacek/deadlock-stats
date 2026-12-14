<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import type { CommunityBuild } from '../types/deadlock'
import { CORE_ITEM_PICK, MIN_ITEM_PICK } from '../config'
import { useHeroPage } from '../composables/useHeroPage'
import { num, pct, relativeDate } from '../utils/format'
import AsyncView from '../components/AsyncView.vue'
import BarValue from '../components/BarValue.vue'
import Chips from '../components/Chips.vue'
import DegradedNote from '../components/DegradedNote.vue'
import EmptyState from '../components/EmptyState.vue'
import NotFoundPanel from '../components/NotFoundPanel.vue'
import Panel from '../components/Panel.vue'
import PickBar from '../components/PickBar.vue'
import SectionHead from '../components/SectionHead.vue'
import Skeleton from '../components/Skeleton.vue'
import HeroHeader from '../components/hero/HeroHeader.vue'
import ItemMiniTable from '../components/hero/ItemMiniTable.vue'
import ItemStatTable from '../components/hero/ItemStatTable.vue'
import BuildDetail from '../components/hero/BuildDetail.vue'

const { t, locale } = useI18n()
const { data, loading, error, reload, missing } = useHeroPage()

const slot = ref('all')
const slotOptions = computed(() => ['all', 'weapon', 'vitality', 'spirit'].map((v) => ({ value: v, label: t(`slot.${v}`) })))
const tier = ref('all')
const tierOptions = computed(() => ['all', '1', '2', '3', '4'].map((v) => ({ value: v, label: v === 'all' ? t('slot.all') : v === '4' ? t('items.tierFour') : v })))
const tierMatches = (n: number) => tier.value === 'all' || (tier.value === '4' ? n >= 4 : n === Number(tier.value))
const visible = computed(() =>
  (data.value?.items ?? []).filter((i) => (slot.value === 'all' || i.item.slot === slot.value) && tierMatches(i.item.tier)),
)
const core = computed(() => visible.value.filter((i) => i.class === 'core'))
const situational = computed(() => visible.value.filter((i) => i.class === 'situational').sort((a, b) => b.winRate - a.winRate))
const LEADER_COUNT = 6
const winLeaders = computed(() => [...core.value].sort((a, b) => b.winRate - a.winRate).slice(0, LEADER_COUNT))
const MIN_RECENT_BUILDS = 5
type BuildList = 'recent' | 'allTime'
const listChoice = ref<BuildList | null>(null)
const recentTooFew = computed(() => (data.value?.builds.recent.length ?? 0) < MIN_RECENT_BUILDS)
const list = computed<BuildList>(() => listChoice.value ?? (recentTooFew.value ? 'allTime' : 'recent'))
const fellBack = computed(() => listChoice.value === null && recentTooFew.value)
const listOptions = computed(() => (['recent', 'allTime'] as const).map((v) => ({ value: v, label: t(`items.buildLists.${v}`) })))
const pickList = (v: string) => {
  listChoice.value = v as BuildList
  openBuild.value = null
}
const isRecent = computed(() => list.value === 'recent')
/** Recent builds have no favorite counts yet: keep the API layer's order (most maintained first). */
const byVersion = (a: CommunityBuild, b: CommunityBuild) => b.version - a.version || b.updatedAt - a.updatedAt
const builds = computed(() => {
  const raw = data.value?.builds[list.value] ?? []
  return [...raw].sort(isRecent.value ? byVersion : (a, b) => b.favorites - a.favorites)
})
const maxFav = computed(() => Math.max(0, ...builds.value.map((b) => b.favorites)) || 1)
const hidden = computed(() => (data.value?.hiddenItems ?? []).map((h) => h.name))
// Recent builds have no counts (API returns null): favorites/weekly columns only for the all-time list.
const showWeekly = computed(() => !isRecent.value && builds.value.some((b) => b.weeklyFavorites !== null))
const buildCols = computed(() => 4 + (isRecent.value ? 0 : 1) + (showWeekly.value ? 1 : 0))
const openBuild = ref<number | null>(null)
const toggleBuild = (id: number) => (openBuild.value = openBuild.value === id ? null : id)
</script>

<template>
  <NotFoundPanel v-if="missing" :title="t('hero.unknownTitle')" :body="t('hero.unknownBody')" />
  <AsyncView v-else :loading="loading" :error="error" @retry="reload">
    <template #loading>
      <div class="p"><Skeleton :rows="3" :row-height="48" :label="t('common.loading')" /></div>
      <div class="p"><Skeleton :rows="10" :row-height="34" /></div>
    </template>
    <template v-if="data">
      <HeroHeader :page="data" />
      <div class="p bar-row" role="group" :aria-label="t('items.filters')">
        <span class="note">{{ t('items.slot') }}</span>
        <Chips v-model="slot" :options="slotOptions" :label="t('items.slot')" />
        <span class="note gap">{{ t('items.tier') }}</span>
        <Chips v-model="tier" :options="tierOptions" :label="t('items.tier')" />
      </div>
      <div class="cols">
        <div class="grow">
          <SectionHead id="core-h" :title="t('items.core')" :aside="t('items.coreNote', { min: pct(MIN_ITEM_PICK, 0), core: pct(CORE_ITEM_PICK, 0) })">
            <Panel :title="t('items.coreTitle')" :sub="t('items.coreSub', { n: core.length })">
              <ItemStatTable :items="core" :caption="t('items.coreCaption', { name: data.meta.hero.name })" />
            </Panel>
          </SectionHead>
        </div>
        <div class="rail stack">
          <SectionHead id="lead-h" :title="t('items.leaders')">
            <Panel :title="t('items.leadersTitle')" :sub="t('items.leadersSub', { n: pct(CORE_ITEM_PICK, 0) })">
              <ItemMiniTable :items="winLeaders" :caption="t('items.leadersCaption', { n: pct(CORE_ITEM_PICK, 0) })" />
            </Panel>
          </SectionHead>
          <Panel :title="t('items.situational')" :sub="t('items.situationalSub', { min: pct(MIN_ITEM_PICK, 0), core: pct(CORE_ITEM_PICK, 0) })">
            <ItemMiniTable :items="situational" :caption="t('items.situational')" />
            <template #foot>{{ t('items.situationalNote') }}</template>
          </Panel>
          <details v-if="hidden.length" class="note hid">
            <summary>{{ t('items.hiddenCount', { n: hidden.length, pick: pct(MIN_ITEM_PICK, 0) }) }}</summary>
            {{ hidden.join(', ') }}
          </details>
        </div>
      </div>
      <SectionHead id="cb-h" :title="t('items.builds')" :aside="t(isRecent ? 'items.buildsNoteRecent' : 'items.buildsNote')">
        <div v-if="data.degraded.includes('builds')" class="p"><DegradedNote part="builds" @retry="reload" /></div>
        <template v-else>
        <div class="p bar-row">
          <Chips :model-value="list" :options="listOptions" :label="t('items.builds')" @update:model-value="pickList" />
          <span v-if="fellBack" class="note" role="status">{{ t('items.buildsFallback', { n: MIN_RECENT_BUILDS }) }}</span>
        </div>
        <EmptyState v-if="!builds.length" :title="t('items.noBuilds')" />
        <div v-else class="p">
          <table class="t rt">
            <caption class="sr">{{ t(isRecent ? 'items.buildsCaptionRecent' : 'items.buildsCaption') }}</caption>
            <thead>
              <tr>
                <th scope="col" style="width: 30%">{{ t('items.buildCols.name') }}</th>
                <th v-if="!isRecent" scope="col" class="n" style="width: 16%">{{ t('items.buildCols.favorites') }}</th>
                <th v-if="showWeekly" scope="col" class="n" style="width: 10%">{{ t('items.buildCols.weekly') }}</th>
                <th scope="col" style="width: 26%">{{ t('items.buildCols.sections') }}</th>
                <th scope="col" class="n hm" style="width: 6%">{{ t('items.buildCols.version') }}</th>
                <th scope="col" class="n" style="width: 14%">{{ t('items.buildCols.updated') }}</th>
              </tr>
            </thead>
            <tbody>
              <template v-for="b in builds" :key="b.id">
              <tr :class="{ open: openBuild === b.id }">
                <th scope="row" class="rh wrap">
                  <button
                    type="button"
                    class="bt"
                    :aria-expanded="openBuild === b.id"
                    :aria-controls="`build-${b.id}`"
                    @click="toggleBuild(b.id)"
                  >
                    <span class="chev" aria-hidden="true">{{ openBuild === b.id ? '▾' : '▸' }}</span>{{ b.name }}
                  </button>
                </th>
                <td v-if="!isRecent" class="n"><BarValue>{{ num(b.favorites) }}<PickBar :frac="b.favorites / maxFav" :width="60" /></BarValue></td>
                <td v-if="showWeekly" class="n x" :data-l="t('items.buildCols.weekly')">{{ b.weeklyFavorites === null ? '-' : num(b.weeklyFavorites) }}</td>
                <td class="x wrap secs" :data-l="t('items.buildCols.sections')">{{ b.sections.join(', ') }}</td>
                <td class="n x hm">v{{ b.version }}</td>
                <td class="n x" :data-l="t('items.buildCols.updated')">{{ relativeDate(b.updatedAt, locale) }}</td>
              </tr>
              <tr v-if="openBuild === b.id" :id="`build-${b.id}`" class="detail">
                <td :colspan="buildCols" class="dc"><BuildDetail :build="b" /></td>
              </tr>
              </template>
            </tbody>
          </table>
        </div>
        </template>
      </SectionHead>
    </template>
  </AsyncView>
</template>

<style scoped>
.bt {
  display: inline-flex;
  align-items: baseline;
  gap: 6px;
  min-height: 32px;
  padding: 0;
  border: 0;
  background: none;
  color: var(--brass);
  font: inherit;
  text-align: left;
  cursor: pointer;
}
.bt:hover,
.bt:focus-visible {
  color: var(--brass-hi);
  text-decoration: underline;
}
.chev {
  width: 1em;
  color: var(--muted);
}
tr.open > * {
  border-bottom-color: transparent;
}
.detail .dc {
  padding: 0;
  white-space: normal;
}
.bar-row {
  flex-direction: row;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
}
.gap {
  margin-left: 12px;
}
.hid {
  padding: 0 2px;
}
.hid summary {
  cursor: pointer;
  min-height: 24px;
}
.secs {
  color: var(--muted);
}
</style>
