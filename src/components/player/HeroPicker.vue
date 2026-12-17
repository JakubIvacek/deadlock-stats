<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, useId } from 'vue'
import { useI18n } from 'vue-i18n'
import type { HeroOption } from '../../composables/useMatchFilters'
import HeroIcon from '../HeroIcon.vue'

const props = defineProps<{ options: HeroOption[]; modelValue: string; label: string }>()
const emit = defineEmits<{ 'update:modelValue': [slug: string] }>()

const { t } = useI18n()
const id = useId()
const open = ref(false)
const active = ref(0)
const root = ref<HTMLElement | null>(null)
const trigger = ref<HTMLButtonElement | null>(null)
const list = ref<HTMLUListElement | null>(null)

/** Index 0 is "All heroes" (slug ''); the rest follow the options order. */
const slugs = computed(() => ['', ...props.options.map((o) => o.hero.slug)])
const selected = computed(() => props.options.find((o) => o.hero.slug === props.modelValue) ?? null)
const optionId = (i: number) => `${id}-o${i}`

function onDocPointer(e: PointerEvent) {
  if (!root.value?.contains(e.target as Node)) close(false)
}
async function show() {
  active.value = Math.max(0, slugs.value.indexOf(props.modelValue))
  open.value = true
  document.addEventListener('pointerdown', onDocPointer)
  await nextTick()
  list.value?.focus()
  scrollActive()
}
function close(refocus = true) {
  if (!open.value) return
  open.value = false
  document.removeEventListener('pointerdown', onDocPointer)
  if (refocus) trigger.value?.focus()
}
onBeforeUnmount(() => document.removeEventListener('pointerdown', onDocPointer))

function choose(i: number) {
  emit('update:modelValue', slugs.value[i])
  close()
}
function scrollActive() {
  list.value?.querySelector(`#${CSS.escape(optionId(active.value))}`)?.scrollIntoView({ block: 'nearest' })
}
function move(to: number) {
  active.value = Math.min(Math.max(to, 0), slugs.value.length - 1)
  scrollActive()
}
/** Jump to the next hero whose name starts with the typed letter. */
function typeAhead(ch: string) {
  const n = slugs.value.length
  for (let step = 1; step <= n; step++) {
    const i = (active.value + step) % n
    if (i > 0 && props.options[i - 1].hero.name.toLowerCase().startsWith(ch)) return move(i)
  }
}
function onTriggerKey(e: KeyboardEvent) {
  if (['ArrowDown', 'ArrowUp', 'Enter', ' '].includes(e.key)) {
    e.preventDefault()
    show()
  }
}
function onListKey(e: KeyboardEvent) {
  const last = slugs.value.length - 1
  const keys: Record<string, () => void> = {
    ArrowDown: () => move(active.value + 1),
    ArrowUp: () => move(active.value - 1),
    Home: () => move(0),
    End: () => move(last),
    PageDown: () => move(active.value + 8),
    PageUp: () => move(active.value - 8),
    Enter: () => choose(active.value),
    ' ': () => choose(active.value),
    Escape: () => close(),
  }
  if (e.key === 'Tab') return close(false)
  const run = keys[e.key]
  if (run) {
    e.preventDefault()
    run()
  } else if (e.key.length === 1 && /\S/.test(e.key)) typeAhead(e.key.toLowerCase())
}
</script>

<template>
  <div ref="root" class="hp">
    <button
      ref="trigger"
      type="button"
      class="trig field"
      aria-haspopup="listbox"
      :aria-expanded="open ? 'true' : 'false'"
      :aria-controls="`${id}-list`"
      :aria-label="`${label}: ${selected ? selected.hero.name : t('player.filter.allHeroes')}`"
      @click="open ? close() : show()"
      @keydown="onTriggerKey"
    >
      <HeroIcon v-if="selected" :hero="selected.hero" :size="20" />
      <span class="nm">{{ selected ? selected.hero.name : t('player.filter.allHeroes') }}</span>
      <span v-if="selected" class="ct">{{ selected.count }}</span>
      <span class="chev" aria-hidden="true">▾</span>
    </button>
    <ul
      v-show="open"
      :id="`${id}-list`"
      ref="list"
      class="pop"
      role="listbox"
      tabindex="-1"
      :aria-label="label"
      :aria-activedescendant="open ? optionId(active) : undefined"
      @keydown="onListKey"
    >
      <li
        :id="optionId(0)"
        role="option"
        class="opt"
        :class="{ act: active === 0 }"
        :aria-selected="modelValue === '' ? 'true' : 'false'"
        @pointermove="active = 0"
        @click="choose(0)"
      >
        <span class="all" aria-hidden="true" />
        <span class="nm">{{ t('player.filter.allHeroes') }}</span>
      </li>
      <li
        v-for="(o, i) in options"
        :id="optionId(i + 1)"
        :key="o.hero.id"
        role="option"
        class="opt"
        :class="{ act: active === i + 1 }"
        :aria-selected="modelValue === o.hero.slug ? 'true' : 'false'"
        @pointermove="active = i + 1"
        @click="choose(i + 1)"
      >
        <HeroIcon :hero="o.hero" :size="22" />
        <span class="nm">{{ o.hero.name }}</span>
        <span class="ct">{{ o.count }}</span>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.hp {
  position: relative;
}
.trig {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 220px;
  cursor: pointer;
  text-align: left;
}
.trig:hover {
  border-color: var(--rule);
}
.trig[aria-expanded='true'] {
  border-color: var(--brass);
}
.nm {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.ct {
  color: var(--muted);
  font-variant-numeric: tabular-nums;
  font-size: 12px;
}
.chev {
  color: var(--muted);
  font-size: 11px;
}
.pop {
  position: absolute;
  z-index: 20;
  top: calc(100% + 4px);
  left: 0;
  right: 0;
  box-sizing: border-box;
  max-height: 340px;
  overflow-y: auto;
  margin: 0;
  padding: 4px 0;
  list-style: none;
  background: var(--panel);
  border: 1px solid var(--rule);
  box-shadow: 0 10px 24px rgb(0 0 0 / 45%);
  outline: none;
}
.opt {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 36px;
  padding: 0 12px;
  font: 13px var(--font-ui);
  color: var(--text);
  cursor: pointer;
}
.opt.act {
  background: var(--panel2);
}
.opt[aria-selected='true'] {
  color: var(--brass);
  box-shadow: inset 2px 0 0 var(--brass);
}
@media (max-width: 560px) {
  .hp {
    flex: 1;
  }
  .trig {
    width: 100%;
    min-width: 0;
  }
}
.all {
  width: 22px;
  height: 22px;
  border: 1px dashed var(--line);
}
</style>
