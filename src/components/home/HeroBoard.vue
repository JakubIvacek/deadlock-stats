<script setup lang="ts">
import { useId } from 'vue'
import type { HeroMetaRow } from '../../types/deadlock'
import { compact } from '../../utils/format'
import { useI18n } from 'vue-i18n'
import HeroIcon from '../HeroIcon.vue'
import Panel from '../Panel.vue'

defineProps<{ title: string; sub: string; heroes: HeroMetaRow[] }>()
const { t } = useI18n()
const id = useId()
</script>

<template>
  <Panel :title="title" :sub="sub" :heading-id="id" class="hb">
    <ol class="list">
      <li v-for="(h, i) in heroes" :key="h.hero.id" class="row">
        <span class="m rk" :class="{ first: i === 0 }">{{ i + 1 }}</span>
        <HeroIcon :hero="h.hero" :size="28" />
        <span class="nm">
          <RouterLink :to="{ name: 'hero', params: { slug: h.hero.slug } }">{{ h.hero.name }}</RouterLink>
          <span class="m note">{{ t('home.matchesShort', { n: compact(h.matches) }) }}</span>
        </span>
        <span class="val"><slot :row="h" /></span>
      </li>
    </ol>
  </Panel>
</template>

<style scoped>
.hb {
  flex: 1 1 260px;
}
.list {
  list-style: none;
  margin: 0;
  padding: 0;
}
.row {
  display: grid;
  grid-template-columns: 18px 28px 1fr auto;
  align-items: center;
  gap: 10px;
  min-height: 44px;
  padding: 4px 14px;
  border-top: 1px solid var(--row);
}
.row:first-child {
  border-top: none;
}
.rk {
  font-size: 12px;
  color: var(--muted);
}
.rk.first {
  color: var(--brass);
}
.nm {
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.nm a {
  font-weight: 500;
  color: var(--text);
  text-decoration: none;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.nm a:hover {
  color: var(--brass-hi);
  text-decoration: underline;
}
.val {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
</style>
