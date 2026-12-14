<script setup lang="ts">
/**
 * Shared tooltip shell (items, abilities, ...). Usage:
 *
 *   <TooltipShell :subject="thing.id">
 *     <span>trigger content (icon + name)</span>          <- default slot, rendered inside a focusable <button>
 *     <template #card><MyCard :thing="thing" /></template> <- tooltip body; the shell sizes it (width min(320px, 90vw))
 *   </TooltipShell>
 *
 * - Opens on mouse hover (120 ms delay) and keyboard focus, toggles on tap (touch/pen), closes on
 *   leave/blur/Escape/outside tap/scroll/route change. Only one tooltip is open at a time (module-level state).
 * - The card is teleported to <body>, role="tooltip", with a unique id wired to the trigger's aria-describedby
 *   while open; positioned right/left/below/above the trigger with getBoundingClientRect flip + clamp.
 * - `subject` identifies what the trigger stands for; changing it closes the tip.
 * - The card should be width: 100% and purely presentational (the popup has pointer-events: none).
 */
import { computed, nextTick, onBeforeUnmount, ref, useId, watch } from 'vue'
import { useRoute } from 'vue-router'
import { openTooltipId as openId } from '../../composables/useTooltip'

const props = defineProps<{ /** Changes when the trigger now stands for another thing: closes the tip. */ subject: number | string }>()

const OPEN_DELAY_MS = 120
const GAP = 8
const MARGIN = 8
const CARD_W = 320

const id = Symbol('tooltip')
const domId = `tooltip-${useId()}`
const route = useRoute()

const trigger = ref<HTMLElement | null>(null)
const card = ref<HTMLElement | null>(null)
const pos = ref<{ left: number; top: number } | null>(null)
let timer: ReturnType<typeof setTimeout> | undefined
let touching = false

/** computed, so only the instance whose state flips re-renders when another tip opens */
const isOpen = computed(() => openId.value === id)

function place(): void {
  const t = trigger.value
  const c = card.value
  if (!t || !c) return
  const r = t.getBoundingClientRect()
  const w = c.offsetWidth
  const h = c.offsetHeight
  const vw = document.documentElement.clientWidth
  const vh = window.innerHeight
  const clampX = (x: number) => Math.max(MARGIN, Math.min(x, vw - w - MARGIN))
  const clampY = (y: number) => Math.max(MARGIN, Math.min(y, vh - h - MARGIN))
  let left: number
  let top: number
  if (r.right + GAP + w + MARGIN <= vw) {
    left = r.right + GAP
    top = clampY(r.top + r.height / 2 - 28)
  } else if (r.left - GAP - w >= MARGIN) {
    left = r.left - GAP - w
    top = clampY(r.top + r.height / 2 - 28)
  } else {
    left = clampX(r.left)
    top = r.bottom + GAP + h + MARGIN <= vh ? r.bottom + GAP : r.top - GAP - h >= MARGIN ? r.top - GAP - h : clampY(r.bottom + GAP)
  }
  pos.value = { left, top }
}

function open(): void {
  clearTimeout(timer)
  openId.value = id
}
function close(): void {
  clearTimeout(timer)
  if (isOpen.value) openId.value = null
}
function openSoon(): void {
  clearTimeout(timer)
  timer = setTimeout(open, OPEN_DELAY_MS)
}

const onPointerDown = (e: PointerEvent) => {
  touching = e.pointerType === 'touch' || e.pointerType === 'pen'
}
// pointer events carry the device type, so hybrid touch + mouse devices behave per input
const onEnter = (e: PointerEvent) => {
  if (e.pointerType === 'mouse') openSoon()
}
const onLeave = (e: PointerEvent) => {
  if (e.pointerType === 'mouse') close()
}
/** Keyboard focus only (focus-visible); a tap focuses the button too and is handled by onClick. */
const onFocus = () => {
  const keyboard = trigger.value?.matches(':focus-visible') ?? !touching
  if (keyboard) open()
}
const onClick = (e: MouseEvent) => {
  // detail 0 = keyboard activation (Enter/Space): focus already opened it
  if (touching && e.detail > 0) (isOpen.value ? close : open)()
}
const onKey = (e: KeyboardEvent) => {
  if (e.key === 'Escape' && isOpen.value) {
    e.stopPropagation()
    close()
  }
}
const onOutside = (e: Event) => {
  const n = e.target as Node
  if (!trigger.value?.contains(n) && !card.value?.contains(n)) close()
}
const onScroll = () => close()
const onResize = () => place()

watch(
  isOpen,
  async (o) => {
    if (o) {
      pos.value = null
      document.addEventListener('pointerdown', onOutside, true)
      document.addEventListener('keydown', onKey, true)
      window.addEventListener('scroll', onScroll, true)
      window.addEventListener('resize', onResize)
      await nextTick()
      place()
    } else {
      removeListeners()
    }
  },
)
watch(() => props.subject, close)
watch(() => route?.fullPath, close)

function removeListeners(): void {
  document.removeEventListener('pointerdown', onOutside, true)
  document.removeEventListener('keydown', onKey, true)
  window.removeEventListener('scroll', onScroll, true)
  window.removeEventListener('resize', onResize)
}
onBeforeUnmount(() => {
  clearTimeout(timer)
  if (isOpen.value) openId.value = null
  removeListeners()
})
</script>

<template>
  <button
    ref="trigger"
    type="button"
    class="tip-trigger"
    :aria-describedby="isOpen ? domId : undefined"
    @pointerdown="onPointerDown"
    @pointerenter="onEnter"
    @pointerleave="onLeave"
    @focus="onFocus"
    @blur="close"
    @click="onClick"
  >
    <slot />
  </button>
  <Teleport to="body">
    <div
      v-if="isOpen"
      :id="domId"
      ref="card"
      role="tooltip"
      class="tip-pop"
      :style="{ width: `min(${CARD_W}px, 90vw)`, left: `${pos?.left ?? 0}px`, top: `${pos?.top ?? 0}px`, visibility: pos ? 'visible' : 'hidden' }"
    >
      <slot name="card" />
    </div>
  </Teleport>
</template>

<style scoped>
.tip-trigger {
  display: block;
  max-width: 100%;
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
  background: none;
  color: inherit;
  font: inherit;
  text-align: left;
  cursor: help;
  -webkit-tap-highlight-color: transparent;
  touch-action: manipulation;
}
.tip-trigger:hover,
.tip-trigger:focus-visible {
  text-decoration: underline dotted var(--brass);
  text-underline-offset: 3px;
}
.tip-trigger:focus-visible {
  outline: 2px solid var(--brass);
  outline-offset: 2px;
}
.tip-pop {
  position: fixed;
  z-index: 1000;
  pointer-events: none;
}
</style>
