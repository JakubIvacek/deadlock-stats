<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import type { Item } from '../../types/deadlock'
import ItemIcon from '../ItemIcon.vue'
import ItemTip from '../tooltip/ItemTip.vue'

defineProps<{ items: Item[] }>()
const { t } = useI18n()
</script>

<template>
  <ul v-if="items.length" class="is">
    <li v-for="(it, i) in items" :key="`${it.id}-${i}`" :class="`s-${it.slot}`">
      <ItemTip :item="it">
        <ItemIcon :item="it" :size="26" />
        <span class="sr">{{ it.name }}</span>
      </ItemTip>
    </li>
  </ul>
  <span v-else class="muted">{{ t('match.noItems') }}</span>
</template>

<style scoped>
.is {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-wrap: wrap;
  gap: 3px;
}
li {
  border-bottom: 2px solid var(--line);
  line-height: 0;
}
li.s-weapon {
  border-color: var(--slot-weapon);
}
li.s-vitality {
  border-color: var(--slot-vitality);
}
li.s-spirit {
  border-color: var(--slot-spirit);
}
:deep(.tip-trigger) {
  min-width: 28px;
  min-height: 28px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
</style>
