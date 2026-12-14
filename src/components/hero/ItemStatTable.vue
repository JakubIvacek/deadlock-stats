<script setup lang="ts">
import { computed, toRef } from 'vue'
import { useI18n } from 'vue-i18n'
import type { ItemStat } from '../../types/deadlock'
import { useSort, type SortColumn } from '../../composables/useSort'
import { num, pct } from '../../utils/format'
import BarValue from '../BarValue.vue'
import EmptyState from '../EmptyState.vue'
import ItemIcon from '../ItemIcon.vue'
import ItemTip from '../tooltip/ItemTip.vue'
import PickBar from '../PickBar.vue'
import SortHeader from '../SortHeader.vue'
import SortSelect from '../SortSelect.vue'
import WinBar from '../WinBar.vue'

const props = defineProps<{ items: ItemStat[]; caption: string }>()
const { t } = useI18n()

const columns: SortColumn<ItemStat>[] = [
  { key: 'name', value: (i) => i.item.name, firstDir: 'asc' },
  { key: 'winRate', value: (i) => i.winRate },
  { key: 'matches', value: (i) => i.matches },
  { key: 'pickRate', value: (i) => i.pickRate },
  { key: 'slot', value: (i) => i.item.slot, firstDir: 'asc' },
  { key: 'cost', value: (i) => i.item.cost },
  { key: 'buy', value: (i) => i.avgBuyMinute, firstDir: 'asc' },
]
const { key, dir, sorted, setSort, toggleDir, ariaSort } = useSort(toRef(props, 'items'), columns, 'pickRate')
const maxPick = computed(() => Math.max(0, ...props.items.map((i) => i.pickRate)) || 1)
const options = computed(() => columns.map((c) => ({ key: c.key, label: t(`items.cols.${c.key}`) })))
const BUY_SCALE_MIN = 40
</script>

<template>
  <EmptyState v-if="!items.length" :title="t('items.noneMatch')" :body="t('items.noneMatchBody')" />
  <template v-else>
    <SortSelect :options="options" :sort-key="key" :dir="dir" @update:sort-key="setSort" @toggle="toggleDir" />
    <div class="wide">
      <table class="t st rt" style="min-width: 760px">
        <caption class="sr">{{ caption }}</caption>
        <thead>
          <tr>
            <SortHeader style="width: 28%" :label="t('items.cols.name')" :sort="ariaSort('name')" @sort="setSort('name')" />
            <SortHeader class="n" style="width: 16%" :label="t('items.cols.winRate')" :sort="ariaSort('winRate')" @sort="setSort('winRate')" />
            <SortHeader class="n" style="width: 11%" :label="t('items.cols.matches')" :sort="ariaSort('matches')" @sort="setSort('matches')" />
            <SortHeader class="n" style="width: 16%" :label="t('items.cols.pickRate')" :sort="ariaSort('pickRate')" @sort="setSort('pickRate')" />
            <SortHeader style="width: 9%" :label="t('items.cols.slot')" :sort="ariaSort('slot')" @sort="setSort('slot')" />
            <th scope="col" class="n" style="width: 4%">{{ t('items.cols.tier') }}</th>
            <SortHeader class="n" style="width: 8%" :label="t('items.cols.cost')" :sort="ariaSort('cost')" @sort="setSort('cost')" />
            <SortHeader class="n" style="width: 12%" :label="t('items.cols.buy')" :sort="ariaSort('buy')" @sort="setSort('buy')" />
          </tr>
        </thead>
        <tbody>
          <tr v-for="i in sorted" :key="i.item.id">
            <th scope="row" class="rh"><ItemTip :item="i.item" :stat="i"><span class="nm"><ItemIcon :item="i.item" />{{ i.item.name }}</span></ItemTip></th>
            <td class="n"><BarValue>{{ pct(i.winRate, 2) }}<WinBar :rate="i.winRate" /></BarValue></td>
            <td class="n x" :data-l="t('items.cols.matches')">{{ num(i.matches) }}</td>
            <td class="n x" :data-l="t('items.cols.pickRate')"><BarValue>{{ pct(i.pickRate, 1) }}<PickBar :frac="i.pickRate / maxPick" /></BarValue></td>
            <td class="x slot" :data-l="t('items.cols.slot')">{{ t(`slot.${i.item.slot}`) }}</td>
            <td class="n x hm">{{ i.item.tier }}</td>
            <td class="n x hm">{{ num(i.item.cost) }}</td>
            <td class="n x" :data-l="t('items.cols.buy')">
              <BarValue>
                {{ i.avgBuyMinute.toFixed(1) }}
                <span class="bar tl" aria-hidden="true"><span class="tick" :style="{ left: `${Math.round(Math.min(i.avgBuyMinute / BUY_SCALE_MIN, 1) * 58)}px` }" /></span>
              </BarValue>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </template>
</template>

<style scoped>
.nm {
  display: flex;
  align-items: center;
  gap: 8px;
}
.slot {
  color: var(--muted);
}
.tl {
  position: relative;
  width: 60px;
  height: 8px;
  border-bottom: 1px solid var(--line);
}
.tick {
  position: absolute;
  top: 0;
  width: 2px;
  height: 8px;
  background: var(--text);
}
</style>
