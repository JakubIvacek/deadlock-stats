<script setup lang="ts">
defineProps<{ label: string; value: string | number; sub?: string; bare?: boolean }>()
</script>

<template>
  <div class="kpi" :class="{ bare }">
    <span class="l">{{ label }}</span>
    <span class="m v">{{ value }}</span>
    <span v-if="sub || $slots.sub" class="s"><slot name="sub">{{ sub }}</slot></span>
  </div>
</template>

<style scoped>
.kpi {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 10px 14px;
  border-left: 1px solid var(--line);
  min-width: 0;
}
.kpi.bare {
  padding: 0;
  border-left: none;
}
.l {
  font-size: 12px;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--muted);
}
.v {
  font-size: 20px;
  font-weight: 500;
  white-space: nowrap;
}
.s {
  font-size: 12px;
  color: var(--muted);
}
</style>
