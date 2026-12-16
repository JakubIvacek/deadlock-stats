<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import type { SoulsPoint } from '../../types/deadlock'
import { compact, duration, num } from '../../utils/format'
import EmptyState from '../EmptyState.vue'
import Panel from '../Panel.vue'
import TeamMark from './TeamMark.vue'

const props = defineProps<{ points: SoulsPoint[] }>()
const { t } = useI18n()

const NARROW_PX = 640
/** Narrow screens get a smaller drawing area so the axis text is not scaled down to unreadable. */
const narrow = ref(false)
const sync = () => {
  narrow.value = window.innerWidth < NARROW_PX
}
onMounted(() => {
  sync()
  window.addEventListener('resize', sync)
})
onBeforeUnmount(() => window.removeEventListener('resize', sync))
const W = computed(() => (narrow.value ? 380 : 720))
const H = computed(() => (narrow.value ? 280 : 240))
const PAD = { l: 52, r: 12, t: 14, b: 30 }
const MINUTE_STEPS = [1, 2, 5, 10]
const MAX_X_TICKS = 8

const endS = computed(() => Math.max(60, ...props.points.map((p) => p.timeS)))
const bound = computed(() => {
  const m = Math.max(1, ...props.points.map((p) => Math.abs(p.lead)))
  const mag = 10 ** Math.floor(Math.log10(m))
  return Math.ceil(m / mag) * mag
})
const x = (s: number) => PAD.l + (s / endS.value) * (W.value - PAD.l - PAD.r)
const y = (v: number) => PAD.t + ((bound.value - v) / (2 * bound.value)) * (H.value - PAD.t - PAD.b)
const zeroY = computed(() => y(0))

const line = computed(() => props.points.map((p, i) => `${i ? 'L' : 'M'}${x(p.timeS).toFixed(1)} ${y(p.lead).toFixed(1)}`).join(' '))
const area = computed(() => {
  const pts = props.points
  if (!pts.length) return ''
  return `${line.value} L${x(pts[pts.length - 1].timeS).toFixed(1)} ${zeroY.value} L${x(pts[0].timeS).toFixed(1)} ${zeroY.value}Z`
})
const xTicks = computed(() => {
  const totalMin = endS.value / 60
  const step = MINUTE_STEPS.find((s) => totalMin / s <= MAX_X_TICKS) ?? 10
  return Array.from({ length: Math.floor(totalMin / step) + 1 }, (_, i) => i * step)
})
const yTicks = computed(() => [bound.value, bound.value / 2, 0, -bound.value / 2, -bound.value])
const signed = (v: number) => (v > 0 ? '+' : v < 0 ? '−' : '') + compact(Math.abs(v))
const final = computed(() => props.points[props.points.length - 1]?.lead ?? 0)
const teamLabel = (v: number) => t('match.team', { letter: v > 0 ? 'A' : 'B' })
const finalText = computed(() => (final.value === 0 ? t('match.chart.evenFinal') : `${teamLabel(final.value)} +${num(Math.abs(final.value))}`))
const pointTitle = (p: SoulsPoint) =>
  p.lead === 0
    ? t('match.chart.even', { time: duration(p.timeS) })
    : t('match.chart.pointTitle', { time: duration(p.timeS), team: teamLabel(p.lead), souls: num(Math.abs(p.lead)) })
</script>

<template>
  <Panel :title="t('match.chart.title')" :sub="t('match.chart.note')">
    <EmptyState v-if="points.length < 2" :title="t('match.chart.none')" />
    <template v-else>
      <div class="lg">
        <span><TeamMark :team="0" /> {{ t('match.chart.aheadA') }}</span>
        <span><TeamMark :team="1" /> {{ t('match.chart.aheadB') }}</span>
      </div>
      <svg class="ch" :viewBox="`0 0 ${W} ${H}`" role="img" aria-labelledby="sc-t sc-d">
        <title id="sc-t">{{ t('match.chart.caption') }}</title>
        <desc id="sc-d">{{ t('match.chart.desc', { final: finalText }) }}</desc>
        <defs>
          <clipPath id="sc-up"><rect :x="0" :y="0" :width="W" :height="zeroY" /></clipPath>
          <clipPath id="sc-dn"><rect :x="0" :y="zeroY" :width="W" :height="H - zeroY" /></clipPath>
        </defs>
        <g class="grid">
          <g v-for="v in yTicks" :key="v">
            <line :x1="PAD.l" :x2="W - PAD.r" :y1="y(v)" :y2="y(v)" :class="{ zero: v === 0 }" />
            <text :x="PAD.l - 8" :y="y(v) + 4" text-anchor="end">{{ signed(v) }}</text>
          </g>
          <g v-for="m in xTicks" :key="m">
            <line class="tick" :x1="x(m * 60)" :x2="x(m * 60)" :y1="H - PAD.b" :y2="H - PAD.b + 4" />
            <text :x="x(m * 60)" :y="H - PAD.b + 17" text-anchor="middle">{{ m }}{{ m === xTicks[xTicks.length - 1] ? ` ${t('match.chart.minutes')}` : '' }}</text>
          </g>
        </g>
        <g clip-path="url(#sc-up)"><path :d="area" class="fa" /><path :d="line" class="la" /></g>
        <g clip-path="url(#sc-dn)"><path :d="area" class="fb" /><path :d="line" class="lb" /></g>
        <circle v-for="p in points" :key="p.timeS" :cx="x(p.timeS)" :cy="y(p.lead)" r="4" class="pt" :class="p.lead >= 0 ? 'a' : 'b'">
          <title>{{ pointTitle(p) }}</title>
        </circle>
      </svg>
      <table class="sr">
        <caption>{{ t('match.chart.table') }}</caption>
        <thead>
          <tr><th scope="col">{{ t('match.chart.time') }}</th><th scope="col">{{ t('match.chart.lead') }}</th><th scope="col">{{ t('match.chart.leader') }}</th></tr>
        </thead>
        <tbody>
          <tr v-for="p in points" :key="p.timeS">
            <th scope="row">{{ duration(p.timeS) }}</th>
            <td>{{ num(Math.abs(p.lead)) }}</td>
            <td>{{ p.lead === 0 ? '-' : teamLabel(p.lead) }}</td>
          </tr>
        </tbody>
      </table>
    </template>
  </Panel>
</template>

<style scoped>
.lg {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 16px;
  padding: 10px 12px 0;
  font-size: 12px;
  color: var(--muted);
}
.lg > span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}
.ch {
  display: block;
  width: 100%;
  height: auto;
  padding: 4px 4px 8px;
}
.grid line {
  stroke: var(--line);
  stroke-width: 1;
}
.grid line.zero {
  stroke: var(--rule);
}
.grid text {
  fill: var(--muted);
  font: 11px var(--font-mono);
}
.fa {
  fill: var(--brass);
  opacity: 0.22;
}
.fb {
  fill: var(--verdigris);
  opacity: 0.22;
}
.la,
.lb {
  fill: none;
  stroke-width: 2;
  stroke-linejoin: round;
}
.la {
  stroke: var(--brass);
}
.lb {
  stroke: var(--verdigris);
}
.pt {
  stroke: var(--panel);
  stroke-width: 2;
}
.pt.a {
  fill: var(--brass);
}
.pt.b {
  fill: var(--verdigris);
}
</style>
