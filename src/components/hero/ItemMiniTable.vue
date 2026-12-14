<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import type { ItemStat } from '../../types/deadlock'
import { num, pct } from '../../utils/format'
import EmptyState from '../EmptyState.vue'
import ItemIcon from '../ItemIcon.vue'
import ItemTip from '../tooltip/ItemTip.vue'

defineProps<{ items: ItemStat[]; caption: string }>()
const { t } = useI18n()
</script>

<template>
  <EmptyState v-if="!items.length" :title="t('items.noneMatch')" :body="t('items.noneMatchBody')" />
  <table v-else class="t rt">
    <caption class="sr">{{ caption }}</caption>
    <thead>
      <tr>
        <th scope="col" style="width: 46%">{{ t('items.cols.name') }}</th>
        <th scope="col" class="n" style="width: 18%">{{ t('items.cols.winRate') }}</th>
        <th scope="col" class="n" style="width: 20%">{{ t('items.cols.matches') }}</th>
        <th scope="col" class="n" style="width: 16%">{{ t('items.cols.pickRate') }}</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="i in items" :key="i.item.id">
        <th scope="row" class="rh wrap"><ItemTip :item="i.item" :stat="i"><span class="nm"><ItemIcon :item="i.item" />{{ i.item.name }}</span></ItemTip></th>
        <td class="n">{{ pct(i.winRate, 2) }}</td>
        <td class="n x" :data-l="t('items.cols.matches')">{{ num(i.matches) }}</td>
        <td class="n x" :data-l="t('items.cols.pickRate')">{{ pct(i.pickRate, 1) }}</td>
      </tr>
    </tbody>
  </table>
</template>

<style scoped>
.nm {
  display: flex;
  align-items: center;
  gap: 8px;
}
</style>
