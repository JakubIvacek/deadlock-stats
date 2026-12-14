<script setup lang="ts">
import type { Ability } from '../../types/deadlock'
import AbilityTooltip from './AbilityTooltip.vue'
import TooltipShell from './TooltipShell.vue'

defineProps<{ ability: Ability }>()
</script>

<template>
  <TooltipShell :subject="ability.id">
    <slot />
    <template #card><AbilityTooltip :ability="ability" /></template>
  </TooltipShell>
</template>
