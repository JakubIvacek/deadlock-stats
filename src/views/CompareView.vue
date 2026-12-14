<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { getPlayerProfile } from '../api'
import { useAsync } from '../composables/useAsync'
import ComparePicker from '../components/compare/ComparePicker.vue'
import CompareTable from '../components/compare/CompareTable.vue'
import SharedHeroes from '../components/compare/SharedHeroes.vue'
import SideHead, { type SideState } from '../components/compare/SideHead.vue'
import SectionHead from '../components/SectionHead.vue'

const MAX_ACCOUNT_ID = 0xffffffff
const { t } = useI18n()
const route = useRoute()
const router = useRouter()

function parseId(v: unknown): number | null {
  const n = typeof v === 'string' && /^\d{1,10}$/.test(v) ? Number(v) : NaN
  return Number.isInteger(n) && n > 0 && n <= MAX_ACCOUNT_ID ? n : null
}

const idA = computed(() => parseId(route.query.a))
const idB = computed(() => parseId(route.query.b))
// Each side loads on its own, so one failing never blocks the other.
const sideA = useAsync(() => (idA.value ? getPlayerProfile(idA.value) : Promise.resolve(null)))
const sideB = useAsync(() => (idB.value ? getPlayerProfile(idB.value) : Promise.resolve(null)))
const a = computed<SideState>(() => ({ data: sideA.data.value, loading: sideA.loading.value, error: sideA.error.value }))
const b = computed<SideState>(() => ({ data: sideB.data.value, loading: sideB.loading.value, error: sideB.error.value }))
const both = computed(() => idA.value !== null && idB.value !== null)
const loaded = computed(() => (a.value.data && b.value.data ? { a: a.value.data, b: b.value.data } : null))

function go(query: { a?: number | null; b?: number | null }) {
  const q: Record<string, string> = {}
  if (query.a) q.a = String(query.a)
  if (query.b) q.b = String(query.b)
  router.push({ name: 'compare', query: q })
}

const swap = () => go({ a: idB.value, b: idA.value })
const clearB = () => go({ a: idA.value })
const pick = (id: number) => (idA.value ? go({ a: idA.value, b: id }) : go({ a: id, b: idB.value }))
const retry = (side: 0 | 1) => (side === 0 ? sideA : sideB).reload()
</script>

<template>
  <h1 class="d title">{{ t('compare.title') }}</h1>

  <template v-if="both">
    <div class="tools">
      <button type="button" class="btn ghost" @click="swap">{{ t('compare.swap') }}</button>
      <button type="button" class="btn ghost" @click="clearB">{{ t('compare.change') }}</button>
    </div>
    <CompareTable :a="a" :b="b" @retry="retry" />
    <SectionHead v-if="loaded" id="shared-h" :title="t('compare.shared')" :aside="t('compare.sharedNote')">
      <SharedHeroes :a="loaded.a" :b="loaded.b" />
    </SectionHead>
  </template>

  <template v-else>
    <p class="note">{{ t('compare.pickBody') }}</p>
    <div class="cols">
      <div v-if="idA || idB" class="p chosen">
        <div class="ph"><h3>{{ t('compare.chosen') }}</h3></div>
        <div class="in"><SideHead :side="idA ? a : b" @retry="retry(idA ? 0 : 1)" /></div>
      </div>
      <div class="grow">
        <ComparePicker :title="idA || idB ? t('compare.pickSecond') : t('compare.pickFirst')" :exclude="idA ?? idB" input-id="compare-search" @pick="pick" />
      </div>
    </div>
  </template>
</template>

<style scoped>
.title {
  font-size: 32px;
  line-height: 1.1;
  color: var(--brass);
}
.tools {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.tools .btn:focus-visible {
  outline: 2px solid var(--brass);
  outline-offset: 2px;
}
.chosen {
  flex: 1 1 260px;
}
.in {
  padding: 12px 14px;
}
.cols > .grow {
  flex: 999 1 420px;
}
</style>
