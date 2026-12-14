<script setup lang="ts">
import type { Item, ItemStat } from '../../types/deadlock'
import ItemTooltip from './ItemTooltip.vue'
import TooltipShell from './TooltipShell.vue'

defineProps<{ item: Item; stat?: ItemStat }>()
</script>

<template>
  <TooltipShell :subject="item.id">
    <slot />
    <template #card><ItemTooltip :item="item" :stat="stat" /></template>
  </TooltipShell>
</template>
