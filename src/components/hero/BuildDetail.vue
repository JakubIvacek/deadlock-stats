<script setup lang="ts">
import { onBeforeUnmount, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import type { CommunityBuild } from '../../types/deadlock'
import ItemTip from '../tooltip/ItemTip.vue'

const props = defineProps<{ build: CommunityBuild }>()
const { t } = useI18n()

const COPIED_MS = 1500
const copied = ref(false)
let timer: ReturnType<typeof setTimeout> | undefined

async function copyId(): Promise<void> {
  try {
    await navigator.clipboard.writeText(String(props.build.id))
    copied.value = true
    clearTimeout(timer)
    timer = setTimeout(() => (copied.value = false), COPIED_MS)
  } catch {
    /* clipboard blocked: the id stays visible to copy by hand */
  }
}
onBeforeUnmount(() => clearTimeout(timer))
</script>

<template>
  <div class="bd">
    <div class="idrow">
      <span class="lbl">{{ t('items.buildId') }}</span>
      <code class="id">{{ build.id }}</code>
      <button type="button" class="copy" @click="copyId">{{ copied ? t('items.copied') : t('items.copy') }}</button>
      <span class="hint">{{ t('items.buildIdHint') }}</span>
    </div>
    <p v-if="build.description" class="desc">{{ build.description }}</p>
    <p v-if="!build.categories.length" class="hint">{{ t('items.noBuildItems') }}</p>
    <div class="cats">
      <section v-for="(c, i) in build.categories" :key="i" class="cat">
        <h4 class="cn">{{ c.name || t('items.untitledSection') }}</h4>
        <p v-if="c.description" class="cd">{{ c.description }}</p>
        <ul class="its">
          <li v-for="(it, j) in c.items" :key="`${it.id}-${j}`" class="it">
            <ItemTip :item="it">
              <span class="tn"><img :src="it.imageUrl" alt="" width="28" height="28" loading="lazy" /><span class="in">{{ it.name }}</span></span>
            </ItemTip>
          </li>
        </ul>
      </section>
    </div>
  </div>
</template>

<style scoped>
.bd {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 14px 12px 16px;
  background: var(--panel2);
  text-align: left;
}
.idrow {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}
.lbl {
  font-size: 12px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--muted);
}
.id {
  font-family: var(--font-mono);
  font-size: 14px;
  color: var(--text);
}
.copy {
  min-height: 32px;
  padding: 0 12px;
  border: 1px solid var(--brass);
  background: transparent;
  color: var(--brass);
  font: inherit;
  font-size: 12px;
  cursor: pointer;
}
.copy:hover,
.copy:focus-visible {
  background: var(--brass);
  color: var(--pg);
}
.hint {
  font-size: 12px;
  color: var(--muted);
}
.desc {
  margin: 0;
  max-width: 80ch;
  font-size: 13px;
  line-height: 1.5;
  color: var(--text);
  white-space: pre-line;
}
.cats {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 12px;
  align-items: start;
}
.cat {
  border: 1px solid var(--line);
  padding: 10px;
  min-width: 0;
}
.cn {
  margin: 0 0 6px;
  font-size: 13px;
  font-weight: 600;
  color: var(--brass);
}
.cd {
  margin: 0 0 8px;
  font-size: 12px;
  color: var(--muted);
  white-space: pre-line;
}
.its {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.it {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}
.tn {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}
.it img {
  flex: none;
  border-left: 2px solid var(--line);
}
.it :deep(.tip-trigger) {
  min-width: 0;
}
.in {
  font-size: 13px;
  color: var(--text);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
