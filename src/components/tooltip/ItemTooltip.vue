<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import type { Item, ItemStat, TipSection } from '../../types/deadlock'
import { num, pct } from '../../utils/format'

const props = defineProps<{ item: Item; stat?: ItemStat }>()
const { t } = useI18n()

const innate = computed(() => props.item.tip.sections.filter((s) => s.kind === 'innate').flatMap((s) => s.props))
const body = computed(() => props.item.tip.sections.filter((s) => s.kind !== 'innate'))
const usage = computed(() => {
  const s = props.stat
  if (!s) return ''
  return [
    t('itemTip.usage', { pick: pct(s.pickRate, 1) }),
    t('itemTip.usageWin', { win: pct(s.winRate, 1) }),
    t('itemTip.usageBuy', { min: Math.round(s.avgBuyMinute) }),
  ].join(' · ')
})
/** Key stats first, in their original order otherwise. */
const ordered = (s: TipSection) => [...s.props.filter((p) => p.key), ...s.props.filter((p) => !p.key)]
</script>

<template>
  <div class="tc" :class="`s-${item.slot}`">
    <header class="hd">
      <div class="nm">{{ item.name }}</div>
      <div class="cost">
        <svg class="soul" viewBox="0 0 12 14" width="11" height="13" aria-hidden="true"><path d="M6 0.5 11 6.2 6 13.5 1 6.2z" fill="currentColor" /></svg>
        <span class="sr">{{ t('itemTip.cost') }}</span>
        <span class="mono">{{ num(item.cost) }}</span>
      </div>
    </header>
    <p v-if="innate.length" class="strip">
      <span v-for="(p, i) in innate" :key="i"><b class="mono">{{ p.value }}</b> {{ p.label }}</span>
    </p>
    <section v-for="(s, i) in body" :key="i" class="sec">
      <div class="bar cap">
        <span class="kind">{{ t(`itemTip.${s.kind}`) }}</span>
        <span v-if="s.cooldown" class="cd">{{ t('itemTip.cooldown') }} <b class="mono">{{ s.cooldown }}</b></span>
      </div>
      <p v-if="s.text.length" class="txt"><template v-for="(seg, j) in s.text" :key="j"><b v-if="seg.hl" class="hl">{{ seg.text }}</b><template v-else>{{ seg.text }}</template></template></p>
      <div v-if="s.props.length" class="boxes">
        <div v-for="(p, j) in ordered(s)" :key="j" class="box" :class="{ key: p.key }">
          <span class="v mono">{{ p.value }}</span>
          <span class="l">{{ p.label }}</span>
        </div>
      </div>
    </section>
    <p v-if="!body.length && !innate.length" class="txt none">{{ t('itemTip.noDetails') }}</p>
    <div v-if="item.tip.upgradesTo.length" class="up">
      <span class="cap">{{ t('itemTip.upgradesTo') }}</span>
      <span v-for="u in item.tip.upgradesTo" :key="u.id" class="upi"><img v-if="u.imageUrl" :src="u.imageUrl" alt="" width="24" height="24" />{{ u.name }}</span>
    </div>
    <footer v-if="usage" class="use mono">{{ usage }}</footer>
  </div>
</template>

<style scoped src="./card.css"></style>
<style scoped>
.tc {
  --tint: var(--slot-weapon);
  --tint-bg: var(--slot-weapon-bg);
  --key: var(--tint);
  --key-bg: var(--tint-bg);
}
.s-vitality {
  --tint: var(--slot-vitality);
  --tint-bg: var(--slot-vitality-bg);
}
.s-spirit {
  --tint: var(--slot-spirit);
  --tint-bg: var(--slot-spirit-bg);
}
.cost {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  margin-top: 3px;
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
}
.soul {
  flex: none;
  color: var(--brass);
}
.sec {
  border-bottom: 1px solid var(--line);
}
.bar {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 8px;
  padding: 4px 14px;
  background: var(--panel2);
  border-left: 3px solid var(--tint);
}
.kind {
  color: var(--tint);
  font-weight: 600;
}
.cd {
  letter-spacing: 0.04em;
}
.cd b {
  color: var(--text);
  font-weight: 500;
}
.txt {
  white-space: pre-line;
}
.up {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px 12px;
  padding: 8px 14px 10px;
  border-bottom: 1px solid var(--line);
}
.upi {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--brass-hi);
}
.upi img {
  object-fit: contain;
}
.use {
  padding: 7px 14px;
  font-size: 12px;
  color: var(--muted);
  background: var(--panel2);
}
</style>
