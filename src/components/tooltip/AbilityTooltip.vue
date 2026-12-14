<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import type { Ability } from '../../types/deadlock'

const props = defineProps<{ ability: Ability }>()
const { t } = useI18n()

/** Ability-point cost of upgrade tiers 1..3. */
const TIER_COSTS = [1, 2, 5] as const

const tip = computed(() => props.ability.tip)
const kind = computed(() => {
  if (tip.value?.type === 'ultimate') return t('abilityTip.ultimate')
  return props.ability.slotNo ? t('abilityTip.slot', { n: props.ability.slotNo }) : t('abilityTip.ability')
})
const tiers = computed(() => (tip.value?.upgrades ?? []).map((lines, i) => ({ cost: TIER_COSTS[i] ?? i + 1, lines })).filter((x) => x.lines.length))
</script>

<template>
  <div class="tc">
    <header class="hd">
      <img v-if="ability.imageUrl" class="ic" :src="ability.imageUrl" alt="" width="44" height="44" />
      <div class="who">
        <div class="nm">{{ ability.name }}</div>
        <div class="kind cap">{{ kind }}</div>
      </div>
      <div v-if="tip?.cooldown" class="cd">
        <svg viewBox="0 0 16 16" width="13" height="13" aria-hidden="true"><circle cx="8" cy="8" r="6.2" fill="none" stroke="currentColor" stroke-width="1.5" /><path d="M8 4.5V8l2.4 1.6" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" /></svg>
        <span class="sr">{{ t('abilityTip.cooldown') }}</span>
        <b class="mono">{{ tip.cooldown }}</b>
      </div>
    </header>
    <template v-if="tip">
      <p v-if="tip.chips.length" class="strip">
        <span v-for="(c, i) in tip.chips" :key="i"><b class="mono">{{ c.value }}</b> {{ c.label }}</span>
      </p>
      <p v-if="tip.text.length" class="txt"><template v-for="(seg, i) in tip.text" :key="i"><br v-if="seg.br" /><b v-else-if="seg.highlight" class="hl">{{ seg.text }}</b><template v-else>{{ seg.text }}</template></template></p>
      <div v-if="tip.boxes.length" class="boxes">
        <div v-for="(b, i) in tip.boxes" :key="i" class="box" :class="{ key: b.key }">
          <span class="v mono">{{ b.value }}<small v-if="b.scale" class="sc">{{ b.scale }}</small></span>
          <span class="l">{{ b.label }}</span>
        </div>
      </div>
      <ol v-if="tiers.length" class="ups" :aria-label="t('abilityTip.upgrades')">
        <li v-for="u in tiers" :key="u.cost" class="up">
          <span class="pts mono" aria-hidden="true">{{ u.cost }}</span>
          <span class="sr">{{ u.cost === 1 ? t('abilityTip.tierOne') : t('abilityTip.tier', { n: u.cost }) }}</span>
          <span class="ul"><span v-for="(l, j) in u.lines" :key="j">{{ l }}</span></span>
        </li>
      </ol>
    </template>
    <p v-else class="txt none">{{ t('abilityTip.noDetails') }}</p>
  </div>
</template>

<style scoped src="./card.css"></style>
<style scoped>
.tc {
  /* header keeps the brass default from card.css; key boxes are spirit scaling */
  --key: var(--slot-spirit);
  --key-bg: var(--slot-spirit-bg);
}
.hd {
  display: flex;
  align-items: center;
  gap: 10px;
}
.ic {
  flex: none;
  object-fit: contain;
  background: var(--pg);
  border: 1px solid var(--rule);
}
.who {
  flex: 1;
  min-width: 0;
}
.nm {
  line-height: 1.1;
}
.kind {
  margin-top: 2px;
  color: var(--brass-hi);
}
.cd {
  flex: none;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  align-self: flex-start;
  font-size: 14px;
  color: var(--brass-hi);
}
.cd b {
  font-weight: 600;
  color: var(--text);
}
.txt {
  padding-bottom: 6px;
}
.sc {
  margin-left: 6px;
  font-size: 12px;
  font-weight: 500;
  color: var(--key);
}
.ups {
  list-style: none;
  margin: 0;
  padding: 8px 14px 11px;
  display: grid;
  gap: 5px;
  border-top: 1px solid var(--line);
}
.up {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 4px 8px 4px 4px;
  background: var(--row);
  border: 1px solid var(--line);
}
.pts {
  flex: none;
  display: grid;
  place-items: center;
  width: 24px;
  height: 24px;
  background: var(--brass);
  color: var(--pg);
  font-size: 13px;
  font-weight: 600;
}
.ul {
  display: grid;
  color: var(--text);
}
</style>
