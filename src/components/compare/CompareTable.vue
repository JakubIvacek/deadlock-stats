<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { betterSide, METRIC_KEYS, profileMetrics, COMPARE_RECENT, type MetricKey, type Metrics } from '../../utils/compare'
import { num, pct } from '../../utils/format'
import HeroName from '../HeroName.vue'
import SideHead, { type SideState } from './SideHead.vue'

const props = defineProps<{ a: SideState; b: SideState }>()
defineEmits<{ retry: [side: 0 | 1] }>()
const { t } = useI18n()

const metrics = computed<(Metrics | null)[]>(() => [props.a.data ? profileMetrics(props.a.data) : null, props.b.data ? profileMetrics(props.b.data) : null])
const main = computed(() => [props.a.data, props.b.data].map((p) => p?.heroStats[0]?.hero ?? null))

const format: Record<MetricKey, (v: number) => string> = {
  rank: () => '',
  matches: (v) => num(v),
  winRate: (v) => pct(v, 1),
  kda: (v) => v.toFixed(2),
  recentWinRate: (v) => pct(v, 0),
  recentKda: (v) => v.toFixed(2),
  souls: (v) => num(Math.round(v)),
  streak: (v) => String(v),
}

function text(side: 0 | 1, key: MetricKey): string {
  const m = metrics.value[side]
  const v = m?.[key]
  if (v == null) return '-'
  if (key === 'rank') return rankText(side)
  return format[key](v)
}

function rankText(side: 0 | 1): string {
  const r = props[side === 0 ? 'a' : 'b'].data?.rank
  return r ? (r.subrank ? `${r.name} ${r.subrank}` : r.name) : '-'
}

const rows = computed(() =>
  METRIC_KEYS.map((key) => ({
    key,
    better: betterSide(metrics.value[0]?.[key] ?? null, metrics.value[1]?.[key] ?? null),
  })),
)
const loading = (s: 0 | 1) => { const side = s === 0 ? props.a : props.b; return side.loading && !side.data }
const label = (key: MetricKey) => (key.startsWith('recent') || key === 'souls' || key === 'streak' ? t(`compare.rows.${key}`, { n: COMPARE_RECENT }) : t(`compare.rows.${key}`))
</script>

<template>
  <div class="p">
    <table class="t cmp">
      <caption class="sr">{{ t('compare.caption') }}</caption>
      <thead>
        <tr>
          <th scope="col" class="lab"><span class="sr">{{ t('compare.stat') }}</span></th>
          <th scope="col"><SideHead :side="a" @retry="$emit('retry', 0)" /></th>
          <th scope="col"><SideHead :side="b" @retry="$emit('retry', 1)" /></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="r in rows" :key="r.key">
          <th scope="row" class="rh lab">{{ label(r.key) }}</th>
          <td v-for="s in ([0, 1] as const)" :key="s" class="v m" :class="{ best: r.better === s }">
            <span v-if="loading(s)" class="skel ph" aria-hidden="true" />
            <template v-else>{{ text(s, r.key) }}</template><span v-if="r.better === s" class="sr"> ({{ t('compare.better') }})</span>
          </td>
        </tr>
        <tr>
          <th scope="row" class="rh lab">{{ t('compare.rows.main') }}</th>
          <td v-for="s in ([0, 1] as const)" :key="s" class="v">
            <span v-if="loading(s)" class="skel ph" aria-hidden="true" />
            <HeroName v-else-if="main[s]" :hero="main[s]!" :size="24" />
            <template v-else>-</template>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<style scoped>
.ph {
  display: inline-block;
  width: 72px;
  height: 14px;
}
.cmp {
  table-layout: fixed;
}
.cmp th,
.cmp td {
  white-space: normal;
  vertical-align: top;
}
.cmp thead th {
  padding: 12px 10px;
}
.cmp td {
  padding: 10px;
  font-size: 15px;
  overflow-wrap: anywhere;
}
.cmp td.v {
  text-align: left;
}
.cmp .lab {
  width: 190px;
  font-size: 12px;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
.cmp .best {
  color: var(--brass-hi);
  font-weight: 600;
  background: color-mix(in srgb, var(--brass) 10%, transparent);
  box-shadow: inset 2px 0 0 var(--brass);
}
@media (max-width: 480px) {
  .cmp .lab {
    width: 26%;
    font-size: 11px;
  }
  .cmp td {
    padding: 8px 6px;
    font-size: 14px;
  }
  .cmp thead th {
    padding: 10px 6px;
  }
}
</style>
