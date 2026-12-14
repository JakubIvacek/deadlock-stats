<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import type { PlayerHeroStat, PlayerProfile } from '../../types/deadlock'
import { betterSide, sharedHeroes } from '../../utils/compare'
import { num, pct } from '../../utils/format'
import EmptyState from '../EmptyState.vue'
import HeroName from '../HeroName.vue'
import Panel from '../Panel.vue'

const props = defineProps<{ a: PlayerProfile; b: PlayerProfile }>()
const { t } = useI18n()
const rows = computed(() => sharedHeroes(props.a, props.b))
const rate = (s: PlayerHeroStat) => (s.matches ? s.wins / s.matches : 0)
</script>

<template>
  <Panel>
    <EmptyState v-if="!rows.length" :title="t('compare.noShared')" :body="t('compare.noSharedBody')" />
    <table v-else class="t shd">
      <caption class="sr">{{ t('compare.sharedCaption') }}</caption>
      <thead>
        <tr>
          <th scope="col" rowspan="2" class="hc">{{ t('player.cols.hero') }}</th>
          <th scope="colgroup" colspan="2" class="g nm">{{ a.name }}</th>
          <th scope="colgroup" colspan="2" class="g nm">{{ b.name }}</th>
        </tr>
        <tr>
          <th scope="col" class="n">{{ t('player.cols.matches') }}</th>
          <th scope="col" class="n">{{ t('player.cols.winRate') }}</th>
          <th scope="col" class="n">{{ t('player.cols.matches') }}</th>
          <th scope="col" class="n">{{ t('player.cols.winRate') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="r in rows" :key="r.hero.id">
          <th scope="row" class="rh"><HeroName :hero="r.hero" :size="22" /></th>
          <td class="n">{{ num(r.a.matches) }}</td>
          <td class="n" :class="{ best: betterSide(rate(r.a), rate(r.b)) === 0 }">{{ pct(rate(r.a), 1) }}</td>
          <td class="n">{{ num(r.b.matches) }}</td>
          <td class="n" :class="{ best: betterSide(rate(r.a), rate(r.b)) === 1 }">{{ pct(rate(r.b), 1) }}</td>
        </tr>
      </tbody>
    </table>
  </Panel>
</template>

<style scoped>
.shd {
  table-layout: fixed;
}
.shd th,
.shd td {
  padding: 8px 6px;
}
.hc {
  width: 32%;
}
.g {
  text-align: center;
  border-left: 1px solid var(--row);
  color: var(--brass);
  overflow: hidden;
  text-overflow: ellipsis;
  text-transform: none;
  letter-spacing: 0;
  font-size: 13px;
}
.shd thead .n {
  font-size: 10px;
  letter-spacing: 0;
  white-space: normal;
}
.n {
  text-align: right;
}
.shd tbody td:nth-child(2),
.shd tbody td:nth-child(4) {
  border-left: 1px solid var(--row);
}
.best {
  color: var(--brass-hi);
  font-weight: 600;
}
.shd :deep(.hn) {
  gap: 6px;
  flex-wrap: wrap;
}
@media (max-width: 480px) {
  .shd :deep(.hn img) {
    display: none;
  }
}
</style>
