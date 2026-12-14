<script setup lang="ts">
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
</script>

<template>
  <nav class="tabs" :aria-label="t('legal.navLabel')">
    <RouterLink to="/terms" active-class="on">{{ t('footer.terms') }}</RouterLink>
    <RouterLink to="/privacy" active-class="on">{{ t('footer.privacy') }}</RouterLink>
  </nav>
</template>

<style scoped>
.tabs {
  display: flex;
  gap: 4px;
  border-bottom: 1px solid var(--line);
}
.tabs a {
  display: flex;
  align-items: center;
  min-height: 44px;
  padding: 0 14px;
  margin-bottom: -1px;
  color: var(--muted);
  font-weight: 600;
  text-decoration: none;
  border-bottom: 2px solid transparent;
}
.tabs a:hover {
  color: var(--text);
}
.tabs a.on {
  color: var(--brass);
  border-bottom-color: var(--brass);
}
</style>
